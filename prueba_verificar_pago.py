
import json

from pagos import verificar_pago

session_id = input("Introduce el ID de la sesión de Stripe: ").strip()

try:

    resultado = verificar_pago(
        session_id=session_id,
        estudiante_id=1,
        correo="estudiante@educontrol.com"
    )

    print("\nPago verificado correctamente.\n")

    print(json.dumps(
        resultado,
        indent=4,
        ensure_ascii=False
    ))

except Exception as error:

    print("Error al verificar el pago:", error)
