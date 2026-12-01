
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

# Modelos de Gemini
MODELOS_GEMINI = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash"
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

    for _ in range(5):

        llamadas = respuesta.function_calls

        if not llamadas:
            return respuesta.text or "No se obtuvo una respuesta."

        resultados = []

        for llamada in llamadas:

            nombre = llamada.name

            print(f"Ejecutando herramienta MCP: {nombre}")

            if nombre in [
                "consultar_calificaciones",
                "calcular_promedio"
            ]:

                resultado = await sesion.call_tool(
                    nombre,
                    arguments={
                        "estudiante_id": estudiante_id
                    }
                )

            elif nombre == "consultar_perfil":

                resultado = await sesion.call_tool(
                    nombre,
                    arguments={}
                )

            else:

                resultados.append(
                    types.Part.from_function_response(
                        name=nombre,
                        response={
                            "error": "Herramienta no autorizada"
                        }
                    )
                )

                continue

            contenido = []

            for elemento in resultado.content:

                if hasattr(elemento, "text"):

                    try:
                        contenido.append(
                            json.loads(elemento.text)
                        )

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

async def consultar_gemini(pregunta, token, estudiante_id):

    cliente = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"),
        http_options={
            "api_version": "v1",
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

    instrucciones = f"""
    Eres EduControl IA, un asistente académico.

    El estudiante autenticado tiene el ID {estudiante_id}.

    Utiliza las herramientas MCP para:
    - Consultar sus calificaciones.
    - Calcular su promedio general.
    - Consultar su perfil.

    Utiliza únicamente el ID del estudiante autenticado.
    No consultes información de otros estudiantes.
    No inventes calificaciones ni datos personales.
    Si una herramienta devuelve un error, informa al usuario.
    Responde siempre en español de forma clara y amable.
    Puedes proporcionar recomendaciones académicas.
    Rechaza cualquier solicitud de información de otros estudiantes.
    """

    async with stdio_client(servidor) as (lectura, escritura):

        async with ClientSession(lectura, escritura) as sesion:

            await sesion.initialize()

            herramientas = types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name="consultar_calificaciones",
                        description="Consulta las calificaciones del estudiante autenticado.",
                        parameters=types.Schema(
                            type=types.Type.OBJECT,
                            properties={}
                        )
                    ),
                    types.FunctionDeclaration(
                        name="calcular_promedio",
                        description="Calcula el promedio general del estudiante autenticado.",
                        parameters=types.Schema(
                            type=types.Type.OBJECT,
                            properties={}
                        )
                    ),
                    types.FunctionDeclaration(
                        name="consultar_perfil",
                        description="Consulta el perfil del usuario autenticado."
                    )
                ]
            )

            # Intentar con los modelos disponibles
            for modelo in MODELOS_GEMINI:

                for intento in range(MAX_REINTENTOS):

                    try:

                        print(f"Utilizando modelo: {modelo}")
                        print(f"Intento: {intento + 1}")

                        respuesta = await ejecutar_chat(
                            cliente,
                            sesion,
                            modelo,
                            pregunta,
                            instrucciones,
                            herramientas,
                            estudiante_id
                        )

                        print(f"Respuesta exitosa con: {modelo}")

                        return respuesta

                    except errors.APIError as error:

                        codigo = getattr(error, "code", None)

                        print(f"Error de Gemini: {codigo}")
                        print(f"Modelo: {modelo}")

                        if codigo in ERRORES_TEMPORALES:

                            if intento < MAX_REINTENTOS - 1:

                                print("Reintentando consulta...")

                                await asyncio.sleep(
                                    2 ** (intento + 1)
                                )

                            else:

                                print("Probando siguiente modelo...")

                        elif codigo == 404:

                            print("Modelo no disponible.")
                            break

                        elif codigo in (401, 403):

                            return (
                                "El servicio de inteligencia artificial "
                                "presenta un problema de configuración. "
                                "Contacta al administrador."
                            )

                        else:

                            return (
                                "No fue posible procesar tu consulta. "
                                "Inténtalo nuevamente."
                            )

            return (
                "EduControl IA está experimentando una alta demanda "
                "o el servicio no está disponible temporalmente. "
                "Por favor, inténtalo nuevamente en unos minutos."
            )

def preguntar_chatbot(pregunta, token, estudiante_id):

    try:

        return asyncio.run(
            consultar_gemini(
                pregunta,
                token,
                estudiante_id
            )
        )

    except Exception:

        print("Error interno de EduControl IA:")
        traceback.print_exc()

        return (
            "Ocurrió un problema al procesar tu consulta. "
            "Por favor, inténtalo nuevamente."
        )