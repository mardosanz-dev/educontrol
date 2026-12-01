import sqlite3
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from conexion_supabase import conectar_supabase
import os

mcp = FastMCP("EduControl-IA")

RUTA_BD = Path(__file__).resolve().parent / "escuela.db"

def validar_estudiante(estudiante_id: int):

    perfil = consultar_perfil()

    if "error" in perfil:
        return False

    return (
        perfil.get("rol") == "estudiante"
        and perfil.get("estudiante_id") == estudiante_id
    )

@mcp.tool()
def comprobar_servidor() -> str:
    """Comprueba el funcionamiento del servidor MCP."""
    return "Servidor MCP funcionando correctamente."


@mcp.tool()
def consultar_calificaciones(estudiante_id: int) -> dict:
    """Consulta las calificaciones de un estudiante."""

    if not validar_estudiante(estudiante_id):
        return {"error": "Acceso no autorizado"}

    with sqlite3.connect(RUTA_BD) as conexion:
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT nombre, matematicas, ingles, espanol
            FROM estudiantes
            WHERE id = ?
        """, (estudiante_id,))

        resultado = cursor.fetchone()

    if resultado is None:
        return {"error": "Estudiante no encontrado"}

    return {
        "nombre": resultado[0],
        "matematicas": resultado[1],
        "ingles": resultado[2],
        "espanol": resultado[3]
    }


@mcp.tool()
def calcular_promedio(estudiante_id: int) -> dict:
    """Calcula el promedio general de un estudiante."""

    if not validar_estudiante(estudiante_id):
        return {"error": "Acceso no autorizado"}

    with sqlite3.connect(RUTA_BD) as conexion:
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT nombre,
            ROUND((matematicas + ingles + espanol) / 3.0, 2)
            FROM estudiantes
            WHERE id = ?
        """, (estudiante_id,))

        resultado = cursor.fetchone()

    if resultado is None:
        return {"error": "Estudiante no encontrado"}

    return {
        "nombre": resultado[0],
        "promedio": resultado[1]
    }

@mcp.tool()
def consultar_perfil() -> dict:
    """Consulta el perfil del usuario autenticado."""

    token = os.getenv("EDUCONTROL_ACCESS_TOKEN")

    if not token:
        return {"error": "Usuario no autenticado"}

    supabase = conectar_supabase()

    usuario = supabase.auth.get_user(token).user

    if usuario is None:
        return {"error": "Usuario no encontrado"}

    supabase.postgrest.auth(token)

    resultado = (
        supabase.table("perfiles")
        .select("nombre, correo, rol, estudiante_id")
        .eq("id", usuario.id)
        .single()
        .execute()
    )

    return resultado.data

if __name__ == "__main__":
    mcp.run(transport="stdio")