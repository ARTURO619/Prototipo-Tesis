# components/plot_clusters.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def plot_cluster_analysis(df_filtrado, factores_dict):
    """Genera análisis comparativo entre los clústeres identificados."""
    if df_filtrado.empty:
        st.warning(" Sin datos con estos filtros.")
        return
    
    unique_clusters = df_filtrado['cluster'].unique()
    if len(unique_clusters) < 2:
        st.warning(" Solo se encontró un clúster con estos filtros.")
        return
    
    st.markdown("### Distribución de los grupos")
    
    cluster_counts = df_filtrado['cluster'].value_counts().sort_index()
    total = len(df_filtrado)
    porcentaje_0 = cluster_counts.get(0, 0) / total * 100
    porcentaje_1 = cluster_counts.get(1, 0) / total * 100
    
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col1:
        st.metric("Cluster 0", f"{cluster_counts.get(0, 0)}")
        st.metric("Cluster 1", f"{cluster_counts.get(1, 0)}")
    
    with col2:
        fig = go.Figure(data=[go.Pie(
            labels=[f'Cluster 0 ({porcentaje_0:.1f}%)', f'Cluster 1 ({porcentaje_1:.1f}%)'],
            values=[cluster_counts.get(0, 0), cluster_counts.get(1, 0)],
            hole=0.4,
            marker_colors=['#1E90FF', '#FF6347'],
            textinfo='none'
        )])
        fig.update_layout(showlegend=True, margin=dict(t=0, b=0, l=0, r=0), height=200)
        st.plotly_chart(fig, width="stretch")
    
    with col3:
        st.metric("Total", f"{total}")
        st.metric("Proporción", f"{porcentaje_0:.1f}% / {porcentaje_1:.1f}%")
    
    st.divider()
    
    st.markdown("### Perfil demográfico comparativo")
    
    demog_data = []
    for cluster in [0, 1]:
        cluster_data = df_filtrado[df_filtrado['cluster'] == cluster]
        if len(cluster_data) > 0:
            demog_data.append({
                'Cluster': f'Cluster {cluster}',
                'Edad promedio': cluster_data['Edad'].mean(),
                'Hombres (%)': cluster_data['Sexo'].mean() * 100,
                'Mujeres (%)': (1 - cluster_data['Sexo'].mean()) * 100,
                'Grupo 18-21 (%)': (cluster_data['Grupo_Edad'] == 1).mean() * 100,
                'Grupo 22-25 (%)': (cluster_data['Grupo_Edad'] == 2).mean() * 100,
                'Pigmentocracia prom.': cluster_data['Pigmentocracia'].mean()
            })
    
    if demog_data:
        demog_df = pd.DataFrame(demog_data)
        
        st.dataframe(
            demog_df.set_index('Cluster').style.format({
                'Edad promedio': '{:.1f}',
                'Hombres (%)': '{:.1f}%',
                'Mujeres (%)': '{:.1f}%',
                'Grupo 18-21 (%)': '{:.1f}%',
                'Grupo 22-25 (%)': '{:.1f}%',
                'Pigmentocracia prom.': '{:.2f}'
            }),
            width="stretch"
        )
        
        fig = make_subplots(rows=2, cols=3, 
                           subplot_titles=('Edad promedio', 'Hombres (%)', 'Mujeres (%)',
                                          'Grupo 18-21 (%)', 'Grupo 22-25 (%)', 'Pigmentocracia prom.'),
                           specs=[[{}, {}, {}], [{}, {}, {}]])
        
        traces = [
            ('Edad promedio', 1, 1),
            ('Hombres (%)', 1, 2),
            ('Mujeres (%)', 1, 3),
            ('Grupo 18-21 (%)', 2, 1),
            ('Grupo 22-25 (%)', 2, 2),
            ('Pigmentocracia prom.', 2, 3)
        ]
        
        for col_name, row, col in traces:
            fig.add_trace(
                go.Bar(x=demog_df['Cluster'], y=demog_df[col_name], marker_color=['#1E90FF', '#FF6347']),
                row=row, col=col
            )
        
        fig.update_layout(height=600, showlegend=False, margin=dict(t=50))
        st.plotly_chart(fig, width="stretch")
    
    st.divider()
    
    st.markdown("### Perfil de factores por clúster")
    
    factores = [f'F{i}' for i in range(1, 28)]
    cluster_profiles = {}
    for cluster in [0, 1]:
        cluster_data = df_filtrado[df_filtrado['cluster'] == cluster]
        if len(cluster_data) > 0:
            cluster_profiles[cluster] = cluster_data[factores].mean() * 100
    
    if cluster_profiles:
        diff = cluster_profiles[0] - cluster_profiles[1]
        top_diff = diff.abs().sort_values(ascending=False).head(5)
        
        st.markdown("#### Factores que más diferencian los clústeres")
        
        categories = list(top_diff.index)
        cluster0_values = [cluster_profiles[0][cat] for cat in categories]
        cluster1_values = [cluster_profiles[1][cat] for cat in categories]
        categories_desc = [factores_dict[cat][0] for cat in categories]
        
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(r=cluster0_values, theta=categories_desc, fill='toself', name='Cluster 0', line_color='#1E90FF'))
        fig.add_trace(go.Scatterpolar(r=cluster1_values, theta=categories_desc, fill='toself', name='Cluster 1', line_color='#FF6347'))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), showlegend=True, height=400, margin=dict(t=50))
        st.plotly_chart(fig, width="stretch")
        
        st.markdown("#### Diferencias significativas en factores clave")
        st.caption("🔵 Azul = Cluster 0 con mayor valor | 🔴 Rojo = Cluster 1 con mayor valor")
        
        comparison_data = []
        for factor in top_diff.index:
            f_desc = factores_dict[factor][0]
            c0_val = cluster_profiles[0][factor]
            c1_val = cluster_profiles[1][factor]
            diff_val = c0_val - c1_val
            comparison_data.append({'Factor': f_desc, 'Cluster 0 (%)': c0_val, 'Cluster 1 (%)': c1_val, 'Diferencia': diff_val})
        
        comparison_df = pd.DataFrame(comparison_data)
        styled_df = comparison_df.style.format({'Cluster 0 (%)': '{:.1f}', 'Cluster 1 (%)': '{:.1f}', 'Diferencia': '{:.1f}'}).apply(
            lambda row: ['',
                'background-color: #1E90FF; color: white; font-weight: bold;' if row['Diferencia'] > 0 else 'background-color: #DC143C; color: white; font-weight: bold;',
                'background-color: #1E90FF; color: white; font-weight: bold;' if row['Diferencia'] > 0 else 'background-color: #DC143C; color: white; font-weight: bold;',
                'background-color: #1E90FF; color: white; font-weight: bold;' if row['Diferencia'] > 0 else 'background-color: #DC143C; color: white; font-weight: bold;'
            ], axis=1
        )
        st.dataframe(styled_df, width="stretch")
    
    st.divider()
    
    st.markdown("### Perfil detallado por clúster")
    st.caption("🟢 Verde = Factor de Servicio | 🟠 Naranja = Factor de Producto")
    
    tab1, tab2 = st.tabs(["Cluster 0", "Cluster 1"])
    
    for i, tab in enumerate([tab1, tab2]):
        with tab:
            if i in cluster_profiles:
                top_factors = cluster_profiles[i].sort_values(ascending=False).head(10)
                
                plot_data = pd.DataFrame({
                    'Factor': [factores_dict[f][0] for f in top_factors.index],
                    'Incidencia (%)': top_factors.values,
                    'Categoría': [factores_dict[f][1] for f in top_factors.index]
                })
                
                fig = go.Figure(go.Bar(
                    x=plot_data['Incidencia (%)'],
                    y=plot_data['Factor'],
                    orientation='h',
                    marker_color=['#2E8B57' if cat == "Servicio" else '#FF8C00' for cat in plot_data['Categoría']],
                    text=[f"{val:.1f}%" for val in plot_data['Incidencia (%)']],
                    textposition='outside'
                ))
                
                fig.update_layout(title=f'Top 10 factores para Cluster {i}', xaxis_title='Incidencia (%)', yaxis={'categoryorder': 'total ascending'}, height=400, margin=dict(t=50))
                st.plotly_chart(fig, width="stretch")
                
                serv_count = sum(1 for f in top_factors.index if factores_dict[f][1] == "Servicio")
                prod_count = sum(1 for f in top_factors.index if factores_dict[f][1] == "Producto")
                st.markdown(f"En los 10 factores más relevantes: **{serv_count} de Servicio** y **{prod_count} de Producto**.")
                
                with st.expander("Ver todos los factores"):
                    full_data = pd.DataFrame({
                        'Factor': [factores_dict[f][0] for f in factores],
                        'Incidencia (%)': cluster_profiles[i].values,
                        'Categoría': [factores_dict[f][1] for f in factores]
                    })
                    st.dataframe(
                        full_data.sort_values('Incidencia (%)', ascending=False).style.format({'Incidencia (%)': '{:.1f}%'}).background_gradient(cmap='Blues', subset=['Incidencia (%)'], vmin=0, vmax=100),
                        width="stretch"
                    )
            else:
                st.info(f"No hay datos suficientes para mostrar el perfil del Cluster {i}.")