# components/plot_factors.py
import streamlit as st
import pandas as pd
import plotly.express as px

FACTORES = [f"F{i}" for i in range(1, 28)]

def plot_top_factors(df):
    """Genera gráfico de barras horizontales con los 10 factores de mayor incidencia."""
    if df.empty:
        st.warning("⚠️ Sin datos con estos filtros.")
        return

    avg_factors = df[FACTORES].mean() * 100
    avg_factors = avg_factors.sort_values(ascending=False).head(10)

    plot_df = avg_factors.reset_index()
    plot_df.columns = ['Factor', 'Incidencia (%)']
    plot_df['Incidencia (%)'] = plot_df['Incidencia (%)'].round(1)

    factores_dict = {
        "F1": "Facilidad de uso de la plataforma",
        "F2": "Disponibilidad de métodos de pago",
        "F3": "Velocidad de entrega",
        "F4": "Costo de envío",
        "F5": "Política de devoluciones",
        "F6": "Transparencia de precios",
        "F7": "Experiencia de usuario (UX)",
        "F8": "Disponibilidad de reseñas y calificaciones",
        "F9": "Personalización de la experiencia",
        "F10": "Responsabilidad social corporativa",
        "F11": "Disponibilidad de productos exclusivos",
        "F12": "Interacción en redes sociales",
        "F13": "Tiempos de respuesta del servicio al cliente",
        "F14": "Calidad del producto o servicio",
        "F15": "Disponibilidad de promociones y descuentos",
        "F16": "Autenticidad de la marca",
        "F17": "Compatibilidad con dispositivos móviles",
        "F18": "Facilidad de seguimiento de pedidos",
        "F19": "Experiencia omnicanal",
        "F20": "Interacción con influencers",
        "F21": "Disponibilidad de chat en vivo",
        "F22": "Seguridad de los datos personales",
        "F23": "Acceso a información detallada del producto",
        "F24": "Experiencia de compra gamificada",
        "F25": "Experiencia de compra en realidad aumentada (AR)",
        "F26": "Facilidad de recomendaciones a amigos",
        "F27": "Coherencia entre marketing y producto real"
    }
    
    plot_df['Factor'] = plot_df['Factor'].map(factores_dict)
    
    fig = px.bar(
        plot_df,
        y='Factor',
        x='Incidencia (%)',
        orientation='h',
        text='Incidencia (%)',
        color='Incidencia (%)',
        color_continuous_scale='Blues',
        height=500
    )
    fig.update_layout(
        xaxis=dict(range=[0, 100], title="Porcentaje de relevancia (%)"),
        yaxis=dict(autorange="reversed", title=""),
        showlegend=False,
        hovermode='y'
    )
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')

    st.plotly_chart(fig, width="stretch")
    
    with st.expander("Ver tabla detallada"):
        st.dataframe(plot_df, width="stretch", hide_index=True)