from conexion_supabase import conectar_supabase_admin
from pagos import verificar_pago


def registrar_suscripcion(session_id, estudiante_id, correo):

    # Verificar el pago directamente con Stripe
    pago = verificar_pago(
        session_id,
        estudiante_id,
        correo
    )

    supabase = conectar_supabase_admin()

    # Buscar el perfil del estudiante
    perfil = supabase.table("perfiles").select(
        "id, correo, estudiante_id"
    ).eq(
        "estudiante_id", estudiante_id
    ).execute()

    if not perfil.data:
        raise ValueError("No se encontró el perfil del estudiante.")

    usuario = perfil.data[0]

    if usuario["correo"].lower() != correo.lower():
        raise ValueError("El correo del estudiante no coincide.")

    usuario_id = usuario["id"]

    # Buscar el plan Premium
    plan = supabase.table("planes").select(
        "id"
    ).eq(
        "nombre", "Premium"
    ).execute()

    if not plan.data:
        raise ValueError("No se encontró el plan Premium.")

    plan_id = plan.data[0]["id"]

    # Comprobar si ya existe una suscripción
    existente = supabase.table("suscripciones").select(
        "*"
    ).eq(
        "usuario_id", usuario_id
    ).execute()

    if existente.data:

        registro = existente.data[0]

        if registro["stripe_session_id"] == session_id:
            return registro

        if (
            registro["estado"] == "activo"
            and registro["stripe_subscription_id"]
        ):
            raise ValueError(
                "El estudiante ya tiene una suscripción registrada."
            )

    # Preparar los datos de la suscripción
    datos = {
        "usuario_id": usuario_id,
        "plan_id": plan_id,
        "estado": "activo",
        "stripe_session_id": pago["stripe_session_id"],
        "stripe_customer_id": pago["stripe_customer_id"],
        "stripe_subscription_id": pago["stripe_subscription_id"],
        "importe": pago["importe"],
        "moneda": pago["moneda"]
    }

    # Registrar o actualizar la suscripción
    resultado = supabase.table("suscripciones").upsert(
        datos,
        on_conflict="usuario_id"
    ).execute()

    if not resultado.data:
        raise ValueError("No se pudo registrar la suscripción.")

    return resultado.data[0]