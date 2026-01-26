import streamlit as st
import sqlite3
import random
from datetime import datetime 

#conexión a la base datos

def get_connection():
    return sqlite3.connect("./ADOPCIONES_MICHILAND.db")

#primer estado de pantalla independiente de si es empleado o particular

st.image("IMG/logomichiland.png", width=600)

st.write("# Bienvenidos a Michiland, un lugar donde cada gato encuentra cuidado, respeto y una nueva oportunidad.", "🐾")

st.write("<br><br>", unsafe_allow_html=True)
st.write(
    """En Michiland protegemos, cuidamos y damos hogar a gatos en
        situación de abandono. Rescatamos, rehabilitamos y buscamos
        familias responsables que les ofrezcan una nueva oportunidad.
        Creemos en el respeto, la educación y el amor como pilares para
        cambiar vidas felinas."""
)


