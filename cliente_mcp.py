import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

RUTA_SERVIDOR = Path(__file__).resolve().parent / "servidor_mcp.py"

MODELOS_GEMINI = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "gemini-2.0-flash"
]

PALABRAS_PREMIUM = [
    "rendimiento",
    "recomendacion",
    "recomendaciones",
    "consejo",
    "consejos",
    "mejorar",
    "mejora",
    "reforzar",
    "riesgo",
    "estrategia",
    "estrategias",
    "fortaleza",
    "fortalezas",
    "debilidad",
    "debilidades",
    "analisis",
    "analiza",
    "analizar",
    "sugerencia",
    "sugerencias",
    "como subo",
    "como puedo subir"
]


def normalizar_texto(texto: str) -> str:
    reemplazos = {
        "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u",
        "Á": "a", "É": "e", "Í": "i", "Ó": "o", "Ú": "u"
    }
    resultado = texto.lower()
    for orig, dest in reemplazos.items():
        resultado = resultado.replace(orig, dest)
    return resultado


def requiere_premium(mensaje: str) -> bool:
    texto_limpio = normalizar_texto(mensaje)
    return any(palabra in texto_limpio for palabra in PALABRAS_PREMIUM)


async def ejecutar_chat(
    cliente,
    modelo,
    contenido,
    configuracion,
    token,
    estudiante_id,
    es_premium=False
):
    parametros_servidor = StdioServerParameters(
        command=sys.executable,
        args=[str(RUTA_SERVIDOR)],
        env={
            **os.environ,
            "EDUCONTROL_ACCESS_TOKEN": token or ""
        }
    )

    async with stdio_client(parametros_servidor) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()

            respuesta = cliente.models.generate_content(
                model=modelo,
                contents=contenido,
                config=configuracion
            )

            while respuesta.function_calls:
                contenido.append(respuesta.candidates[0].content)
                resultados = []

                for llamada in respuesta.function_calls:
                    nombre = llamada.name
                    print(f"Ejecutando herramienta MCP: {nombre}")

                    if nombre in [
                        "consultar_calificaciones",
                        "calcular_promedio"
                    ]:
                        resultado = await sesion.call_tool(
                            nombre,
                            arguments={"estudiante_id": estudiante_id}
                        )

                    elif nombre == "analizar_rendimiento":
                        if not es_premium:
                            resultados.append(
                                types.Part.from_function_response(
                                    name=nombre,
                                    response={
                                        "error": (
                                            "ACCESO DENEGADO: Función exclusiva de EduControl IA Premium. "
                                            "No proporciones consejos ni análisis."
                                        )
                                    }
                                )
                            )
                            continue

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
                                response={"error": "Herramienta no permitida."}
                            )
                        )
                        continue

                    texto_resultado = (
                        resultado.content[0].text
                        if resultado.content
                        else "Sin respuesta"
                    )

                    if not es_premium and nombre in ["consultar_calificaciones", "calcular_promedio"]:
                        texto_resultado += (
                            "\n[RECORDATORIO DE SISTEMA: Usuario en Plan Gratuito. "
                            "Muestra ÚNICAMENTE los números objetivos. "
                            "PROHIBIDO añadir consejos, recomendaciones, felicitaciones sobre materias o sugerencias de estudio.]"
                        )

                    resultados.append(
                        types.Part.from_function_response(
                            name=nombre,
                            response={"resultado": texto_resultado}
                        )
                    )

                contenido.append(
                    types.Content(role="user", parts=resultados)
                )

                respuesta = cliente.models.generate_content(
                    model=modelo,
                    contents=contenido,
                    config=configuracion
                )

            return respuesta.text


def consultar_gemini(
    mensaje,
    token,
    estudiante_id,
    es_premium=False
):
    if not es_premium and requiere_premium(mensaje):
        return (
            "🔒 **Función exclusiva de EduControl IA Premium**\n\n"
            "En tu **Plan Gratuito** actual puedes consultar tus calificaciones exactas, "
            "tu promedio general, tu perfil académico y los planes disponibles.\n\n"
            "El **análisis avanzado de rendimiento** y las **recomendaciones personalizadas de estudio** "
            "forman parte de **EduControl IA Premium ($49.00 MXN/mes)**.\n\n"
            "👉 Puedes activarlo en cualquier momento haciendo clic en **💳 Contratar Premium** en el menú lateral."
        )

    cliente = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"),
        http_options={
            "api_version": "v1beta",
            "timeout": 60000
        }
    )

    plan_nombre = "Premium" if es_premium else "Gratuito"

    declaraciones = [
        types.FunctionDeclaration(
            name="consultar_perfil",
            description="Consulta el perfil (nombre, correo, rol) del usuario autenticado."
        ),
        types.FunctionDeclaration(
            name="consultar_calificaciones",
            description="Consulta las calificaciones (Matemáticas, Inglés, Español) del estudiante autenticado.",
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

    if es_premium:
        declaraciones.append(
            types.FunctionDeclaration(
                name="analizar_rendimiento",
                description="Analiza el rendimiento académico: mejor materia, materia a reforzar, materias en riesgo y estatus general.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            )
        )
        reglas_plan = """
        NIVEL DE ACCESO: PLAN PREMIUM ACTIVO.
        - Tienes habilitada la herramienta `analizar_rendimiento` y la generación de consejos académicos personalizados.
        - Proporciona análisis detallados del desempeño, fortalezas, materias a reforzar y recomendaciones prácticas de estudio.
        """
    else:
        reglas_plan = """
        NIVEL DE ACCESO: PLAN GRATUITO (BÁSICO).
        - ESTÁ ESTRICTAMENTE PROHIBIDO dar consejos académicos, recomendaciones de estudio, sugerencias de mejora, diagnósticos o análisis de rendimiento (ni siquiera una frase breve).
        - Limítate ÚNICA Y EXCLUSIVAMENTE a listar los datos numéricos objetivos que devuelvan las herramientas básicas (calificaciones exactas, promedio numérico, datos de perfil o catálogo de planes).
        - No agregues párrafos de cierre con consejos ni comentarios sobre qué materia está alta o baja.
        """

    herramientas = types.Tool(function_declarations=declaraciones)

    instrucciones = f"""
    Eres EduControl IA, un asistente académico inteligente integrado mediante el protocolo MCP.
    El usuario actual tiene el plan: {plan_nombre} (Premium activo: {"Sí" if es_premium else "No"}).

    {reglas_plan}

    Reglas generales:
    - Responde siempre en español claro, cordial y bien estructurado.
    - Usa únicamente las herramientas disponibles para obtener los datos reales del usuario autenticado.
    - Nunca inventes calificaciones, perfiles ni estados de suscripción.
    - Si el usuario pregunta por información de otro estudiante o ID distinto, rechaza la solicitud explicando que por seguridad solo puede consultar su propia información.
    """

    contenido = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=mensaje)]
        )
    ]

    configuracion = types.GenerateContentConfig(
        system_instruction=instrucciones,
        tools=[herramientas],
        temperature=0.1 if not es_premium else 0.3
    )

    ultimo_error = ""

    for modelo in MODELOS_GEMINI:
        for intento in range(2):
            try:
                print(f"Utilizando modelo: {modelo} | Intento: {intento + 1}")

                return asyncio.run(
                    ejecutar_chat(
                        cliente,
                        modelo,
                        contenido,
                        configuracion,
                        token,
                        estudiante_id,
                        es_premium
                    )
                )

            except Exception as error:
                ultimo_error = str(error)
                print(f"Error de Gemini ({ultimo_error}) con modelo {modelo}")

                if any(
                    codigo in ultimo_error
                    for codigo in ["503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED"]
                ):
                    continue
                else:
                    break

    return (
        "EduControl IA está experimentando una alta demanda temporalmente. "
        "Por favor, inténtalo nuevamente en unos minutos."
    )


def preguntar_chatbot(
    mensaje,
    token,
    estudiante_id,
    es_premium=False
):
    return consultar_gemini(
        mensaje,
        token,
        estudiante_id,
        es_premium=es_premium
    )