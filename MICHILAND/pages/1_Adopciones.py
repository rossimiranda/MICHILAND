import streamlit as st
import sqlite3
import random
from datetime import datetime 

#conexión a la base datos

def get_connection():
    return sqlite3.connect("./ADOPCIONES_MICHILAND.db")


# Obtener gatos de la BD
def obtener_gatos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ID_GATO, NOMBRE, EDAD, SEXO, RAZA, ESTERILIZADO, FOTO FROM GATOS")
    gatos = cursor.fetchall()
    conn.close()
    return gatos

def pantalla_gatos():
    
    gatos = obtener_gatos()
    

    for gato in gatos:
        id_gato, nombre, edad, sexo, raza, esterilizado, foto = gato
        col1, col2 = st.columns([1, 3])
        with col1:
            st.image(foto, width=150) 
        with col2:
            st.markdown(f"**Nombre:** {nombre}")
            st.markdown(f"**Edad:** {edad} años")
            st.markdown(f"**Raza:** {raza}")
            st.markdown(f"**Esterilizado:** {esterilizado}")
        st.markdown("---")


#configuracion pagina

st.set_page_config(page_title="Adopciones", page_icon="🐾")
st.sidebar.header("Adopciones")

st.markdown("# Nuestros gatos")
st.markdown("<br><br>", unsafe_allow_html=True)

from pie import mostrar_pie
mostrar_pie() 

pantalla_gatos()


