
import os
import stripe

from dotenv import load_dotenv

load_dotenv()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

PRICE_ID = os.getenv("STRIPE_PRICE_ID")

URL_APP = "http://localhost:8501"


# ==========================================
# CREAR SESIÓN DE PAGO
# ==========================================

def crear_sesion_pago(correo, estudiante_id):

    if not stripe.api_key:
        raise ValueError("No se encontró la clave de Stripe.")

    if not stripe.api_key.startswith("sk_test_"):
        raise ValueError("Debes utilizar el entorno de pruebas.")

    if not PRICE_ID:
        raise ValueError("No se encontró el ID del precio.")

    sesion = stripe.checkout.Session.create(

        allowed_payment_method_types=["card"],

        mode="subscription",

        customer_email=correo,

        client_reference_id=str(estudiante_id),

        line_items=[
            {
                "price": PRICE_ID,
                "quantity": 1
            }
        ],

        metadata={
            "estudiante_id": str(estudiante_id)
        },

        success_url=(
            URL_APP
            + "/?pago=exitoso"
            + "&session_id={CHECKOUT_SESSION_ID}"
        ),

        cancel_url=URL_APP + "/?pago=cancelado"

    )

    return sesion.url


# ==========================================
# VERIFICAR PAGO
# ==========================================

def verificar_pago(session_id, estudiante_id, correo):

    if not stripe.api_key or not stripe.api_key.startswith("sk_test_"):
        raise ValueError("Stripe no está configurado en modo de prueba.")

    if not session_id or not session_id.startswith("cs_test_"):
        raise ValueError("Identificador de sesión inválido.")

    sesion = stripe.checkout.Session.retrieve(
        session_id,
        expand=["subscription", "line_items"]
    )

    # Verificar entorno de pruebas
    if sesion.livemode:
        raise ValueError("No se permiten pagos reales.")

    # Verificar tipo de operación
    if sesion.mode != "subscription":
        raise ValueError("La operación no es una suscripción.")

    # Verificar que el pago se completó
    if sesion.status != "complete":
        raise ValueError("La sesión de pago no está completa.")

    if sesion.payment_status != "paid":
        raise ValueError("El pago no ha sido confirmado.")

    # Verificar identidad del estudiante
    if sesion.client_reference_id != str(estudiante_id):
        raise ValueError("El pago pertenece a otro estudiante.")

    metadata = sesion.metadata.to_dict()

    if metadata.get("estudiante_id") != str(estudiante_id):
        raise ValueError("El identificador del estudiante no coincide.")

    # Verificar correo electrónico
    correo_pago = sesion.customer_details.email

    if not correo_pago or correo_pago.lower() != correo.lower():
        raise ValueError("El correo electrónico no coincide.")

    # Verificar producto contratado
    productos = sesion.line_items.data

    if (
        not PRICE_ID
        or len(productos) != 1
        or productos[0].price.id != PRICE_ID
        or productos[0].quantity != 1
    ):
        raise ValueError("El precio contratado no es válido.")

    # Verificar estado de la suscripción
    suscripcion = sesion.subscription

    if not suscripcion or suscripcion.status != "active":
        raise ValueError("La suscripción no está activa.")

    return {
        "pago_exitoso": True,
        "estudiante_id": estudiante_id,
        "correo": correo_pago,
        "plan": "premium",
        "estado": suscripcion.status,
        "stripe_session_id": sesion.id,
        "stripe_customer_id": sesion.customer,
        "stripe_subscription_id": suscripcion.id,
        "importe": sesion.amount_total / 100,
        "moneda": sesion.currency.upper()
    }
