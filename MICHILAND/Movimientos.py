
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from utilidades_empleado import get_connection, registrar_modificacion

# ============================
# Tema visual horizontal y colorido
# ============================
st.markdown("""
    <style>
        /* Fondo general */
        div[data-testid="stAppViewContainer"] {
            background-color: #f5f5f5;
        }

        /* Títulos */
        h1, h2, h3 {
            color: #2c3e50 !important;
            font-family: 'Segoe
            UI', sans-serif !important;
            font-weight: 600 !important;
        }

        /* KPIs */
        div[data-testid="stMetric"] {
            background-color: #ffffff !important;
            padding: 20px !important;
            border-radius: 12px !important;
            border: 1px solid #e0e0e0 !important;
            box-shadow: 0px 2px 4px rgba(0,0,0,0.05) !important;
            margin: 5px !important;
        }

        div[data-testid="stMetricLabel"] {
            color: #7f8c8d !important;
            font-size: 14px !important;
        }

        div[data-testid="stMetricValue"] {
            color: #27ae60 !important;
            font-size: 28px !important;
            font-weight: 700 !important;
        }

        /* Sidebar oscuro */
        section[data-testid="stSidebar"] {
            background-color: #2b2b2b !important;
        }

        section[data-testid="stSidebar"] * {
            color: white !important;
            font-family: 'Segoe UI', sans-serif !important;
        }

        /* Tablas */
        .stDataFrame, .stTable {
            background-color: white !important;
            border-radius: 10px !important;
            padding: 10px !important;
        }

        /* Selectores */
        div[data-baseweb="select"] > div {
            background-color: white !important;
            color: #2c3e50 !important;
        }
    </style>
""", unsafe_allow_html=True)



def cargar_datos_sql():
    conn = get_connection()

    df_gatos = pd.read_sql_query("SELECT * FROM GATOS", conn)
    df_clientes = pd.read_sql_query("SELECT * FROM DATOS_USUARIO", conn)
    try:
        df_adopciones = pd.read_sql_query("SELECT * FROM ADOP_GATOS", conn)
    except:
        df_adopciones = pd.DataFrame()
    conn.close()
    return df_gatos, df_clientes, df_adopciones

def cargar_csv():
    try:
        df_donaciones = pd.read_csv("CSV/donaciones_2024_2025.csv",sep=";")
    except:
        df_donaciones=pd.DataFrame()
    try:
        df_gastos = pd.read_csv("CSV/gastos_refugio_gatos_2024_2025.csv",sep=";")
    except:
        df_gastos=pd.DataFrame()
    
    return df_donaciones, df_gastos

def pantalla_movimientos():
    st.header("Movimientos de la Protectora")
    
#SUBMENÚ
    subopcion = st.sidebar.radio(
        "Selecciona una opción:",
        ["Adopciones", "Donaciones","Economía del refugio"]
    )
#cargar datos:
    df_gatos, df_empleados, df_adopciones = cargar_datos_sql()
    df_donaciones, df_gastos= cargar_csv()
    
#-----------------------SUBPANTALLA ADOPCIONES--------------------------
    if subopcion == "Adopciones":

        st.subheader("ADOPCIONES")

        col1, col2, col3 = st.columns(3)
        col1.metric("Gatos en refugio", len(df_gatos))
        col2.metric("Adopciones", len(df_adopciones))
        col3.metric("Clientes", len(df_empleados))

        st.markdown("---")

        if not df_adopciones.empty:
            df_total = df_adopciones.merge(df_gatos, on="ID_GATO", how="left")
            st.subheader("📋 Adopciones registradas")
            st.dataframe(df_total)
        else:
            st.info("No hay adopciones registradas.")

        st.markdown("---")

#GRÁFICOS
        st.subheader ('Gráficos')
        # Gráfico pastel
        st.subheader("🎂 Proporción de gatos adoptados vs en refugio")
        total_adoptados = len(df_adopciones)
        total_refugio = len(df_gatos)

        df_pastel = pd.DataFrame({
            "Estado": ["Adoptados", "En refugio"],
            "Cantidad": [total_adoptados, total_refugio]
        })

        fig = px.pie(df_pastel, names="Estado", values="Cantidad", title="Distribución de gatos")
        st.plotly_chart(fig)

        st.markdown("---")

        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🐾 Distribución por sexo")
            st.bar_chart(df_gatos["SEXO"].value_counts())

        with col2:
            st.subheader("🐱 Gatos por raza")
            st.bar_chart(df_gatos["RAZA"].value_counts())


#---------------------------------SUBPANTALLA DONACIONES--------------------------
    

    elif subopcion == "Donaciones":
        st.header("DONACIONES")
        
        if df_donaciones.empty:
            st.info("No hay donaciones registradas.")
            return

        # Filtro año
        años = sorted(df_donaciones["año"].unique())
        año_sel = st.selectbox("Filtrar por año:", ["Todos"] + años)
        
        if año_sel == "Todos":
            df_filtrado = df_donaciones.copy()
        else:
            df_filtrado = df_donaciones[df_donaciones["año"] == año_sel]

        # Filtro mes
        meses = ["Todos"] + list(df_filtrado["mes"].unique())
        mes_sel = st.selectbox("Filtrar por mes:", meses)
        if mes_sel != "Todos":
            df_filtrado = df_filtrado[df_filtrado["mes"] == mes_sel]

#KPIs principales

        total_donaciones = df_filtrado["monto_donacion"].sum()
        donantes_unicos = df_filtrado["tipo_donante"].nunique()
        metodos_pago = df_filtrado["metodo_pago"].nunique()
        donacion_media = df_filtrado["monto_donacion"].mean()
        donacion_max = df_filtrado["monto_donacion"].max()
        donacion_min = df_filtrado["monto_donacion"].min()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total donado (€)", total_donaciones)
        col2.metric("Donantes únicos", donantes_unicos)
        col3.metric("Métodos de pago", metodos_pago)
        col4.metric("Donación media (€)", round(donacion_media, 2))

        col5, col6 = st.columns(2)
        col5.metric("Donación máxima (€)", donacion_max)
        col6.metric("Donación mínima (€)", donacion_min)

        st.markdown("---")

#Tabla de donaciones
        st.subheader("📋 Tabla de donaciones")
        st.dataframe(df_filtrado)
        st.markdown("---")

# Gráficos
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📈 Evolución mensual")
            df_mes = df_filtrado.groupby("mes")["monto_donacion"].sum()
            st.line_chart(df_mes)
        with col2:
            st.subheader("🧩 Donaciones por tipo de donante")
            df_tipo = df_filtrado.groupby("tipo_donante")["monto_donacion"].sum()
            st.bar_chart(df_tipo)

        col3, col4 = st.columns(2)
        with col3:
            st.subheader("💳 Donaciones por método de pago")
            df_pago = df_filtrado.groupby("metodo_pago")["monto_donacion"].sum()
            st.bar_chart(df_pago)

        with col4:
            st.subheader("🏆 Ranking por tipo de donante")
            st.dataframe(df_tipo.sort_values(ascending=False))
        st.markdown("---")

# Proyección anual
        st.subheader("🔮 Proyección anual de donaciones")
        if año_sel != "Todos":
            media_mensual = df_filtrado.groupby("mes")["monto_donacion"].sum().mean()
            proyeccion = round(media_mensual * 12, 2)
            st.metric("Proyección anual (€)", proyeccion)
        else:
            st.info("Selecciona un año para calcular la proyección anual.")
        st.markdown("---")

 # Insights automáticos

        st.subheader("🧠 Insights del periodo")
        texto_insights = ""

        # Insight 1: método de pago dominante
        metodo_top = df_pago.idxmax()
        texto_insights += f"- El método de pago más utilizado es **{metodo_top}**.\n"

        # Insight 2: tipo de donante dominante
        tipo_top = df_tipo.idxmax()
        texto_insights += f"- El tipo de donante que más aporta es **{tipo_top}**.\n"

        # Insight 3: mes más fuerte
        if not df_mes.empty:
            mes_top = df_mes.idxmax()
            texto_insights += f"- El mes con mayor recaudación es **{mes_top}**.\n"

        # Insight 4: donación media
        texto_insights += f"- La donación media es de **{round(donacion_media, 2)} €**, un indicador clave de calidad del donante.\n"

        st.markdown(texto_insights)

        st.markdown("---")
        
# ============================
#FORMULARIO PARA NUEVA DONACIÓN
# ============================

        st.subheader("➕ Registrar nueva donación")

        with st.form("form_donacion"):
            col1, col2 = st.columns(2)
            with col1:
                año_nuevo = st.number_input("Año", min_value=2020, max_value=2030, step=1)
                mes_nuevo = st.selectbox("Mes", [
                    "Enero","Febrero","Marzo","Abril","Mayo","Junio",
                    "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"
                ])
                monto = st.number_input("Monto (€)", min_value=1, step=1)

            with col2:
                tipo = st.selectbox("Tipo de donante", ["individual", "empresa", "evento", "online"])
                metodo = st.selectbox("Método de pago", ["tarjeta", "transferencia", "efectivo", "online"])
                campaña = st.text_input("Campaña")

            enviar = st.form_submit_button("Guardar donación")

            if enviar:
                nueva_fila = {
                    "año": año_nuevo,
                    "mes": mes_nuevo,
                    "monto_donacion": monto,
                    "tipo_donante": tipo,
                    "metodo_pago": metodo,
                    "campaña": campaña
                }

                df_donaciones = pd.concat([df_donaciones, pd.DataFrame([nueva_fila])], ignore_index=True)
                df_donaciones.to_csv("CSV/donaciones_2024_2025.csv", index=False, sep=";")

                st.success("Donación registrada correctamente.")
                st.experimental_rerun()

        st.markdown("---")
#-------------SUBPANTALLA MÓDULO ECONÓMICO DEL REFUGIO-------------------------

    elif subopcion == "Economía del refugio":
        st.header("📊 ECONOMÍA DEL REFUGIO")

# Cargar datos
        df_donaciones, df_gastos = cargar_csv()
        if df_donaciones.empty or df_gastos.empty:
            st.warning("Faltan datos de donaciones o gastos para generar el modelo económico.")
            return

# Panel lateral de filtros
        st.sidebar.markdown("### 🎛️ Filtros económicos")
        año_sel = st.sidebar.selectbox("Año:", sorted(df_donaciones["año"].unique()))
        filtro_tipo = st.sidebar.multiselect(
            "Tipo de donante:",
            options=df_donaciones["tipo_donante"].unique(),
            default=list(df_donaciones["tipo_donante"].unique())
        )

        filtro_metodo = st.sidebar.multiselect(
            "Método de pago:",
            options=df_donaciones["metodo_pago"].unique(),
            default=list(df_donaciones["metodo_pago"].unique())
        )

# Aplicar filtros
        df_don_filtrado = df_donaciones[
            (df_donaciones["año"] == año_sel) &
            (df_donaciones["tipo_donante"].isin(filtro_tipo)) &
            (df_donaciones["metodo_pago"].isin(filtro_metodo))
        ]

# Calcular totales anuales
        columnas_gasto = [
            "comida_chuches",
            "juguetes",
            "veterinario_medicinas_operaciones",
            "areneros",
            "varios",
            "alquiler",
            "gastos_luz_agua"
        ]

        df_gastos["total_mes"] = df_gastos[columnas_gasto].sum(axis=1)

        total_donaciones_anual = df_donaciones.groupby("año")["monto_donacion"].sum()
        total_gastos_anual = df_gastos.groupby("año")["total_mes"].sum()

        ingresos = total_donaciones_anual[año_sel]
        gastos = total_gastos_anual[año_sel]
        balance = ingresos - gastos

# BALANCE DONACIONES - GASTOS   
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("⚖️ Balance económico")
            total_donaciones = df_don_filtrado["monto_donacion"].sum()
            st.metric("Total donaciones (€)", total_donaciones)
        with col2:
            st.subheader("🏛 Simulador de subvenciones")
            subvencion = st.slider(
                "Selecciona una subvención hipotética (€):",
                min_value=0,
                max_value=20000,
                step=500,
                value=5000
            )
            nuevo_balance = balance + subvencion
            st.metric("Balance con subvención (€)", nuevo_balance)
        st.markdown("---")
# KPIs 

        st.subheader("📌 Indicadores clave")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Ingresos (€)", ingresos)
        col2.metric("Gastos (€)", gastos)
        col3.metric("Balance (€)", balance)
        st.markdown("---")

# TABLA Donaciones vs Gastos por mes y año

        st.header("📊 Tabla Donaciones vs Gastos por mes y año")
        # Agrupar donaciones por año y mes
        df_don_mes = (
            df_don_filtrado
            .groupby(["año", "mes"])["monto_donacion"]
            .sum()
            .reset_index()
        )
        # Agrupar gastos por año y mes
        df_gas_mes = (
            df_gastos[df_gastos['año']==año_sel]
            .groupby(["año", "mes"])["total_mes"]
            .sum()
            .reset_index()
        )

        # Unir ambas tablas
        df_comb = df_don_mes.merge(df_gas_mes, on=["año", "mes"], how="outer").fillna(0)
        # Ordenar por año y mes (muy importante)
        orden_meses = [
            "Enero","Febrero","Marzo","Abril","Mayo","Junio",
            "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"
        ]
        df_comb["mes"] = pd.Categorical(df_comb["mes"], categories=orden_meses, ordered=True)
        df_comb = df_comb.sort_values(["año", "mes"])
        st.dataframe(df_comb)

# GRÁFICOS
        st.header('📉 Gráficos')
        df_plot = df_comb.rename(columns={
            "mes": "Mes",
            "monto_donacion": "Donaciones (€)",
            "total_mes": "Gastos (€)"
        })

        fig = px.line(
            df_plot,
            x="Mes",
            y=["Donaciones (€)", "Gastos (€)"],
            title="Evolución de Donaciones y Gastos",
            markers=True
        )


# Personalización estética
        fig.update_layout(
            xaxis_title="Mes del año",
            yaxis_title="Cantidad (€)",
            legend_title="Categoría",
            template="plotly_white",
            hovermode="x unified"
        )

        st.plotly_chart(fig, use_container_width=True)
            

# GASTOS POR CATEGORÍAS + evolucion mensual 
        st.subheader('Gastos')
        col1, col2 = st.columns(2)
        with col1:      
            df_categorias = df_gastos[columnas_gasto].sum().reset_index()
            df_categorias.columns = ["Categoría", "Total (€)"]

            fig_cat = px.bar(
                df_categorias,
                x="Categoría",
                y="Total (€)",
                title="Gastos por categoría",
                color_discrete_sequence=["#98FFCC"]  # Verde menta
            )

            fig_cat.update_layout(
                template="plotly_white",
                xaxis_title="Categoría",
                yaxis_title="Total (€)"
            )

            st.plotly_chart(fig_cat, use_container_width=True)
        with col2:            
            fig = px.line(
                df_plot,
                x="Mes",
                y=["Gastos (€)"],
                title="Gastos por categoría meses",
                markers=True
            )
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("---")


#Tablas de detalle gastos 
        st.subheader("📄 Gastos detallados del año seleccionado")

        # Filtrar solo los gastos del año elegido
        df_gastos_filtrado = df_gastos[df_gastos["año"] == año_sel].copy()

        # Ordenar meses correctamente
        orden_meses = [
            "Enero","Febrero","Marzo","Abril","Mayo","Junio",
            "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"
        ]
        df_gastos_filtrado["mes"] = pd.Categorical(df_gastos_filtrado["mes"], categories=orden_meses, ordered=True)
        df_gastos_filtrado = df_gastos_filtrado.sort_values("mes")

        # Mostrar tabla grande
        st.dataframe(df_gastos_filtrado, use_container_width=True, height=500)
