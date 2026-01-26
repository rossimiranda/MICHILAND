import sqlite3
from datetime import datetime

def get_connection():
    return sqlite3.connect("./ADOPCIONES_MICHILAND.db")

def registrar_modificacion(empleado, accion):
    conn = get_connection()
    cursor = conn.cursor()
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        UPDATE EMPLEADOS
        SET FECHA_ACTUAL = ?, MODIFICACION = ?
        WHERE EMAIL = ?
    """, (fecha, accion, empleado))


    conn.commit()
    conn.close()
