
from pagos import crear_sesion_pago

try:

    enlace = crear_sesion_pago(
        correo="estudiante@educontrol.com",
        estudiante_id=1
    )

    print("Sesión de pago creada correctamente.")
    print("Enlace de pago:")
    print(enlace)

except Exception as error:

    print("Error:", error)