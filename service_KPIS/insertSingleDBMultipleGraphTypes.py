import streamlit as st
import pandas as pd
from pymongo import MongoClient
import matplotlib.pyplot as plt
import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Lire la variable MODE
mode = os.getenv('MODE', 'dev')  # 'dev' par défaut si la variable n'existe pas

# Choisir l'URL en fonction du mode
if mode == 'prod':
    client = MongoClient('mongodb://mongo:27017/')
else:
    client = MongoClient('mongodb://localhost:27017/')

# Connexion MongoDB
@st.cache_resource
def get_kpi_data():
    # client = MongoClient("mongodb://localhost:27017/")
    db = client["kpis_store"]
    return list(db["kpi"].find())

# Fonctions de visualisation avec taille réduite
def plot_top_toxic_articles(df):
    df = df.drop_duplicates(subset='title')
    df_sorted = df.sort_values(by='global_score')
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(df_sorted['title'], df_sorted['global_score'], color='crimson')
    ax.set_xlabel("Score moyen de toxicité")
    ax.set_title("Top 10 articles toxiques")
    plt.tight_layout()
    st.pyplot(fig)

def plot_top_authors(df):
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(df['author'], df['num_articles'], color='orange')
    ax.set_ylabel("Articles toxiques")
    ax.set_title("Top auteurs")
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    st.pyplot(fig)

def plot_toxicity_labels(df):
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.pie(df["Count"], labels=df["Toxicity Type"], autopct='%1.1f%%', startangle=140)
    ax.set_title("Types de toxicité")
    ax.axis('equal')
    plt.tight_layout()
    st.pyplot(fig)

def plot_articles_by_month(df):
    df_sorted = df.sort_values(by='year_month')
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.plot(df_sorted['year_month'], df_sorted['toxic_article_count'], marker='o', color='teal')
    ax.set_title("Articles toxiques / mois")
    ax.set_ylabel("Nombre")
    ax.set_xlabel("Mois")
    ax.tick_params(axis='x', rotation=45)
    plt.tight_layout()
    st.pyplot(fig)

def plot_top_articles_by_comments(df):
    df = df.dropna(subset=['article_title', 'num_toxic_comments'])
    df_sorted = df.sort_values(by='num_toxic_comments')
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(df_sorted['article_title'], df_sorted['num_toxic_comments'], color='darkblue')
    ax.set_xlabel("Commentaires toxiques")
    ax.set_title("Articles avec plus de commentaires toxiques")
    plt.tight_layout()
    st.pyplot(fig)


def plot_top_articles_by_phishing_comments(df):
    df = df.dropna(subset=['article_title', 'num_phishing_comments'])
    df_sorted = df.sort_values(by='num_phishing_comments')
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(df_sorted['article_title'], df_sorted['num_phishing_comments'], color='purple')
    ax.set_xlabel("Commentaires phishing émotionnels")
    ax.set_title("Articles avec plus de commentaires phishing émotionnels")
    plt.tight_layout()
    st.pyplot(fig)


# Streamlit App
st.set_page_config(page_title="KPI Toxicité", layout="wide")
st.title("📊 Tableau de bord des indicateurs de toxicité")

data = get_kpi_data()

for kpi in data:
    kpi_name = kpi.get("kpi_name", "KPI inconnu")
    st.subheader(f"🔹 {kpi_name}")
    st.caption(kpi.get("description", ""))

    values = kpi.get("values", [])
    if not values or not isinstance(values, list) or not values[0]:
        st.warning("Aucune donnée disponible pour ce KPI.")
        continue

    df = pd.DataFrame(values)

    #  Affichage de la table (mini tableau compact)
    with st.expander("🔍 Données sources"):
        st.dataframe(df, use_container_width=True)

    #  Affichage graphique
    if kpi_name == "Top Toxic Articles":
        plot_top_toxic_articles(df)
    elif kpi_name == "Top Authors by Article Count":
        plot_top_authors(df)
    elif kpi_name == "Most Dominant Labels":
        plot_toxicity_labels(df)
    elif kpi_name == "Toxic Articles by Month":
        plot_articles_by_month(df)
    elif kpi_name == "Top Articles by Toxic Comments":
        plot_top_articles_by_comments(df)
    elif kpi_name == "Top Articles by Emotional Phishing Comments":   
        plot_top_articles_by_phishing_comments(df)
    else:
        st.info("Aucune visualisation prédéfinie pour ce KPI.")





# import streamlit as st
# import pandas as pd
# from pymongo import MongoClient
# import matplotlib.pyplot as plt

# # Connexion à MongoDB
# @st.cache_resource
# def get_kpi_data():
#     client = MongoClient("mongodb://localhost:27017/")
#     db = client["kpis_store"]
#     return list(db["kpi"].find())

# # Fonctions de visualisation pour chaque KPI
# def plot_top_toxic_articles(df):
#     df = df.drop_duplicates(subset='title')
#     df_sorted = df.sort_values(by='global_score')
#     fig, ax = plt.subplots()
#     ax.barh(df_sorted['title'], df_sorted['global_score'], color='crimson')
#     ax.set_xlabel("Score moyen de toxicité")
#     ax.set_title("Top 10 des articles les plus toxiques")
#     st.pyplot(fig)

# def plot_top_authors(df):
#     fig, ax = plt.subplots()
#     ax.bar(df['author'], df['num_articles'], color='orange')
#     ax.set_ylabel("Nombre d'articles toxiques")
#     ax.set_title("Top auteurs par nombre d'articles toxiques")
#     ax.tick_params(axis='x', rotation=45)
#     st.pyplot(fig)

# def plot_toxicity_labels(df):
#     fig, ax = plt.subplots()
#     ax.pie(df["Count"], labels=df["Toxicity Type"], autopct='%1.1f%%', startangle=140)
#     ax.set_title("Répartition des types de toxicité")
#     ax.axis('equal')
#     st.pyplot(fig)

# def plot_articles_by_month(df):
#     df_sorted = df.sort_values(by='year_month')
#     fig, ax = plt.subplots()
#     ax.plot(df_sorted['year_month'], df_sorted['toxic_article_count'], marker='o', linestyle='-', color='teal')
#     ax.set_title("Évolution mensuelle des articles toxiques")
#     ax.set_ylabel("Nombre d’articles")
#     ax.set_xlabel("Mois")
#     ax.tick_params(axis='x', rotation=45)
#     st.pyplot(fig)

# def plot_top_articles_by_comments(df):
#     df = df.dropna(subset=['article_title', 'num_toxic_comments'])
#     df_sorted = df.sort_values(by='num_toxic_comments')
#     fig, ax = plt.subplots()
#     ax.barh(df_sorted['article_title'], df_sorted['num_toxic_comments'], color='darkblue')
#     ax.set_xlabel("Nombre de commentaires toxiques")
#     ax.set_title("Articles avec le plus de commentaires toxiques")
#     st.pyplot(fig)

# # Application Streamlit
# st.set_page_config(page_title="KPI Toxicité", layout="wide")
# st.title("📊 Tableau de bord des indicateurs de toxicité")

# data = get_kpi_data()

# for kpi in data:
#     kpi_name = kpi.get("kpi_name", "Inconnu")
#     st.subheader(f"🔹 {kpi_name}")
#     st.caption(kpi.get("description", ""))

#     values = kpi.get("values", [])
#     if not values or not isinstance(values, list) or not values[0]:
#         st.warning("Aucune donnée disponible pour ce KPI.")
#         continue

#     df = pd.DataFrame(values)

#     # Affichage adapté
#     if kpi_name == "Top Toxic Articles":
#         plot_top_toxic_articles(df)
#     elif kpi_name == "Top Authors by Article Count":
#         plot_top_authors(df)
#     elif kpi_name == "Most Dominant Labels":
#         plot_toxicity_labels(df)
#     elif kpi_name == "Toxic Articles by Month":
#         plot_articles_by_month(df)
#     elif kpi_name == "Top Articles by Toxic Comments":
#         plot_top_articles_by_comments(df)
#     else:
#         st.dataframe(df)
