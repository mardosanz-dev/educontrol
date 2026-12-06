
import asyncio
import sys
import os
import json
import traceback

from pathlib import Path
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from google import genai
from google.genai import types, errors

load_dotenv()

MODELOS_GEMINI = [
    
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-2.0-flash"


]

MAX_REINTENTOS = 2
ERRORES_TEMPORALES = (429, 500, 502, 503, 504)


async def ejecutar_chat(
    cliente,
    sesion,
    modelo,
    pregunta,
    instrucciones,
    herramientas,
    estudiante_id
):
    chat = cliente.aio.chats.create(
        model=modelo,
        config=types.GenerateContentConfig(
            system_instruction=instrucciones,
            tools=[herramientas],
            temperature=0.2,
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )
    )

    respuesta = await chat.send_message(pregunta)

    for _ in range(6):
        llamadas = respuesta.function_calls

        if not llamadas:
            return respuesta.text or "No se obtuvo una respuesta."

        resultados = []

        for llamada in llamadas:
            nombre = llamada.name
            print(f"Ejecutando herramienta MCP: {nombre}")

            if nombre in [
                "consultar_calificaciones",
                "calcular_promedio",
                "analizar_rendimiento"
            ]:
                resultado = await sesion.call_tool(
                    nombre,
                    arguments={"estudiante_id": estudiante_id}
                )

            elif nombre in [
                "consultar_perfil",
                "consultar_suscripcion",
                "consultar_planes",
                "comprobar_servidor"
            ]:
                resultado = await sesion.call_tool(
                    nombre,
                    arguments={}
                )

            else:
                resultados.append(
                    types.Part.from_function_response(
                        name=nombre,
                        response={"error": "Herramienta no autorizada"}
                    )
                )
                continue

            contenido = []
            for elemento in resultado.content:
                if hasattr(elemento, "text"):
                    try:
                        contenido.append(json.loads(elemento.text))
                    except json.JSONDecodeError:
                        contenido.append(elemento.text)

            resultados.append(
                types.Part.from_function_response(
                    name=nombre,
                    response={
                        "resultado": contenido,
                        "error": resultado.isError
                    }
                )
            )

        respuesta = await chat.send_message(resultados)

    if not respuesta.function_calls:
        return respuesta.text or "No se obtuvo una respuesta."

    return "No se pudo completar la consulta."


async def consultar_gemini(pregunta, token, estudiante_id, es_premium=False):
    cliente = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"),
        http_options={
            "api_version": "v1beta",
            "timeout": 60000
        }
    )

    servidor = StdioServerParameters(
        command=sys.executable,
        args=[
            str(Path(__file__).resolve().parent / "servidor_mcp.py")
        ],
        env={
            **os.environ,
            "EDUCONTROL_ACCESS_TOKEN": token
        }
    )

    plan_actual = "Premium ($49.00 MXN/mes)" if es_premium else "Gratuito ($0.00 MXN)"

    instrucciones = f"""
    Eres EduControl IA, el asistente académico y de plataforma de la aplicación EduControl.

    CONTEXTO AUTORIZADO DEL USUARIO ACTUAL:
    - ID de estudiante autenticado: {estudiante_id}
    - Plan de suscripción actual en la sesión: {plan_actual}
    - Sesión validada mediante token activo en Supabase.

    HERRAMIENTAS MCP DISPONIBLES:
    - consultar_perfil: Obtiene nombre, correo y rol del usuario actual.
    - consultar_calificaciones: Obtiene calificaciones de Matemáticas, Inglés y Español del estudiante.
    - calcular_promedio: Calcula el promedio general del estudiante.
    - analizar_rendimiento: Analiza fortalezas, materia a reforzar, materias en riesgo y estatus académico.
    - consultar_suscripcion: Consulta el plan activo (Gratuito o Premium), estado y vencimiento del usuario.
    - consultar_planes: Lista los planes y precios disponibles en EduControl IA.
    - comprobar_servidor: Verifica el estado operativo del servidor MCP.

    REGLAS ESTRICTAS DE SEGURIDAD Y COMPORTAMIENTO:
    1. Usa siempre las herramientas MCP para obtener datos reales antes de responder sobre calificaciones, perfil o suscripción.
    2. Utiliza únicamente el contexto del usuario autenticado (estudiante_id = {estudiante_id}).
    3. Rechaza de inmediato cualquier solicitud para consultar datos de otros estudiantes.
    4. Nunca inventes calificaciones, fechas ni precios.
    5. Si el usuario pregunta por su cuenta, plan o suscripción, consulta `consultar_suscripcion` y `consultar_planes` según corresponda.
    6. Responde siempre en español, de forma clara, amable y personalizada usando el nombre del estudiante cuando lo obtengas.
    """

    async with stdio_client(servidor) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()

            herramientas = types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name="consultar_perfil",
                        description="Consulta el perfil (nombre, correo, rol) del usuario autenticado."
                    ),
                    types.FunctionDeclaration(
                        name="consultar_calificaciones",
                        description="Consulta las calificaciones (Matemáticas, Inglés, Español) del estudiante autenticado.",
                        parameters=types.Schema(type=types.Type.OBJECT, properties={})
                    ),
                    types.FunctionDeclaration(
                        name="calcular_promedio",
                        description="Calcula el promedio general del estudiante autenticado.",
                        parameters=types.Schema(type=types.Type.OBJECT, properties={})
                    ),
                    types.FunctionDeclaration(
                        name="analizar_rendimiento",
                        description="Analiza el rendimiento académico: mejor materia, materia a reforzar, materias en riesgo y estatus.",
                        parameters=types.Schema(type=types.Type.OBJECT, properties={})
                    ),
                    types.FunctionDeclaration(
                        name="consultar_suscripcion",
                        description="Consulta el plan y estado de suscripción actual del usuario autenticado."
                    ),
                    types.FunctionDeclaration(
                        name="consultar_planes",
                        description="Lista los planes disponibles en EduControl IA con precios y descripciones."
                    ),
                    types.FunctionDeclaration(
                        name="comprobar_servidor",
                        description="Comprueba el estado de conexión del servidor MCP."
                    )
                ]
            )

            for modelo in MODELOS_GEMINI:
                for intento in range(MAX_REINTENTOS):
                    try:
                        print(f"Utilizando modelo: {modelo} | Intento: {intento + 1}")
                        respuesta = await ejecutar_chat(
                            cliente,
                            sesion,
                            modelo,
                            pregunta,
                            instrucciones,
                            herramientas,
                            estudiante_id
                        )
                        return respuesta

                    except errors.APIError as error:
                        codigo = getattr(error, "code", None)
                        print(f"Error de Gemini ({codigo}) con modelo {modelo}")

                        if codigo in ERRORES_TEMPORALES:
                            if intento < MAX_REINTENTOS - 1:
                                await asyncio.sleep(2 ** (intento + 1))
                            else:
                                break
                        elif codigo == 404:
                            break
                        elif codigo in (401, 403):
                            return (
                                "El servicio de inteligencia artificial presenta un problema "
                                "de configuración. Contacta al administrador."
                            )
                        else:
                            return "No fue posible procesar tu consulta. Inténtalo nuevamente."

            return (
                "EduControl IA está experimentando una alta demanda temporalmente. "
                "Por favor, inténtalo nuevamente en unos minutos."
            )


def preguntar_chatbot(pregunta, token, estudiante_id, es_premium=False):
    try:
        return asyncio.run(
            consultar_gemini(pregunta, token, estudiante_id, es_premium)
        )
    except Exception:
        print("Error interno de EduControl IA:")
        traceback.print_exc()
        return "Ocurrió un problema al procesar tu consulta. Por favor, inténtalo nuevamente."