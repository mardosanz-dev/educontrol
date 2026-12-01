import asyncio
import sys
import os
from getpass import getpass
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from conexion_supabase import conectar_supabase


async def probar_perfil():

    supabase = conectar_supabase()

    correo = input("Correo: ")
    contrasena = getpass("Contraseña: ")

    respuesta = supabase.auth.sign_in_with_password({
        "email": correo,
        "password": contrasena
    })

    token = respuesta.session.access_token

    print("Inicio de sesión correcto.")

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

    async with stdio_client(servidor) as (lectura, escritura):

        async with ClientSession(lectura, escritura) as sesion:

            await sesion.initialize()

            pruebas = [
                ("PERFIL DEL USUARIO",
                 "consultar_perfil", {}),

                ("MIS CALIFICACIONES",
                 "consultar_calificaciones",
                 {"estudiante_id": 1}),

                ("MI PROMEDIO",
                 "calcular_promedio",
                 {"estudiante_id": 1}),

                ("CALIFICACIONES DE OTRO ESTUDIANTE",
                 "consultar_calificaciones",
                 {"estudiante_id": 2}),

                ("PROMEDIO DE OTRO ESTUDIANTE",
                 "calcular_promedio",
                 {"estudiante_id": 2})
            ]

            for titulo, herramienta, argumentos in pruebas:

                print(f"\n{titulo}:")

                resultado = await sesion.call_tool(
                    herramienta,
                    arguments=argumentos
                )

                for contenido in resultado.content:
                    if contenido.type == "text":
                        print(contenido.text)


if __name__ == "__main__":
    asyncio.run(probar_perfil())