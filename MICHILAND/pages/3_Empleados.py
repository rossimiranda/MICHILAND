import streamlit as st
import sqlite3
import random
from datetime import datetime
from Movimientos import pantalla_movimientos

#conexión a la base datos

def get_connection():
    return sqlite3.connect("./ADOPCIONES_MICHILAND.db")

#OPCIONES MENU 
                
if "empleado" in st.session_state:
    st.sidebar.title("Menú")
    opcion = st.sidebar.radio("Ir a:", ["Gestión gatos", "Solicitudes", "Movimientos de la protectora"])

    if st.sidebar.button("Ir"):
        if opcion == "Gestión gatos":
            st.session_state.pantalla = "gestion"
        elif opcion == "Solicitudes":
            st.session_state.pantalla = "solicitudes"
        elif opcion == "Movimientos de la protectora":
           st.session_state.pantalla = "movimientos"

#pantalla inicial 
def pantalla_inicial():
    
    #espacio para baja los botones
    st.markdown("<br><br>", unsafe_allow_html=True) # <br> paraq ue los botones noq ueden pegados a la imagen
    
    col1, col2, col3= st.columns([1,2,1])
    with col2:
        st.image("IMG/empleado.png", width=600)
        st.markdown("<div style='text-align:center;'>", unsafe_allow_html=True)
        if st.button("Soy empleado", use_container_width=True):
            st.session_state.perfil = "empleado"
            st.session_state.pantalla = "datos"
        st.markdown("</div>", unsafe_allow_html=True)

#ACCESO EMPLEADOS
def pantalla_datos():
    opciones_menu = []
    
    st.header("Acceso")
    
    if "perfil" not in st.session_state:
        st.session_state.perfil = "empleado"
        
    if st.session_state.perfil == "empleado":
        email = st.text_input("Email")
        contraseña = st.text_input("Contraseña", type="password")
        
        fecha_actual = datetime.now().date()
        
        
        if st.button("Entrar"):
            try:
                conn = get_connection()
                cursor = conn.cursor()

                # Verificar si existe el empleado con esa contraseña
                cursor.execute("""
                    SELECT ID_EMPLEADO FROM EMPLEADOS
                    WHERE EMAIL = ? AND CONTRASEÑA = ?
                """, (email, contraseña))

                resultado = cursor.fetchone() 

                if resultado:
                    st.session_state.empleado = email
                    registrar_modificacion(email, "Accedió al sistema")
                    st.success("Acceso correcto")
                    st.session_state.pantalla = "gestion"
                else:
                    st.error("Email o contraseña incorrectos.")

            except Exception as e:
                st.error(f"Error al verificar: {e}")
            finally:
                conn.close()

#registrar modficacion 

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


def pantalla_gestion():
    opciones_menu = []
    st.header("Gestión de gatos")
    st.subheader("Lista")
    
    conn = get_connection()
    cursor = conn.cursor()

    # 🔹 Mostrar listado de gatos
    cursor.execute("SELECT ID_GATO, NOMBRE, EDAD, SEXO, ESTERILIZADO, RAZA, FOTO FROM GATOS")
    gatos = cursor.fetchall()

    if not gatos:
        st.info("No hay gatos registrados.")
    else:
        for gato in gatos:
            id_gato, nombre, edad, sexo, esterilizado, raza, foto = gato

            with st.expander(f"{nombre} ({raza})"):
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.image(foto, width=100)
                with col2:
                    st.write(f"**Edad:** {edad} años")
                    st.write(f"**Sexo:** {sexo}")
                    st.write(f"**Esterilizado:** {esterilizado}")
                    st.write(f"**Raza:** {raza}")

                col_mod, col_del = st.columns([1, 1])
                with col_mod:
                    if st.button(f"Modificar {id_gato}"):
                        st.session_state.gato_modificar = id_gato
                        st.session_state.pantalla = "modificar_gato"
                with col_del:
                    if st.button(f"Eliminar {id_gato}"):
                        try:
                            cursor.execute("DELETE FROM GATOS WHERE ID_GATO = ?", (id_gato,))
                            conn.commit()
                            registrar_modificacion(st.session_state.empleado, f"Eliminó el gato {nombre}")
                            st.success(f"Gato {nombre} eliminado correctamente.")
                            st.experimental_rerun()
                        except Exception as e:
                            st.error(f"Error al eliminar: {e}")

    st.markdown("---")
    

    # 🔹 Añadir nuevo gato
    st.subheader("Añadir nuevo gato")
    with st.form("form_nuevo_gato"):
        nombre_nuevo = st.text_input("Nombre")
        edad_nueva = st.number_input("Edad", min_value=0, max_value=30, step=1)
        sexo_nuevo = st.selectbox("Sexo", ["hembra", "macho"])
        esterilizado_nuevo = st.selectbox("¿Esterilizado?", ["si", "no"])
        raza_nueva = st.text_input("Raza")
        foto_nueva = st.text_input("Ruta de la foto (ej: IMG/luna.jpg)")

        submitted = st.form_submit_button("Guardar gato")

        if submitted:
            if not nombre_nuevo or not raza_nueva or not foto_nueva:
                st.warning("Rellena todos los campos obligatorios.")
            else:
                try:
                    cursor.execute("""
                        INSERT INTO GATOS (NOMBRE, EDAD, SEXO, ESTERILIZADO, RAZA, FOTO)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        nombre_nuevo, edad_nueva, sexo_nuevo,
                        esterilizado_nuevo, raza_nueva, foto_nueva
                    ))
                    conn.commit()
                    registrar_modificacion(st.session_state.empleado, f"Añadió el gato {nombre_nuevo}")
                    st.success(f"Gato {nombre_nuevo} añadido correctamente.")
                    st.experimental_rerun()
                except Exception as e:
                    st.error(f"Error al guardar: {e}")

    conn.close()
    
def pantalla_modificar_gato():
    st.header("Modificar datos del gato")

    if "gato_modificar" not in st.session_state:
        st.error("No se ha seleccionado ningún gato.")
        return

    id_gato = st.session_state.gato_modificar

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT NOMBRE, EDAD, SEXO, ESTERILIZADO, RAZA, FOTO
        FROM GATOS
        WHERE ID_GATO = ?
    """, (id_gato,))
    gato = cursor.fetchone()

    if not gato:
        st.error("No se encontró el gato.")
        conn.close()
        return

    nombre, edad, sexo, esterilizado, raza, foto = gato

    with st.form("form_modificar_gato"):
        nuevo_nombre = st.text_input("Nombre", nombre)
        nueva_edad = st.number_input("Edad", min_value=0, max_value=30, step=1, value=edad)
        nuevo_sexo = st.selectbox("Sexo", ["hembra", "macho"], index=["hembra", "macho"].index(sexo))
        nuevo_esterilizado = st.selectbox("¿Esterilizado?", ["si", "no"], index=["si", "no"].index(esterilizado))
        nueva_raza = st.text_input("Raza", raza)
        nueva_foto = st.text_input("Ruta de la foto", foto)

        guardar = st.form_submit_button("Guardar cambios")

        if guardar:
            cursor.execute("""
                UPDATE GATOS
                SET NOMBRE = ?, EDAD = ?, SEXO = ?, ESTERILIZADO = ?, RAZA = ?, FOTO = ?
                WHERE ID_GATO = ?
            """, (
                nuevo_nombre, nueva_edad, nuevo_sexo,
                nuevo_esterilizado, nueva_raza, nueva_foto, id_gato
            ))

            conn.commit()
            conn.close()

            registrar_modificacion(st.session_state.empleado, f"Modificó el gato {nuevo_nombre}")

            st.success("Gato modificado correctamente.")
            st.session_state.pantalla = "gestion"
            st.switch_page("pages/3_Empleados.py")
        else:
            conn.close()

def pantalla_solicitudes():
    opciones_menu = []
    st.write("Aquí irán las solicitudes…")
    
    
    


st.set_page_config(page_title="Empleados", page_icon="🐾")

if "pantalla" not in st.session_state:
    st.session_state.pantalla = "inicio"


from pie import mostrar_pie
mostrar_pie()

if st.session_state.pantalla == "inicio":
    pantalla_inicial()
elif st.session_state.pantalla == "datos":
    pantalla_datos()
elif st.session_state.pantalla == "gestion":
    pantalla_gestion()
elif st.session_state.pantalla == "modificar_gato":
    pantalla_modificar_gato()
elif st.session_state.pantalla == "solicitudes":
    pantalla_solicitudes()
elif st.session_state.pantalla == "movimientos":
    pantalla_movimientos() 
