# utils/filters.py
import streamlit as st
import pandas as pd

def get_filter_widgets():
    """Genera los widgets de filtro demográfico en la barra lateral."""
    with st.sidebar:
        st.header("Filtros demográficos")
        
        st.markdown("---")
        
        st.subheader("Edad")
        edad_rango = st.slider(
            "Rango de edad",
            min_value=18,
            max_value=26,  
            value=(18, 26), 
            step=1,
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        st.subheader("Género")
        sexo = st.multiselect(
            "Selecciona",
            options=["Masculino", "Femenino"],
            default=["Masculino", "Femenino"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        st.subheader("Pigmentación")
        pigmento = st.slider(
            "Nivel (1=claro, 6=oscuro)",
            min_value=1,
            max_value=6,
            value=(1, 6),
            step=1,
            label_visibility="collapsed"
        )
        
        st.markdown(
            """
            <div style="display: flex; justify-content: space-between; margin: 10px 0;">
                <span style="background-color:#F5E6D3; width:28px; height:28px; border-radius:3px; border:1px solid #e0d0c0;"></span>
                <span style="background-color:#E8D4C0; width:28px; height:28px; border-radius:3px; border:1px solid #dcc4b4;"></span>
                <span style="background-color:#D4A574; width:28px; height:28px; border-radius:3px; border:1px solid #c89568;"></span>
                <span style="background-color:#B8885C; width:28px; height:28px; border-radius:3px; border:1px solid #a87850;"></span>
                <span style="background-color:#8B6F47; width:28px; height:28px; border-radius:3px; border:1px solid #7b5f37;"></span>
                <span style="background-color:#654321; width:28px; height:28px; border-radius:3px; border:1px solid #553311;"></span>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    return edad_rango, sexo, pigmento

def apply_filters(df, edad_rango, sexo, pigmento):
    """Aplica los filtros demográficos al DataFrame."""
    mask = pd.Series([True] * len(df))
    
    edad_mask = df['Edad'].between(edad_rango[0], edad_rango[1])
    mask &= edad_mask
    
    if sexo:
        sexo_map = {"Masculino": 1, "Femenino": 0}
        sexos_num = [sexo_map[s] for s in sexo]
        sexo_mask = df['Sexo'].isin(sexos_num)
        mask &= sexo_mask
    
    pigm_mask = df['Pigmentocracia'].between(pigmento[0], pigmento[1])
    mask &= pigm_mask
    
    return df[mask].copy()