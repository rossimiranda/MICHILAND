import sqlite3
import random
from datetime import datetime

def get_connection():
    return sqlite3.connect("./ADOPCIONES_MICHILAND.db")

#insertar los datos en la base de datos 
def insertar_gatos():
    conn = get_connection()
    cursor = conn.cursor()
    datos = [
        (1, 'Luna', 2, 'hembra', 'gato comun europeo','si', 'IMG/luna.jpg'),
    (2, 'Simba', 1, 'macho', 'siames', 'si', 'IMG/simba.jpg'),
    (3, 'Nala', 3, 'hembra', 'gato comun europeo', 'No', 'IMG/nala.jpg'),
    (4, 'Tom', 5, 'macho', 'abisinio', 'si', 'IMG/tom.jpg'),
    (5, 'Misu', 4, 'hembra', 'persa', 'No', 'IMG/misu.jpg')
        ]
    
    cursor.executemany("""INSERT INTO GATOS (ID_GATO, NOMBRE, EDAD, SEXO, RAZA, ESTERILIZADO, FOTO) VALUES (?,?,?,?,?,?,?)""",
    datos )
    
    conn.commit()
    conn.close()


insertar_gatos()