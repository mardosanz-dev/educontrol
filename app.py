import os
import sqlite3
import traceback
import streamlit as st

from pathlib import Path
from html import escape
from datetime import datetime, timezone
from dotenv import load_dotenv
from autenticacion import iniciar_sesion, cerrar_sesion
from cliente_mcp import preguntar_chatbot
from pagos import crear_sesion_pago
from suscripciones import registrar_suscripcion
from crear_bd import inicializar_bd


load_dotenv()

# Verificar que escuela.db exista y tenga la tabla 'estudiantes' poblada
RUTA_BD = Path(__file__).resolve().parent / "escuela.db"
necesita_bd = not RUTA_BD.exists() or RUTA_BD.stat().st_size == 0

if not necesita_bd:
    try:
        with sqlite3.connect(RUTA_BD) as con:
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM estudiantes")
            if cur.fetchone()[0] == 0:
                necesita_bd = True
    except Exception:
        necesita_bd = True

if necesita_bd:
    try:
        inicializar_bd()
    except Exception:
        traceback.print_exc()


# ==========================================
# CONFIGURACIÓN DE LA PÁGINA
# ==========================================

st.set_page_config(
    page_title="EduControl IA",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# ESTILOS CSS
# ==========================================

st.markdown("""
<style>

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background-color: #0f172a;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] a {
        color: #e2e8f0;
    }

    .encabezado {
        background: linear-gradient(
            120deg, #0f172a, #1d4ed8
        );
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin-bottom: 24px;
    }

    .encabezado h1 {
        color: white;
        font-size: 36px;
        margin: 0;
    }

    .encabezado p {
        color: #dbeafe;
        font-size: 16px;
        margin-top: 8px;
    }

    .bienvenida {
        background-color: #eff6ff;
        border-left: 5px solid #2563eb;
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 24px;
        color: #1e3a8a;
    }

    .bienvenida h3 {
        color: #1e3a8a;
        margin: 0;
    }

    .perfil {
        background-color: #1e293b;
        border: 1px solid #334155;
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        color: white;
    }

    .perfil-icono {
        font-size: 48px;
        margin-bottom: 10px;
    }

    .perfil h3 {
        color: white;
        font-size: 18px;
    }

    .perfil p {
        color: #94a3b8;
        font-size: 13px;
        overflow-wrap: anywhere;
    }

    .estado {
        color: #4ade80;
        font-size: 13px;
        text-align: center;
        margin-top: 15px;
    }

    div.stButton > button {
        width: 100%;
        border-radius: 10px;
        min-height: 45px;
        font-weight: 500;
        transition: all 0.2s;
    }

    div.stButton > button:hover {
        border-color: #3b82f6;
        color: #3b82f6;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid #64748b33;
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 10px;
    }

    .pie-pagina {
        text-align: center;
        color: #94a3b8;
        font-size: 12px;
        padding: 15px;
    }

    @media (max-width: 600px) {

        .encabezado {
            padding: 20px;
        }

        .encabezado h1 {
            font-size: 26px;
        }

        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }

</style>
""", unsafe_allow_html=True)


# ==========================================
# ENCABEZADO PRINCIPAL
# ==========================================

st.markdown("""
<div class="encabezado">
    <h1>🎓 EduControl IA</h1>
    <p>Asistente inteligente de consulta y análisis académico</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# VERIFICAR AUTENTICACIÓN
# ==========================================

if "usuario" not in st.session_state:
    iniciar_sesion()
    st.stop()

usuario = st.session_state["usuario"]


# ==========================================
# VERIFICAR PERMISOS
# ==========================================

if usuario.get("rol") != "estudiante":
    st.warning("Esta versión está destinada a estudiantes.")
    if st.button("Cerrar sesión"):
        cerrar_sesion()
        st.stop()
    st.stop()


# ==========================================
# CONSULTAR Y PROCESAR SUSCRIPCIÓN
# ==========================================

supabase = st.session_state["supabase"]
try:
    sesion_auth = supabase.auth.get_session()
    if sesion_auth is None:
        st.warning("Tu sesión ha expirado. Vuelve a iniciar sesión.")
        st.stop()
    identidad = supabase.auth.get_user(sesion_auth.access_token).user
    if identidad is None:
        st.error("No se pudo verificar tu identidad.")
        st.stop()
    perfil = supabase.table("perfiles").select("id,correo,estudiante_id,rol").eq("id", identidad.id).single().execute().data
    if perfil["rol"] != "estudiante" or perfil["estudiante_id"] != usuario["estudiante_id"]:
        st.error("El perfil autenticado no coincide.")
        st.stop()
except Exception:
    traceback.print_exc()
    st.error("No se pudo verificar la sesión del estudiante.")
    st.stop()

if st.query_params.get("pago") == "exitoso":
    try:
        with st.spinner("Verificando pago con Stripe..."):
            registrar_suscripcion(
                session_id=st.query_params.get("session_id", ""),
                estudiante_id=perfil["estudiante_id"],
                correo=perfil["correo"]
            )
        st.session_state.pop("enlace_pago", None)
        st.query_params.clear()
        st.success("¡Pago verificado! Tu suscripción fue registrada.")
    except Exception:
        traceback.print_exc()
        st.error("No se pudo registrar el pago. Verifica que ingresaste con la cuenta correcta.")
        if st.button("Descartar aviso de pago"):
            st.query_params.clear()
            st.rerun()
elif st.query_params.get("pago") == "cancelado":
    st.query_params.clear()
    st.session_state.pop("enlace_pago", None)
    st.info("Proceso de pago cancelado.")

premium = False
plan_disponible = False
try:
    registros = supabase.table("suscripciones").select("plan_id,estado,fecha_vencimiento").eq("usuario_id", identidad.id).execute().data
    for registro in registros:
        vencimiento = registro.get("fecha_vencimiento")
        vigente = not vencimiento or datetime.fromisoformat(vencimiento.replace("Z", "+00:00")) > datetime.now(timezone.utc)
        if registro["plan_id"] == 2 and registro["estado"] == "activo" and vigente:
            premium = True
    plan_disponible = True
except Exception:
    traceback.print_exc()


# ==========================================
# VERIFICAR CLAVE DE GEMINI
# ==========================================

if not os.getenv("GEMINI_API_KEY"):
    st.error("El asistente académico no está configurado.")
    st.stop()


# ==========================================
# INICIALIZAR HISTORIAL
# ==========================================

if "mensajes" not in st.session_state:
    st.session_state["mensajes"] = []

nombre = escape(str(usuario.get("nombre") or "Estudiante"))
correo = escape(str(usuario.get("correo") or ""))


# ==========================================
# MENÚ LATERAL
# ==========================================

with st.sidebar:

    st.markdown("## 🎓 EduControl IA")
    st.caption("Portal académico inteligente")
    st.divider()

    st.markdown(f"""
<div class="perfil">
<div class="perfil-icono">👤</div>
<h3>{nombre}</h3>
<p>{correo}</p>
<p>Rol: Estudiante</p>
</div>
<div class="estado">● Sesión activa</div>
""", unsafe_allow_html=True)

    st.divider()

    st.subheader("📚 Servicios académicos")
    st.markdown("""
- Consulta de calificaciones.
- Promedio general y rendimiento.
- Perfil académico y suscripción.
- Recomendaciones personalizadas (Premium).
    """)

    st.divider()

    # ==========================================
    # SUSCRIPCIÓN PREMIUM
    # ==========================================

    st.subheader("👑 Mi suscripción")

    if not plan_disponible:
        st.warning("No se pudo consultar tu suscripción. Intenta nuevamente.")
    elif premium:
        st.session_state.pop("enlace_pago", None)
        st.markdown("### EduControl IA Premium")
        st.success("Suscripción activa")
        st.markdown("**$49.00 MXN / mes**")
        st.markdown("- Análisis avanzado del rendimiento.\n- Recomendaciones académicas avanzadas.")
    else:
        st.caption("Plan actual: Gratuito")
        st.markdown("### EduControl IA Premium")
        st.markdown("**$49.00 MXN / mes**")
        st.markdown("""
- Análisis avanzado del rendimiento.
- Recomendaciones académicas avanzadas.
        """)

        if st.button("💳 Contratar Premium", key="contratar_premium"):
            try:
                with st.spinner("Conectando con Stripe..."):
                    sesion = st.session_state["supabase"].auth.get_session()
                    if sesion is None:
                        st.warning("Tu sesión ha expirado.")
                    else:
                        enlace_pago = crear_sesion_pago(
                            correo=usuario["correo"],
                            estudiante_id=usuario["estudiante_id"]
                        )
                        st.session_state["enlace_pago"] = enlace_pago
            except Exception:
                traceback.print_exc()
                st.error("No se pudo generar el enlace de pago.")

        if st.session_state.get("enlace_pago"):
            st.link_button("Continuar al pago", st.session_state["enlace_pago"])

    st.caption("🔒 Stripe | Entorno de pruebas")
    st.divider()

    if st.button("🗑️ Limpiar conversación", key="limpiar"):
        st.session_state["mensajes"] = []
        st.rerun()

    if st.button("🚪 Cerrar sesión", key="salir"):
        st.session_state.pop("mensajes", None)
        st.session_state.pop("enlace_pago", None)
        cerrar_sesion()
        st.stop()

    st.divider()
    st.caption("EduControl IA | Versión 1.0")


# ==========================================
# TARJETA DE BIENVENIDA
# ==========================================

mensaje_bienvenida = (
    "Consulta tu información académica y recibe recomendaciones personalizadas con tu plan Premium."
    if premium
    else "Consulta tus calificaciones, promedio y perfil académico (activa Premium para desbloquear análisis y recomendaciones)."
)

st.markdown(f"""
<div class="bienvenida">
<h3>👋 ¡Bienvenido, {nombre}!</h3>
<p>{mensaje_bienvenida}</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# BOTONES DE CONSULTAS RÁPIDAS
# ==========================================

st.subheader("⚡ Consultas rápidas")

col1, col2, col3, col4, col5 = st.columns(5)

pregunta_rapida = None

with col1:
    if st.button("📋 Calificaciones", key="calificaciones"):
        pregunta_rapida = "¿Cuáles son mis calificaciones actuales?"

with col2:
    if st.button("📊 Mi promedio", key="promedio"):
        pregunta_rapida = "¿Cuál es mi promedio general?"

with col3:
    etiqueta_rendimiento = "📈 Rendimiento" if premium else "🔒 Rendimiento (Premium)"
    if st.button(etiqueta_rendimiento, key="recomendaciones"):
        pregunta_rapida = "Analiza mi rendimiento académico, dime cuál es mi mejor materia, cuál debo reforzar y qué recomendaciones me das."

with col4:
    if st.button("👤 Mi perfil", key="perfil"):
        pregunta_rapida = "¿Cuáles son los datos de mi perfil académico?"

with col5:
    if st.button("👑 Mi plan", key="mi_plan"):
        pregunta_rapida = "¿Cuál es el estado de mi suscripción actual y qué planes existen en EduControl IA?"

st.divider()


# ==========================================
# ASISTENTE ACADÉMICO
# ==========================================

st.subheader("🤖 Asistente académico")
st.caption("Consulta tu información mediante inteligencia artificial y herramientas MCP.")

if not st.session_state["mensajes"]:
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown(
            "¡Hola! Soy **EduControl IA**, "
            "tu asistente académico inteligente. "
            "Puedo ayudarte a consultar tus calificaciones, "
            "revisar tu perfil y consultar el estado de tu suscripción."
        )

for mensaje in st.session_state["mensajes"]:
    avatar = "🤖" if mensaje["role"] == "assistant" else "👤"
    with st.chat_message(mensaje["role"], avatar=avatar):
        st.markdown(mensaje["content"])


# ==========================================
# ENTRADA DEL USUARIO
# ==========================================

pregunta_escrita = st.chat_input("Escribe tu pregunta académica...")
pregunta = pregunta_rapida or pregunta_escrita


# ==========================================
# PROCESAR CONSULTA
# ==========================================

if pregunta:
    st.session_state["mensajes"].append({
        "role": "user",
        "content": pregunta
    })

    with st.chat_message("user", avatar="👤"):
        st.markdown(pregunta)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("EduControl IA está analizando tu consulta..."):
            try:
                sesion = st.session_state["supabase"].auth.get_session()
                if sesion is None:
                    respuesta = "Tu sesión ha expirado. Cierra sesión e inicia nuevamente."
                else:
                    token = sesion.access_token
                    respuesta = preguntar_chatbot(
                        pregunta,
                        token,
                        usuario["estudiante_id"],
                        es_premium=premium
                    )
            except Exception:
                traceback.print_exc()
                respuesta = "Ocurrió un problema al realizar la consulta. Por favor, inténtalo nuevamente."

        st.markdown(respuesta)
        st.session_state["mensajes"].append({
            "role": "assistant",
            "content": respuesta
        })


# ==========================================
# PIE DE PÁGINA
# ==========================================

st.divider()

st.markdown("""
<div class="pie-pagina">
EduControl IA © 2026<br>
Desarrollado con Python, Streamlit, Gemini IA, MCP, Supabase y SQLite.
</div>
""", unsafe_allow_html=True)