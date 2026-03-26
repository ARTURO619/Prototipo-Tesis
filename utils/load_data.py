# utils/load_data.py
import pandas as pd

def load_clustered_data():
    """Carga la base de datos clusterizada desde archivo Excel."""
    df = pd.read_excel("data/Clustered Data.xlsx")
    if 'cluster' in df.columns:
        df['cluster'] = df['cluster'].astype(int)
    return df

def load_demographics():
    """Carga los resultados del análisis demográfico desde archivo Excel."""
    sheets = ['Por_Cluster', 'Por_Factor', 'Factor_y_Cluster']
    return {
        sheet: pd.read_excel("data/Resultados_Demograficos.xlsx", sheet_name=sheet)
        for sheet in sheets
    }

def load_association_rules():
    """Carga las reglas de asociación desde archivo Excel."""
    return pd.read_excel("data/Reglas_Asociacion_Final.xlsx")