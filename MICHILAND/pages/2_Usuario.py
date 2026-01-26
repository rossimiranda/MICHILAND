import streamlit as st
import sqlite3
import random
from datetime import datetime

#conexión a la base datos
def get_connection():
    return sqlite3.connect("./ADOPCIONES_MICHILAND.db")


# Pantalla inicial
def pantalla_inicial():

    #espacio para baja los botones
    st.markdown("<br><br>", unsafe_allow_html=True) # <br> paraq ue los botones noq ueden pegados a la imagen
    
    col1, col2, col3= st.columns([1,2,1])
    with col2:
        st.image("IMG/gatos.jpg", width=600)
        st.markdown("<div style='text-align:center;'>", unsafe_allow_html=True)
        if st.button (("Quiero adoptar"), use_container_width=True):
            st.session_state.perfil = "particular"
            st.session_state.pantalla = "datos"
        if st.button (("Estado adopción"), use_container_width=True):
            st.session_state.pantalla = "estado"
        st.markdown("</div>", unsafe_allow_html=True)

#2- PANTALLA DE DATOS 
def pantalla_datos():
    opciones_menu = []

    st.header("Datos usuario")
    if "perfil" not in st.session_state:
        st.session_state.perfil = "particular"
        
    if st.session_state.perfil == "particular":
        nombre = st.text_input("Nombre")
        apellidos = st.text_input("Apellidos")
        edad = st.number_input("Edad", min_value=0, max_value=120, step=1)
        ciudad = st.text_input("Ciudad")
        codigo_postal = st.text_input("Código Postal")
       
        col1, col2 = st.columns([1, 3])
        with col1:
            prefijo = st.selectbox("Prefijo", ["+34", "+33", "+39", "+44"])
        with col2:
            numero = st.text_input("Número Teléfono")
                 
        telefono = f"{prefijo} {numero}" if numero else ""      
        
        
        email = st.text_input("Email")

        if st.button("Guardar datos"):
            if not nombre or not apellidos or not telefono:
                st.warning("Rellena todos los campos antes de guardar.")
                return
            try:
                conn = get_connection()
                cursor = conn.cursor()
                fecha_soli = datetime.now().date()
                
                cursor.execute(""" \
                    INSERT INTO DATOS_USUARIO (  \
                        NOMBRE, APELLIDOS, EDAD, CIUDAD, CODIGO_POSTAL,  \
                        TELEFONO, EMAIL\
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        ( nombre, apellidos, edad, ciudad, codigo_postal,
                        telefono, email, "particular"
                    ))
                conn.commit()
                id_usuario = cursor.lastrowid
                st.session_state.id_usuario = id_usuario
                
                st.success("Datos guardados correctamente 🐾")
                st.write("ID guardado:", id_usuario)
                st.session_state.pantalla = "adoptar"
            
            except Exception as e:
                st.error(f"Error al guardar: {e}")
            finally:
                conn.close()
       


def pantalla_adoptar():
    opciones_menu = []
    st.header ("Quiero adoptar a:")
    
    fecha_soli=datetime.now().date()
    
    #obtener gatos
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ID_GATO, NOMBRE FROM GATOS")
    gatos = cursor.fetchall()
    conn.close()
   
    #diccionario para mostrar los nombres y recuperar ID 
    gatos_dict={nombre:gid for gid, nombre in gatos}
    
    #seleccionar gato   
    gato_seleccionado=st.selectbox('Introduce a tu futuro michi hijo/os?',list(gatos_dict.keys()))
    
    #texto 
    motivo_adopcion=st.text_area('Explica por qué quieres adoptar')
    
    id_usuario=st.session_state.get("id_usuario") #aqui quieror relacionaro con el id del usuario que previamente relleno la tabla de datos_usuario 

    if id_usuario is None:
        st.warning("No se ha detectado el usuario. Vuelve a la pantalla de datos.")
        return
    if st.button('Enviar adopción'):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            id_gato=gatos_dict[gato_seleccionado]
            # Comprobar si ya existe la solicitud
            cursor.execute("""
                SELECT 1 FROM ADOP_GATOS
                WHERE ID_USUARIO = ? AND ID_GATO = ?
            """, (id_usuario, id_gato))
            existe = cursor.fetchone()

            if existe:
                st.warning("Ya has solicitado adoptar a este michi.")
            else:
                cursor.execute("""
                    INSERT INTO ADOP_GATOS (
                        ID_USUARIO, ID_GATO, FECHA_SOLI, MOTIVO_ADOPCION
                    ) VALUES (?, ?, ?, ?)
                """, (id_usuario, id_gato, fecha_soli, motivo_adopcion))
                conn.commit()
                st.success(f"Adopción registrada: {gato_seleccionado}")
                st.session_state.pantalla = 'Michitest'
        except Exception as e:
            st.error(f"Error al registrar adopción: {e}")
        finally:
            conn.close()

def pantalla_michitest():
    opciones_menu = []
    
    st.header("Michitest")
    
    id_usuario = st.session_state.get("id_usuario", None)
    
    if id_usuario is None:
        st.warning("No se ha detectado el usuario. Vuelve a la pantalla de datos.")
        return

    vivienda = st.selectbox("¿Dónde vives?", ["Piso", "Casa", "Casa con jardín", "Otro"])
    propiedad = st.selectbox("¿La vivienda es propia o alquilada?", ["Propia", "Alquilada"])
    mascotas_antes = st.radio("¿Has tenido mascotas antes?", ["Sí", "No"])
    compromiso = st.slider("¿Qué tan comprometido estás con la adopción?", 1, 10)
    tiempo_fuera = st.selectbox("¿Cuánto tiempo pasas fuera de casa al día?", ["Menos de 4h", "4-8h", "Más de 8h"])
    otros_animales = st.text_input("¿Tienes otros animales en casa?")
    relacion_animales = st.text_area("¿Cómo te relacionas con los animales?")

    if st.button("Enviar Michitest"):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO QUESTIONARIO (
                    ID_USUARIO, VIVIENDA, PROPIEDAD, MASCOTAS_ANTES,
                    COMPROMISO, TIEMPO_FUERA, OTROS_ANIMALES, RELACION_ANIMALES
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                id_usuario, vivienda, propiedad, mascotas_antes,
                str(compromiso), tiempo_fuera, otros_animales, relacion_animales
            ))
            conn.commit()
            st.success("Michitest enviado correctamente 🐾")
            st.session_state.pantalla = 'estado'
        except Exception as e:
            st.error(f"Error al guardar el Michitest: {e}")
        finally:
            conn.close()


def pantalla_estado():

    opciones_menu = []
    
    st.header('Estado de tu adopción')
    adopciones = None #evitar errores

    # pedir el nombre del usuario
    nombre_usuario = st.text_input("Introduce tu nombre para ver tu estado:")

    if st.button("Buscar"):
        if not nombre_usuario.strip():
            st.warning("Por favor, introduce un nombre válido.")
            return

        conn = get_connection()
        cursor = conn.cursor()
           # Buscar el ID del usuario por nombre
        cursor.execute("""
            SELECT ID_USUARIO
            FROM DATOS_USUARIO
            WHERE NOMBRE LIKE ?
        """, ('%' + nombre_usuario + '%',))
        resultado = cursor.fetchone()

        if not resultado:
            st.error("No se ha encontrado ningún usuario con ese nombre.")
            conn.close()
            return

        id_usuario = resultado[0]
        st.session_state.id_usuario = id_usuario  # Guardamos el ID para usarlo después

        # Ahora sí, buscar el estado de adopción
        cursor.execute("""
            SELECT G.NOMBRE, G.FOTO, A.ESTADO, A.RESPUESTA, A.FECHA_RESP
            FROM ADOP_GATOS A
            JOIN GATOS G ON A.ID_GATO = G.ID_GATO
            WHERE A.ID_USUARIO = ?
        """, (id_usuario,))
        adopciones = cursor.fetchall()
        conn.close()

     # Si aún no se ha pulsado Buscar → no mostrar nada
    if adopciones is None:
        return
    # Mostrar resultados
    st.subheader("Resultado de tu adopción:")

    if not adopciones:
        st.info("No tienes adopciones registradas.")
    else:
        for nombre, foto, estado, respuesta, fecha_resp in adopciones:
            st.image(foto, width=150)
            st.markdown(f"**Gato:** {nombre}")
            st.markdown(f"**Estado:** {estado}")
            if estado == "pendiente":
                st.markdown("**Respuesta:** En espera")
                st.markdown("**Fecha de respuesta:** —")
            else:
                st.markdown(f"**Respuesta:** {respuesta}")
                st.markdown(f"**Fecha de respuesta:** {fecha_resp}")
                
            st.markdown("---")
    
        
st.set_page_config(page_title="Usuari", page_icon="🐾")

if "pantalla" not in st.session_state:
    st.session_state.pantalla = "inicio"

st.markdown("# Tu futuro michi te está esperando")


from pie import mostrar_pie
mostrar_pie()

#MENU LATERAL PARTICULAR 
opciones_menu =  ["Datos usuario", "Quiero adoptar a", "Michitest", 'Estado de tu adopción']
st.sidebar.title("Menú")
opcion = st.sidebar.radio(
            "Ir a:",
            opciones_menu
        )   

if st.sidebar.button("Ir"):
    if opcion == "Inicio":
        st.session_state.pantalla= 'inicio'
    elif opcion == "Datos usuario":
        st.session_state.pantalla = "datos"
    elif opcion == "Quiero adoptar a":
        st.session_state.pantalla = "adoptar"
    elif opcion == "Michitest":
        st.session_state.pantalla = "michitest"
    elif opcion=="Estado de tu adopción":
        st.session_state.pantalla ="estado"

if "pantalla" in st.session_state:

    if st.session_state.pantalla == "inicio":
        pantalla_inicial()
    elif st.session_state.pantalla == "datos":
        pantalla_datos()
    elif st.session_state.pantalla == "adoptar":
        pantalla_adoptar()
    elif st.session_state.pantalla == "michitest":
        pantalla_michitest()
    elif st.session_state.pantalla == "estado":
        pantalla_estado()
