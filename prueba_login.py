import streamlit as st
from autenticacion import iniciar_sesion, cerrar_sesion

st.set_page_config(
    page_title="EduControl IA",
    page_icon="🎓"
)

st.title("🎓 EduControl IA")

if "usuario" not in st.session_state:
    iniciar_sesion()

else:
    usuario = st.session_state["usuario"]

    st.success("Inicio de sesión correcto")

    st.write("Nombre:", usuario["nombre"])
    st.write("Correo:", usuario["correo"])
    st.write("Rol:", usuario["rol"])
    st.write("ID del estudiante:", usuario["estudiante_id"])

    if st.button("Cerrar sesión"):
        cerrar_sesion()