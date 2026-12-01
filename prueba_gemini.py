import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

cliente = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={"api_version": "v1"}
)

print("Consultando a Gemini...")

try:
    respuesta = cliente.models.generate_content(
        model="gemini-3.5-flash",
        contents="Hola, responde únicamente: Gemini funciona correctamente."
    )

    print(respuesta.text)

except Exception as error:
    print("ERROR:", error)