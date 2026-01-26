#pie de pagina con actualizacion fecha cada vez que toco el codigo 
from datetime import datetime
import streamlit as st

def mostrar_pie():
    fecha_actual = datetime.today().strftime("%d/%m/%Y")
    
    
    
    st.markdown(
        f"""
        <style>
        .footer {{
            position: fixed;
            bottom: 0;
            width: 100%;
            text-align: center;
            font-size: 12px;
            padding: 10px;
        }}
        </style>
        <div class="footer">
            Michiland © 2025 | Creado por rossi | Última actualización: {fecha_actual}
        </div>
        """,
        unsafe_allow_html=True
    )