import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


# ==========================================
# CONEXIÓN NORMAL
# ==========================================

def conectar_supabase() -> Client:

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError(
            "Faltan las credenciales de Supabase."
        )

    return create_client(url, key)


# ==========================================
# CONEXIÓN ADMINISTRATIVA
# ==========================================

def conectar_supabase_admin() -> Client:

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

    if not url or not key:
        raise ValueError(
            "Faltan las credenciales administrativas."
        )

    return create_client(url, key)


# ==========================================
# PRUEBAS DE CONEXIÓN
# ==========================================

if __name__ == "__main__":

    try:

        supabase = conectar_supabase()

        supabase.auth.get_session()

        print("Conexión normal inicializada correctamente.")

        supabase_admin = conectar_supabase_admin()

        supabase_admin.table("planes").select(
            "id"
        ).limit(1).execute()

        print("Conexión administrativa realizada correctamente.")

    except Exception as e:

        print("Error:", e)