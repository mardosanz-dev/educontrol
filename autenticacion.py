import streamlit as st
from conexion_supabase import conectar_supabase


def iniciar_sesion():
    st.subheader("Iniciar sesión")

    with st.form("formulario_login"):
        correo = st.text_input("Correo electrónico")
        password = st.text_input("Contraseña", type="password")
        ingresar = st.form_submit_button("Ingresar")

    if ingresar:
        try:
            supabase = conectar_supabase()

            respuesta = supabase.auth.sign_in_with_password({
                "email": correo,
                "password": password
            })

            perfil = supabase.table("perfiles").select("*").eq(
                "id", respuesta.user.id
            ).single().execute()

            st.session_state["supabase"] = supabase
            st.session_state["usuario"] = perfil.data
            st.session_state["access_token"] = respuesta.session.access_token

            st.rerun()

        except Exception as e:
              st.error("No se pudo iniciar sesión.")
              st.write("Detalle del error:", str(e))


def cerrar_sesion():
    try:
        st.session_state["supabase"].auth.sign_out()
    finally:
        st.session_state.clear()
        st.rerun()