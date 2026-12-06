import sqlite3
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from conexion_supabase import conectar_supabase
import os

mcp = FastMCP("EduControl-IA")

RUTA_BD = Path(__file__).resolve().parent / "escuela.db"


def obtener_usuario_autenticado():
    """Obtiene el cliente Supabase autenticado y los datos del usuario."""
    token = os.getenv("EDUCONTROL_ACCESS_TOKEN")
    if not token:
        return None, None, {"error": "Usuario no autenticado"}

    supabase = conectar_supabase()
    respuesta_usuario = supabase.auth.get_user(token)
    usuario = respuesta_usuario.user if respuesta_usuario else None

    if usuario is None:
        return None, None, {"error": "Sesión inválida o usuario no encontrado"}

    supabase.postgrest.auth(token)
    return supabase, usuario, None


def validar_estudiante(estudiante_id: int) -> bool:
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
    return "Servidor MCP EduControl-IA funcionando correctamente con 7 herramientas."


@mcp.tool()
def consultar_perfil() -> dict:
    """Consulta el perfil del usuario autenticado en Supabase."""
    supabase, usuario, error = obtener_usuario_autenticado()
    if error:
        return error

    resultado = (
        supabase.table("perfiles")
        .select("id, nombre, correo, rol, estudiante_id, fecha_creacion")
        .eq("id", usuario.id)
        .single()
        .execute()
    )

    return resultado.data or {"error": "Perfil no encontrado"}


@mcp.tool()
def consultar_calificaciones(estudiante_id: int) -> dict:
    """Consulta las calificaciones de un estudiante en la base local."""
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
def analizar_rendimiento(estudiante_id: int) -> dict:
    """Analiza fortalezas, áreas de mejora y estatus académico del estudiante."""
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

    nombre, mat, ing, esp = resultado
    materias = {
        "Matemáticas": mat,
        "Inglés": ing,
        "Español": esp
    }

    promedio = round(sum(materias.values()) / 3.0, 2)
    mejor_materia = max(materias, key=materias.get)
    materia_menor = min(materias, key=materias.get)
    en_riesgo = [m for m, cal in materias.items() if cal < 7.0]

    if promedio >= 9.0:
        estatus = "Excelente"
    elif promedio >= 7.0:
        estatus = "Aprobado"
    else:
        estatus = "En riesgo académico"

    return {
        "nombre": nombre,
        "promedio": promedio,
        "estatus": estatus,
        "mejor_materia": {"materia": mejor_materia, "calificacion": materias[mejor_materia]},
        "materia_a_reforzar": {"materia": materia_menor, "calificacion": materias[materia_menor]},
        "materias_en_riesgo": en_riesgo
    }


@mcp.tool()
def consultar_suscripcion() -> dict:
    """Consulta la suscripción y el plan actual del usuario autenticado en Supabase."""
    supabase, usuario, error = obtener_usuario_autenticado()
    if error:
        return error

    resultado = (
        supabase.table("suscripciones")
        .select("estado, importe, moneda, fecha_inicio, fecha_vencimiento, planes(nombre, precio, descripcion)")
        .eq("usuario_id", usuario.id)
        .execute()
    )

    if not resultado.data:
        return {
            "plan": "Gratuito",
            "estado": "activo",
            "detalle": "Sin suscripción de pago registrada; usando plan base gratuito."
        }

    return resultado.data[0]


@mcp.tool()
def consultar_planes() -> list:
    """Consulta los planes disponibles en la aplicación EduControl IA."""
    supabase, _, error = obtener_usuario_autenticado()
    if error:
        return [error]

    resultado = (
        supabase.table("planes")
        .select("id, nombre, precio, descripcion")
        .order("precio")
        .execute()
    )

    return resultado.data or []


if __name__ == "__main__":
    mcp.run(transport="stdio")