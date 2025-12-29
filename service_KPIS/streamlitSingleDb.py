import streamlit as st
from pymongo import MongoClient
import pandas as pd
import plotly.express as px

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017/")
db_kpis = client["kpis_store"]
collection = db_kpis["kpi"]

# Titre de l'application
st.set_page_config(page_title="Tableau de bord des KPIs", layout="wide")
st.title("📊 Tableau de bord des KPIs de toxicité")

# Liste des KPIs disponibles
kpi_names = [doc["kpi_name"] for doc in collection.find({}, {"kpi_name": 1})]
selected_kpi = st.selectbox("Sélectionnez un KPI à visualiser :", kpi_names)

# Récupération et affichage du KPI sélectionné
kpi_doc = collection.find_one({"kpi_name": selected_kpi})

if kpi_doc:
    st.subheader(f"🧾 {kpi_doc['kpi_name']}")
    st.caption(kpi_doc.get("description", ""))
    st.caption(f"📅 Dernière mise à jour : {kpi_doc.get('last_updated', 'Inconnue')}")
    
    # Transformation en DataFrame
    df = pd.DataFrame(kpi_doc["values"])

    # Affichage du tableau
    st.dataframe(df, use_container_width=True)

    # Si deux colonnes numériques -> graphe
    if len(df.columns) >= 2:
        col1, col2 = df.columns[:2]

        # Affichage du graphe si possible
        if pd.api.types.is_numeric_dtype(df[col2]):
            fig = px.bar(df, x=col1, y=col2, title="Visualisation", text_auto=True)
            st.plotly_chart(fig, use_container_width=True)
