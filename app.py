# app.py
import streamlit as st
import pandas as pd
from utils.load_data import load_clustered_data, load_demographics, load_association_rules
from utils.filters import get_filter_widgets, apply_filters
from components.plot_factors import plot_top_factors
from components.association_heatmap import plot_association_heatmap_and_network
from components.plot_clusters import plot_cluster_analysis

st.set_page_config(
    page_title="Factores de Decisión de Compra en E-commerce: Gen Z",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Factores de Decisión de Compra en E-commerce: Gen Z")
st.caption("Descubre qué influye en las decisiones de compra online de la Generación Z mediante análisis de patrones demográficos.")

with st.expander("Referencia de factores (F1-F27)"):
    factores_dict = {
        "F1": ("Facilidad de uso de la plataforma", "Servicio"),
        "F2": ("Disponibilidad de métodos de pago", "Servicio"),
        "F3": ("Velocidad de entrega", "Servicio"),
        "F4": ("Costo de envío", "Servicio"),
        "F5": ("Política de devoluciones", "Servicio"),
        "F6": ("Transparencia de precios", "Servicio"),
        "F7": ("Experiencia de usuario (UX)", "Servicio"),
        "F8": ("Disponibilidad de reseñas y calificaciones", "Servicio"),
        "F9": ("Personalización de la experiencia", "Servicio"),
        "F10": ("Responsabilidad social corporativa", "Producto"),
        "F11": ("Disponibilidad de productos exclusivos", "Producto"),
        "F12": ("Interacción en redes sociales", "Servicio"),
        "F13": ("Tiempos de respuesta del servicio al cliente", "Servicio"),
        "F14": ("Calidad del producto o servicio", "Producto"),
        "F15": ("Disponibilidad de promociones y descuentos", "Servicio"),
        "F16": ("Autenticidad de la marca", "Servicio"),
        "F17": ("Compatibilidad con dispositivos móviles", "Servicio"),
        "F18": ("Facilidad de seguimiento de pedidos", "Servicio"),
        "F19": ("Experiencia omnicanal", "Servicio"),
        "F20": ("Interacción con influencers", "Servicio"),
        "F21": ("Disponibilidad de chat en vivo", "Servicio"),
        "F22": ("Seguridad de los datos personales", "Servicio"),
        "F23": ("Acceso a información detallada del producto", "Producto"),
        "F24": ("Experiencia de compra gamificada", "Producto"),
        "F25": ("Experiencia de compra en realidad aumentada (AR)", "Producto"),
        "F26": ("Facilidad de recomendaciones a amigos", "Servicio"),
        "F27": ("Coherencia entre marketing y producto real", "Producto")
    }

    df_ref = pd.DataFrame([
        {"Factor": f, "Descripción": desc, "Categoría": cat}
        for f, (desc, cat) in factores_dict.items()
    ])
    st.dataframe(df_ref, width="stretch", hide_index=True)

df = load_clustered_data()
demographics = load_demographics()
rules = load_association_rules()

edad_rango, sexo, pigmento = get_filter_widgets()
df_filtrado = apply_filters(df, edad_rango, sexo, pigmento)

st.metric("Registros seleccionados", f"{len(df_filtrado)} / {len(df)}")

factores = [f"F{i}" for i in range(1, 28)]
if len(df_filtrado) > 0:
    top_factors = df_filtrado[factores].mean().sort_values(ascending=False).head(10).index.tolist()
    categorias_top = [factores_dict[f][1] for f in top_factors]
    serv_count = categorias_top.count("Servicio")
    prod_count = categorias_top.count("Producto")
    st.caption(f"📌 Top 10 factores: **{serv_count} Servicio** | **{prod_count} Producto**")
else:
    st.warning("⚠️ Sin registros. Ajusta los filtros.")

tab1, tab2, tab3 = st.tabs([
    "Factores Influyentes",
    "Reglas de Asociación",
    "Segmentación de Clústeres"
])

with tab1:
    st.subheader("Top 10 factores por relevancia")
    plot_top_factors(df_filtrado)

with tab2:
    plot_association_heatmap_and_network(rules)

with tab3:
    st.subheader("Análisis comparativo de clústeres")
    plot_cluster_analysis(df_filtrado, factores_dict)