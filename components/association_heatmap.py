# components/association_heatmap.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import networkx as nx

def plot_association_heatmap_and_network(rules_df):
    """Genera visualizaciones de reglas de asociación: tabla, interpretación, heatmap y red."""

    if rules_df.empty:
        st.warning("No se encontraron reglas de asociación significativas.")
        return

    rules = rules_df[
        (rules_df['Soporte'] >= 0.25) &
        (rules_df['Confianza'] >= 0.65) &
        (rules_df['Lift'] > 1.0)
    ].copy()

    if rules.empty:
        st.info("No hay reglas que cumplan: soporte ≥ 0.25, confianza ≥ 0.65, lift > 1.0.")
        return

    st.markdown("### Tabla de Reglas Significativas")
    
    with st.expander("❓ Cómo interpretar la tabla de reglas", expanded=False):
        st.markdown("""
        **Componentes de una regla de asociación:**
        
        - **Antecedente (A) → Consecuente (B)**: Relación causal.
        - **Soporte**: Proporción de personas que valoran TANTO A como B.
        - **Confianza**: De quienes valoran A, qué porcentaje también valora B.
        - **Lift**: Fuerza de la asociación. Lift > 1.0 indica asociación no aleatoria.
        
        **Filtros aplicados:** Soporte ≥ 25% | Confianza ≥ 65% | Lift > 1.0
        """)
    
    st.dataframe(
        rules.style.format({
            'Soporte': '{:.1%}',
            'Confianza': '{:.1%}',
            'Lift': '{:.2f}'
        }).background_gradient(subset=['Lift'], cmap='Blues', vmin=1.0, vmax=rules['Lift'].max()),
        width="stretch",
        height=400
    )

    st.markdown("### Interpretación de Reglas Más Fuertes")
    
    top_5_rules = rules.nlargest(5, 'Lift')
    for idx, (_, row) in enumerate(top_5_rules.iterrows(), 1):
        ant = row['Antecedente']
        cons = row['Consecuente']
        lift = row['Lift']
        conf = row['Confianza']
        supp = row['Soporte']
        frase = generar_frase_interpretativa(ant, cons)
        
        col1, col2 = st.columns([1, 4])
        with col1:
            st.metric("Lift", f"{lift:.2f}")
        with col2:
            st.markdown(f"**Regla {idx}: {ant} → {cons}**")
            st.markdown(f"  - *{frase}*")
            st.caption(f"Confianza: {conf:.1%} | Soporte: {supp:.1%}")

    st.divider()

    st.markdown("### Visualizaciones de Asociaciones")
    
    tab1, tab2 = st.tabs(["Matriz de Heatmap", "Gráfico de Red"])

    with tab1:
        _plot_heatmap(rules)

    with tab2:
        _plot_network(rules)

def _plot_heatmap(rules):
    """Genera mapa de calor de reglas de asociación basado en Lift."""
    
    with st.expander("❓ Cómo interpretar la matriz de Heatmap", expanded=False):
        st.markdown("""
        - **Matriz**: Visualiza todas las reglas de asociación entre 27 factores.
        - **Color**: Representa la fuerza de la asociación (Lift).
        - **Celda oscura**: Relación fuerte | **Celda clara**: Relación débil.
        """)
    
    factores = [f'F{i}' for i in range(1, 28)]
    matrix = pd.DataFrame(0.0, index=factores, columns=factores)
    customdata_matrix = np.full((len(matrix.index), len(matrix.columns), 2), np.nan)

    for _, row in rules.iterrows():
        antecedente = row['Antecedente'].split(',')[0].strip()
        consecuente = row['Consecuente'].split(',')[0].strip()
        lift_val = row['Lift']
        supp_val = row['Soporte']
        conf_val = row['Confianza']

        if antecedente in factores and consecuente in factores:
            i = matrix.index.get_loc(antecedente)
            j = matrix.columns.get_loc(consecuente)
            matrix.iloc[i, j] = max(matrix.iloc[i, j], lift_val)
            customdata_matrix[i, j, 0] = supp_val
            customdata_matrix[i, j, 1] = conf_val

    z = matrix.values
    x = matrix.columns.tolist()
    y = matrix.index.tolist()
    custom_data = customdata_matrix

    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=x,
        y=y,
        colorscale='Blues',
        zmin=1.0,
        zmax=max(1.2, rules['Lift'].max()),
        colorbar=dict(title="Lift", thickness=15, len=0.7),
        hovertemplate="<b>%{y} → %{x}</b><br>Lift: %{z:.2f}<br>Soporte: %{customdata[0]:.1%}<br>Confianza: %{customdata[1]:.1%}<extra></extra>",
        customdata=custom_data,
        text=z,
        texttemplate="%{text:.2f}",
        textfont=dict(size=9, color="#000000")
    ))

    # CORRECCIÓN AQUÍ: titlefont va DENTRO de title, no como propiedad separada
    fig.update_layout(
        title={
            'text': "<b>Matriz de Reglas de Asociación</b><br><sub>Valores de Lift entre factores de decisión</sub>",
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': '#000000', 'family': 'Arial'}
        },
        xaxis=dict(
            title=dict(
                text="<b>Consecuente (Factor Resultante)</b>",
                font=dict(color='#000000', size=12, family='Arial')
            ),
            tickangle=-45,
            side='bottom',
            tickfont=dict(color='#000000', size=10, family='Arial')
        ),
        yaxis=dict(
            title=dict(
                text="<b>Antecedente (Factor Base)</b>",
                font=dict(color='#000000', size=12, family='Arial')
            ),
            autorange="reversed",
            tickfont=dict(color='#000000', size=10, family='Arial')
        ),
        height=750,
        margin=dict(t=80, b=80, l=80, r=100),
        paper_bgcolor='rgba(255, 255, 255, 1)',
        plot_bgcolor='rgba(255, 255, 255, 1)',
        font=dict(family='Arial', size=11, color='#000000')
    )

    st.plotly_chart(fig, use_container_width=True, height=750)

def _plot_network(rules):
    """Genera gráfico de red de reglas de asociación."""
    with st.expander("❓ Cómo interpretar el gráfico de red", expanded=False):
        st.markdown("""
        - **Nodos**: Representan los 27 factores de decisión.
        - **Flechas**: Conexiones entre factores (regla A → B).
        - **Grosor**: Mayor Lift = conexión más fuerte.
        """)

    G = nx.DiGraph()
    factores = [f'F{i}' for i in range(1, 28)]
    G.add_nodes_from(factores)

    for _, row in rules.iterrows():
        ant = row['Antecedente'].split(',')[0].strip()
        cons = row['Consecuente'].split(',')[0].strip()
        lift = row['Lift']
        if ant in factores and cons in factores:
            G.add_edge(ant, cons, weight=lift)

    if len(G.edges) == 0:
        st.warning("No se pudieron crear conexiones para el gráfico de red.")
        return

    pos = nx.spring_layout(G, k=2.5, iterations=100, seed=42, scale=2)

    degrees = dict(G.degree())
    max_degree = max(degrees.values()) if degrees else 1
    
    node_x, node_y, node_text, node_sizes, node_colors = [], [], [], [], []
    node_info = []
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        
        degree = degrees[node]
        size = 35 + degree * 4
        node_sizes.append(size)
        
        normalized_degree = degree / max_degree if max_degree > 0 else 0
        if normalized_degree > 0.66:
            color = 'rgba(220, 20, 60, 0.85)'
        elif normalized_degree > 0.33:
            color = 'rgba(255, 140, 0, 0.85)'
        else:
            color = 'rgba(30, 144, 255, 0.85)'
        
        node_colors.append(color)
        node_info.append(f"Factor {node}<br>Conexiones: {degree}")

    node_trace = go.Scatter(
        x=node_x, y=node_y, mode='markers+text',
        text=node_text, textposition="middle center",
        textfont=dict(size=13, color='white', family='Arial', weight='bold'),
        hoverinfo='text',
        hovertext=node_info,
        marker=dict(size=node_sizes, color=node_colors, line=dict(width=2, color='white'), opacity=1),
        name='Factores'
    )

    edge_traces = []
    
    for edge in G.edges(data=True):
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        lift = edge[2]['weight']
        
        width = 1.5 + (lift - 1.0) * 1.5
        width = min(5, max(1.5, width))
        
        if lift > 2.0:
            edge_color = 'rgba(220, 20, 60, 0.6)'
        elif lift > 1.5:
            edge_color = 'rgba(255, 140, 0, 0.5)'
        else:
            edge_color = 'rgba(100, 149, 237, 0.4)'
        
        edge_trace = go.Scatter(
            x=[x0, x1, None], y=[y0, y1, None],
            mode='lines', name='',
            line=dict(width=width, color=edge_color),
            hoverinfo='text',
            text=[f"<b>{edge[0]} → {edge[1]}</b><br>Lift: {lift:.2f}"],
            opacity=0.7
        )
        edge_traces.append(edge_trace)

    fig = go.Figure(data=edge_traces + [node_trace])

    fig.update_layout(
        title={
            'text': '<b>Red de Reglas de Asociación</b><br><sub>Factores interconectados por fuerza de relación (Lift)</sub>',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': '#000000', 'family': 'Arial'}
        },
        showlegend=False,
        hovermode='closest',
        margin=dict(b=30, l=20, r=20, t=60),
        paper_bgcolor='rgba(255, 255, 255, 1)',
        plot_bgcolor='rgba(255, 255, 255, 1)',
        height=800,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        font=dict(family='Arial', size=11, color='#000000')
    )

    st.plotly_chart(fig, use_container_width=True, height=800)

def generar_frase_interpretativa(antecedente, consecuente):
    """Genera frase interpretativa en lenguaje natural para una regla de asociación."""
    descripcion = {
        "F1": "facilidad de uso", "F2": "métodos de pago", "F3": "velocidad de entrega",
        "F4": "costo de envío", "F5": "política de devoluciones", "F6": "transparencia de precios",
        "F7": "experiencia de usuario", "F8": "reseñas y calificaciones", "F9": "personalización",
        "F10": "responsabilidad social", "F11": "productos exclusivos", "F12": "interacción en redes",
        "F13": "tiempos de respuesta", "F14": "calidad del producto", "F15": "promociones y descuentos",
        "F16": "autenticidad de la marca", "F17": "compatibilidad móvil", "F18": "seguimiento de pedidos",
        "F19": "experiencia omnicanal", "F20": "interacción con influencers", "F21": "chat en vivo",
        "F22": "seguridad de datos", "F23": "información detallada", "F24": "experiencia gamificada",
        "F25": "realidad aumentada", "F26": "recomendaciones a amigos", "F27": "coherencia marca-producto"
    }

    desc_ant = descripcion.get(antecedente, antecedente)
    desc_cons = descripcion.get(consecuente, consecuente)

    frases = [
        f"Quienes valoran {desc_ant} también tienden a valorar {desc_cons}.",
        f"La percepción de {desc_ant} se asocia con una mayor valoración de {desc_cons}.",
        f"Los usuarios que priorizan {desc_ant} también buscan {desc_cons}."
    ]

    import random
    return random.choice(frases)