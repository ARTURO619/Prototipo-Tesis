# components/network_graph.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import networkx as_network_graph(rules_df):
    """Genera un gráfico de red de reglas de asociación."""

    # Sección de interpretación desplegable
    with st.expander("❓ Cómo interpretar este gráfico de red", expanded=False):
        st.markdown("""
        Este gráfico representa las reglas de asociación como una red de nodos y conexiones:

        - **Nodos (círculos)**: Representan los factores (F1, F2, ..., F27).
        - **Conexiones (líneas)**: Representan una regla `A → B`.
        - **Grosor de la línea**: Representa el valor de `Lift` (más grueso = mayor lift).
        - **Colores**: Los nodos pueden tener colores según su categoría (Servicio/Producto) si se implementa.
        """)

    st.subheader("Gráfico de red de reglas de asociación")

    if rules_df.empty:
        st.warning("⚠️ No se encontraron reglas de asociación significativas.")
        return

    # Filtrar reglas significativas (umbrales del análisis original)
    rules = rules_df[
        (rules_df['Soporte'] >= 0.25) &
        (rules_df['Confianza'] >= 0.65) &
        (rules_df['Lift'] > 1.0)
    ].copy()

    if rules.empty:
        st.info("No hay reglas que cumplan: soporte ≥ 0.25, confianza ≥ 0.65, lift > 1.0.")
        return

    # Crear el grafo dirigido
    G = nx.DiGraph()

    # Añadir nodos (factores)
    factores = [f'F{i}' for i in range(1, 28)]
    G.add_nodes_from(factores)

    # Añadir aristas con atributos
    for _, row in rules.iterrows():
        ant = row['Antecedente'].split(',')[0].strip()
        cons = row['Consecuente'].split(',')[0].strip()
        lift = row['Lift']
        if ant in factores and cons in factores:
            G.add_edge(ant, cons, weight=lift)

    if len(G.edges) == 0:
        st.warning("No se pudieron crear conexiones para el gráfico de red.")
        return

    # Calcular posiciones de los nodos
    pos = nx.spring_layout(G, k=1, iterations=50, seed=42)

    # Extraer coordenadas de nodos
    node_x = []
    node_y = []
    node_text = []
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)

    # Crear trazo de nodos
    node_trace = go.Scatter(x=node_x, y=node_y, mode='markers+text',
                           text=node_text, textposition="middle center",
                           hoverinfo='text',
                           marker=dict(size=10, color='lightblue', line=dict(width=2, color='black')))

    # Extraer coordenadas de aristas
    edge_x = []
    edge_y = []
    edge_text = []
    edge_width = []
    for edge in G.edges(data=True):
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_text.append(f"{edge[0]} → {edge[1]}<br>Lift: {edge[2]['weight']:.2f}")
        edge_width.append(edge[2]['weight'] * 3) # Ajustar el grosor según el lift

    # Crear trazo de aristas
    edge_trace = go.Scatter(x=edge_x, y=edge_y, line=dict(width=0.5, color='grey'),
                           hoverinfo='text', text=edge_text, mode='lines',
                           line_shape='linear')

    # Crear figura
    fig = go.Figure(data=[edge_trace, node_trace],
                   layout=go.Layout(
                        title='Red de reglas de asociación (Lift)',
                        titlefont_size=16,
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20,l=5,r=5,t=40),
                        annotations=[ dict(
                            text="Cada flecha representa una regla A → B.",
                            showarrow=False,
                            xref="paper", yref="paper",
                            x=0.005, y=-0.002 ) ],
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                    )

    st.plotly_chart(fig, width="stretch")

    # Tabla de reglas significativas (mismo código que en heatmap)
    st.subheader("📌 Reglas de asociación significativas")
    st.dataframe(
        rules.style.format({
            'Soporte': '{:.1%}',
            'Confianza': '{:.1%}',
            'Lift': '{:.2f}'
        }).background_gradient(subset=['Lift'], cmap='Blues', vmin=1.0, vmax=rules['Lift'].max()),
        use_container_width=True
    )