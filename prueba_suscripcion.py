import json

from suscripciones import registrar_suscripcion

session_id = input(
    "Introduce el ID de la sesión de Stripe: "
).strip()

try:

    resultado = registrar_suscripcion(
        session_id=session_id,
        estudiante_id=1,
        correo="estudiante@educontrol.com"
    )

    print("\nSuscripción registrada correctamente.\n")

    print(json.dumps(
        resultado,
        indent=4,
        ensure_ascii=False
    ))

except Exception as error:

    print("Error:", error)