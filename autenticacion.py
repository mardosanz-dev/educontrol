import streamlit as st
from conexion_supabase import conectar_supabase

MAX_INTENTOS_LOGIN = 5


def iniciar_sesion():
    st.subheader("Iniciar sesión")

    if "intentos_login" not in st.session_state:
        st.session_state["intentos_login"] = 0

    if st.session_state["intentos_login"] >= MAX_INTENTOS_LOGIN:
        st.error("Has excedido el número máximo de intentos. Recarga la página o intenta más tarde.")
        return

    with st.form("formulario_login"):
        correo = st.text_input("Correo electrónico").strip()
        password = st.text_input("Contraseña", type="password")
        ingresar = st.form_submit_button("Ingresar")

    if ingresar:
        if not correo or not password:
            st.warning("Por favor, ingresa tu correo electrónico y contraseña.")
            return

        try:
            supabase = conectar_supabase()

            respuesta = supabase.auth.sign_in_with_password({
                "email": correo,
                "password": password
            })

            perfil = supabase.table("perfiles").select("*").eq(
                "id", respuesta.user.id
            ).single().execute()

            if not perfil.data:
                st.error("No se encontró un perfil asociado a esta cuenta.")
                return

            st.session_state["intentos_login"] = 0
            st.session_state["supabase"] = supabase
            st.session_state["usuario"] = perfil.data
            st.session_state["access_token"] = respuesta.session.access_token

            st.rerun()

        except Exception:
            st.session_state["intentos_login"] += 1
            restantes = MAX_INTENTOS_LOGIN - st.session_state["intentos_login"]
            st.error(f"Credenciales inválidas o error de acceso. Intentos restantes: {max(0, restantes)}.")


def cerrar_sesion():
    try:
        if "supabase" in st.session_state:
            st.session_state["supabase"].auth.sign_out()
    finally:
        st.session_state.clear()
        st.rerun()