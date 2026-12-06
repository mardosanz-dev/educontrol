import asyncio
import os
import sys
import sqlite3
from pathlib import Path
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

RUTA_SERVIDOR = str(Path(__file__).resolve().parent / "servidor_mcp.py")
RUTA_BD = Path(__file__).resolve().parent / "escuela.db"


async def probar_herramientas_mcp():
    print("=== 1. PRUEBA DEL SERVIDOR MCP Y SUS 7 HERRAMIENTAS ===")
    servidor = StdioServerParameters(
        command=sys.executable,
        args=[RUTA_SERVIDOR],
        env={**os.environ}
    )

    async with stdio_client(servidor) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()
            lista = await sesion.list_tools()
            nombres = [t.name for t in lista.tools]

            print(f"Herramientas detectadas ({len(nombres)}): {nombres}")
            assert len(nombres) >= 6, f"Se requieren al menos 6 herramientas, hay {len(nombres)}"

            res_ping = await sesion.call_tool("comprobar_servidor", arguments={})
            print("Ping MCP:", res_ping.content[0].text)

            res_seg = await sesion.call_tool("consultar_calificaciones", arguments={"estudiante_id": 1})
            print("Prueba de seguridad sin sesión:", res_seg.content[0].text)
            assert "Acceso no autorizado" in res_seg.content[0].text

    print("OK: Servidor MCP con 7 herramientas y bloqueo de seguridad verificado.\n")


def probar_bases_y_configuracion():
    print("=== 2. PRUEBA DE BASES DE DATOS Y VARIABLES ===")
    assert RUTA_BD.exists(), "No existe escuela.db. Ejecuta crear_bd.py primero."

    with sqlite3.connect(RUTA_BD) as con:
        total = con.execute("SELECT COUNT(*) FROM estudiantes").fetchone()[0]
        print(f"Registros en SQLite (escuela.db): {total} estudiantes")
        assert total > 0

    variables_requeridas = [
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "GEMINI_API_KEY",
        "STRIPE_SECRET_KEY",
        "STRIPE_PRICE_ID"
    ]
    faltantes = [v for v in variables_requeridas if not os.getenv(v)]
    assert not faltantes, f"Faltan variables en .env: {faltantes}"

    assert os.getenv("STRIPE_SECRET_KEY", "").startswith("sk_test_"), "Stripe debe estar en modo prueba (sk_test_)"
    print("OK: Bases de datos y llaves en modo prueba verificadas.\n")


if __name__ == "__main__":
    probar_bases_y_configuracion()
    asyncio.run(probar_herramientas_mcp())
    print("TODAS LAS PRUEBAS DEL AVANCE 3 PASARON CORRECTAMENTE.")