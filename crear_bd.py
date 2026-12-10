import sqlite3
import random
from pathlib import Path

RUTA_BD = Path(__file__).resolve().parent / "escuela.db"


def inicializar_bd():
    # 1. Conectar o crear la base de datos en la carpeta del proyecto
    conexion = sqlite3.connect(RUTA_BD)
    cursor = conexion.cursor()

    # 2. Crear la tabla de estudiantes
    cursor.execute("DROP TABLE IF EXISTS estudiantes")
    cursor.execute("""
        CREATE TABLE estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            matematicas REAL NOT NULL,
            ingles REAL NOT NULL,
            espanol REAL NOT NULL
        )
    """)

    # 3. Listas para generar 100 nombres realistas
    nombres = [
        "Sofía", "Mateo", "Valentina", "Santiago", "Regina", "Sebastián", "Camila", "Leonardo",
        "Valeria", "Matías", "Ximena", "Emiliano", "Victoria", "Diego", "Renata", "Daniel",
        "María", "Alejandro", "Natalia", "Gabriel", "Daniela", "Lucas", "Fernanda", "Nicolás",
        "Andrea", "Samuel", "Paula", "David", "Mariana", "Carlos", "Lucía", "Javier", "Elena",
        "Adrián", "Isabella", "Miguel", "Gabriela", "Jorge", "Ana", "Luis", "Sara", "Fernando",
        "Mónica", "Ricardo", "Patricia", "Eduardo", "Laura", "Roberto", "Claudia", "Andrés"
    ]

    apellidos = [
        "García", "Rodríguez", "Martínez", "Hernández", "López", "González", "Pérez", "Sánchez",
        "Ramírez", "Cruz", "Flores", "Gómez", "Morales", "Vázquez", "Reyes", "Jiménez", "Torres",
        "Díaz", "Gutiérrez", "Ruiz", "Mendoza", "Aguilar", "Ortiz", "Moreno", "Castillo"
    ]

    # 4. Insertar 100 registros con calificaciones aleatorias (entre 5.0 y 10.0)
    random.seed(42)
    registros = []
    for _ in range(100):
        nombre_completo = f"{random.choice(nombres)} {random.choice(apellidos)} {random.choice(apellidos)}"
        matematicas = round(random.uniform(5.0, 10.0), 1)
        ingles = round(random.uniform(5.0, 10.0), 1)
        espanol = round(random.uniform(5.0, 10.0), 1)
        registros.append((nombre_completo, matematicas, ingles, espanol))

    cursor.executemany("""
        INSERT INTO estudiantes (nombre, matematicas, ingles, espanol)
        VALUES (?, ?, ?, ?)
    """, registros)

    conexion.commit()
    conexion.close()
    print(f"¡Listo! Base de datos '{RUTA_BD}' creada con 100 estudiantes.")


if __name__ == "__main__":
    inicializar_bd()