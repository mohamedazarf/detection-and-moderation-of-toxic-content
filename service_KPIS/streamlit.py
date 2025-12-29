import streamlit as st
import pandas as pd
from pymongo import MongoClient
import matplotlib.pyplot as plt
import seaborn as sns

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017/")

# Liste des bases de données à afficher
databases = ["sudOuest", "leFigaro"]
kpi_names = [
    "Top Toxic Articles",
    "Top Authors by Article Count",
    "Most Dominant Labels",
    "Toxic Articles by Month",
    "Top Articles by Toxic Comments",
    "Top Toxic Image Articles",
    "Toxic Image Percentage",
    "Articles Containing Toxic Images Percentage",
    "Top Toxic Image Authors",
    "Évolution mensuelle des images toxiques"
]

def load_kpi(db, kpi_name):
    kpi = db.kpi.find_one({"kpi_name": kpi_name})
    if not kpi or "values" not in kpi or not kpi["values"]:
        return None, "Aucune donnée disponible."
    df = pd.DataFrame(kpi["values"])
    return df, kpi.get("description", "")

def toxic_articles_by_date(articles):
    valid_articles = [
        article for article in articles
        if "date" in article and article["date"] not in [None, "date inconnue", "Date inconnue", ""]
    ]

    if not valid_articles:
        return pd.DataFrame(columns=["year_month", "toxic_article_count"])

    df = pd.DataFrame(valid_articles)

    if "date" not in df.columns:
        return pd.DataFrame(columns=["year_month", "toxic_article_count"])

    df["date"] = df["date"].astype(str).str.strip()
    df["date"] = pd.to_datetime(df["date"], format="%Y/%m/%d %H:%M", errors="coerce")

    df = df.dropna(subset=["date"])  # Supprimer les dates invalides
    if df.empty:
        return pd.DataFrame(columns=["year_month", "toxic_article_count"])

    df["year_month"] = df["date"].dt.to_period("M")
    toxic_counts = df.groupby("year_month").size().reset_index(name="toxic_article_count")

    return toxic_counts

def plot_toxic_trend(toxic_counts):
    toxic_counts["year_month"] = toxic_counts["year_month"].astype(str)

    plt.figure(figsize=(12, 6))
    sns.lineplot(data=toxic_counts, x="year_month", y="toxic_article_count", marker="o", linestyle="-", color="red")

    plt.xlabel("Mois")
    plt.ylabel("Nombre d'articles toxiques")
    plt.title("Tendance des articles toxiques par mois")
    plt.xticks(rotation=45)
    plt.grid(True)

    st.pyplot(plt)

# Interface principale
st.title("📊 Tableau de bord des KPIs de toxicité")

for db_name in databases:
    st.header(db_name)

    db = client[db_name]

    for kpi_name in kpi_names:
        st.subheader(f"📌 {kpi_name}")
        df, description = load_kpi(db, kpi_name)

        if df is None:
            st.warning(f"❌ {description}")
        else:
            st.markdown(f"📄 **Description :** {description}")
            show_graph = st.button(f"Afficher le graphe pour {kpi_name} ({db_name})", key=f"{kpi_name}_{db_name}")

            if show_graph:
                st.dataframe(df)

                if kpi_name == "Toxic Articles by Month":
                    st.write("📈 Graphique des articles toxiques par mois :")
                    toxic_counts = toxic_articles_by_date(df.to_dict("records"))

                    if toxic_counts.empty:
                        st.warning("Aucune donnée valide pour afficher le graphique des articles toxiques par mois.")
                    else:
                        fig, ax = plt.subplots()
                        ax.barh(toxic_counts["year_month"].astype(str), toxic_counts["toxic_article_count"])
                        ax.set_title("Toxic Articles by Month")
                        ax.set_xlabel("Nombre d'articles toxiques")
                        ax.set_ylabel("Mois")
                        plt.xticks(rotation=45)
                        st.pyplot(fig)

                        st.write("📈 Tendance des articles toxiques par mois :")
                        plot_toxic_trend(toxic_counts)

                elif "value" in df.columns and "label" in df.columns:
                    st.write("📈 Graphe des autres KPIs :")
                    fig, ax = plt.subplots()
                    ax.barh(df["label"], df["value"])
                    ax.set_title(kpi_name)
                    ax.set_xlabel("Valeur")
                    ax.set_ylabel("Label")
                    plt.xticks(rotation=45)
                    st.pyplot(fig)

                elif df.shape[1] >= 2:
                    st.write("📈 Graphe des autres KPIs :")
                    fig, ax = plt.subplots()
                    ax.barh(df.iloc[:, 0], df.iloc[:, 1])
                    ax.set_title(kpi_name)
                    ax.set_xlabel("Valeur")
                    ax.set_ylabel("Label")
                    plt.xticks(rotation=45)
                    st.pyplot(fig)

                else:
                    st.info("Pas assez de colonnes pour générer un graphique.")



# import streamlit as st
# import pandas as pd
# from pymongo import MongoClient
# import matplotlib.pyplot as plt
# import seaborn as sns

# # Connexion à MongoDB
# client = MongoClient("mongodb://localhost:27017/")

# # Liste des bases de données à afficher
# databases = ["sudOuest", "leFigaro"]
# kpi_names = [
#     "Top Toxic Articles",
#     "Top Authors by Article Count",
#     "Most Dominant Labels",
#     "Toxic Articles by Month",
#     "Top Articles by Toxic Comments",
#     "Top Toxic Image Articles",
#     "Toxic Image Percentage",
#     "Articles Containing Toxic Images Percentage",
#     "Top Toxic Image Authors",
#     "Évolution mensuelle des images toxiques"
# ]

# def load_kpi(db, kpi_name):
#     kpi = db.kpi.find_one({"kpi_name": kpi_name})
#     if not kpi or "values" not in kpi or not kpi["values"]:
#         return None, "Aucune donnée disponible."
#     df = pd.DataFrame(kpi["values"])
#     return df, kpi.get("description", "")

# def toxic_articles_by_date(articles):
#     valid_articles = [
#         article for article in articles
#         if "date" in article and article["date"] not in [None, "date inconnue", "Date inconnue", ""]
#     ]

#     # Convertir en DataFrame
#     df = pd.DataFrame(valid_articles)

#     # Supprimer les espaces inutiles et convertir en datetime
#     df["date"] = df["date"].str.strip()
#     df["date"] = pd.to_datetime(df["date"], format="%Y/%m/%d %H:%M", errors="coerce")
#     df["year_month"] = df["date"].dt.to_period("M")
#     toxic_counts = df.groupby("year_month").size().reset_index(name="toxic_article_count")

#     return toxic_counts

# def plot_toxic_trend(toxic_counts):
#     # Convertir en format datetime pour un affichage correct sur l'axe X
#     toxic_counts["year_month"] = toxic_counts["year_month"].astype(str)

#     # Configurer le style du graphique
#     plt.figure(figsize=(12, 6))
#     sns.lineplot(data=toxic_counts, x="year_month", y="toxic_article_count", marker="o", linestyle="-", color="red")

#     # Personnalisation du graphique
#     plt.xlabel("Mois")
#     plt.ylabel("Nombre d'articles toxiques")
#     plt.title("Tendance des articles toxiques par mois")
#     plt.xticks(rotation=45)  # Rotation pour une meilleure lisibilité des dates
#     plt.grid(True)

#     # Afficher le graphique
#     st.pyplot(plt)

# st.title("📊 Tableau de bord des KPIs de toxicité")

# for db_name in databases:
#     st.header(db_name)

#     db = client[db_name]

#     for kpi_name in kpi_names:
#         st.subheader(f"📌 {kpi_name}")
#         df, description = load_kpi(db, kpi_name)

#         if df is None:
#             st.warning(f"❌ {description}")
#         else:
#             st.markdown(f"📄 **Description :** {description}")
#             show_graph = st.button(f"Afficher le graphe pour {kpi_name} ({db_name})", key=f"{kpi_name}_{db_name}")

#             if show_graph:
#                 st.dataframe(df)

#                 # Affichage du graphe pour Toxic Articles by Month
#                 if kpi_name == "Toxic Articles by Month":
#                     # Graphique en barres horizontales
#                     st.write("📈 Graphique des articles toxiques par mois :")
#                     toxic_counts = toxic_articles_by_date(df.to_dict("records"))
#                     fig, ax = plt.subplots()
#                     ax.barh(toxic_counts["year_month"].astype(str), toxic_counts["toxic_article_count"])  # Graphique en barres horizontales
#                     ax.set_title("Toxic Articles by Month")
#                     ax.set_xlabel("Nombre d'articles toxiques")
#                     ax.set_ylabel("Mois")
#                     plt.xticks(rotation=45)
#                     st.pyplot(fig)

#                     # Graphique de tendance
#                     st.write("📈 Tendance des articles toxiques par mois :")
#                     plot_toxic_trend(toxic_counts)

#                 # Graphiques pour d'autres KPI si nécessaire
#                 elif "value" in df.columns and "label" in df.columns:
#                     st.write("📈 Graphe des autres KPIs :")
#                     fig, ax = plt.subplots()
#                     ax.barh(df["label"], df["value"])  # Graphique en barres horizontales
#                     ax.set_title(kpi_name)
#                     ax.set_xlabel("Valeur")
#                     ax.set_ylabel("Label")
#                     plt.xticks(rotation=45)
#                     st.pyplot(fig)
#                 elif df.shape[1] >= 2:
#                     st.write("📈 Graphe des autres KPIs :")
#                     fig, ax = plt.subplots()
#                     ax.barh(df.iloc[:, 0], df.iloc[:, 1])  # Graphique en barres horizontales
#                     ax.set_title(kpi_name)
#                     ax.set_xlabel("Valeur")
#                     ax.set_ylabel("Label")
#                     plt.xticks(rotation=45)
#                     st.pyplot(fig)
#                 else:
#                     st.info("Pas assez de colonnes pour générer un graphique.")



# import streamlit as st
# import pandas as pd
# from pymongo import MongoClient
# import matplotlib.pyplot as plt

# # Connexion à MongoDB
# client = MongoClient("mongodb://localhost:27017/")

# # Liste des bases de données à afficher
# databases = ["sudOuest", "leFigaro"]
# kpi_names = [
#     "Top Toxic Articles",
#     "Top Authors by Article Count",
#     "Most Dominant Labels",
#     "Toxic Articles by Month",
#     "Top Articles by Toxic Comments",
#     "Top Toxic Image Articles",
#     "Toxic Image Percentage",
#     "Articles Containing Toxic Images Percentage",
#     "Top Toxic Image Authors",
#     "Évolution mensuelle des images toxiques"
# ]

# def load_kpi(db, kpi_name):
#     kpi = db.kpi.find_one({"kpi_name": kpi_name})
#     if not kpi or "values" not in kpi or not kpi["values"]:
#         return None, "Aucune donnée disponible."
#     df = pd.DataFrame(kpi["values"])
#     return df, kpi.get("description", "")

# st.title("📊 Tableau de bord des KPIs de toxicité")

# for db_name in databases:
#     st.header(db_name)

#     db = client[db_name]

#     for kpi_name in kpi_names:
#         st.subheader(f"📌 {kpi_name}")
#         df, description = load_kpi(db, kpi_name)

#         if df is None:
#             st.warning(f"❌ {description}")
#         else:
#             st.markdown(f"📄 **Description :** {description}")
#             show_graph = st.button(f"Afficher le graphe pour {kpi_name} ({db_name})", key=f"{kpi_name}_{db_name}")

#             if show_graph:
#                 st.dataframe(df)

#                 # Affichage du graphe pour Toxic Articles by Month
#                 if kpi_name == "Toxic Articles by Month":
#                     # Graphique en barres horizontales
#                     st.write("📈 Graphique des articles toxiques par mois :")
#                     fig, ax = plt.subplots()
#                     ax.barh(df["month"], df["value"])  # Graphique en barres horizontales
#                     ax.set_title("Toxic Articles by Month")
#                     ax.set_xlabel("Nombre d'articles toxiques")
#                     ax.set_ylabel("Mois")
#                     plt.xticks(rotation=45)
#                     st.pyplot(fig)

#                     # Graphique de tendance
#                     st.write("📈 Tendance des articles toxiques par mois :")
#                     fig2, ax2 = plt.subplots()
#                     ax2.plot(df["month"], df["value"], marker='o', color='r', linestyle='-', linewidth=2)
#                     ax2.set_title("Tendance des articles toxiques par mois")
#                     ax2.set_xlabel("Mois")
#                     ax2.set_ylabel("Nombre d'articles toxiques")
#                     ax2.set_xticks(df["month"])  # Pour garantir que tous les mois sont affichés sur l'axe X
#                     ax2.set_xticklabels(df["month"], rotation=45)
#                     st.pyplot(fig2)

#                 # Graphiques pour d'autres KPI si nécessaire
#                 elif "value" in df.columns and "label" in df.columns:
#                     st.write("📈 Graphe des autres KPIs :")
#                     fig, ax = plt.subplots()
#                     ax.barh(df["label"], df["value"])  # Graphique en barres horizontales
#                     ax.set_title(kpi_name)
#                     ax.set_xlabel("Valeur")
#                     ax.set_ylabel("Label")
#                     plt.xticks(rotation=45)
#                     st.pyplot(fig)
#                 elif df.shape[1] >= 2:
#                     st.write("📈 Graphe des autres KPIs :")
#                     fig, ax = plt.subplots()
#                     ax.barh(df.iloc[:, 0], df.iloc[:, 1])  # Graphique en barres horizontales
#                     ax.set_title(kpi_name)
#                     ax.set_xlabel("Valeur")
#                     ax.set_ylabel("Label")
#                     plt.xticks(rotation=45)
#                     st.pyplot(fig)
#                 else:
#                     st.info("Pas assez de colonnes pour générer un graphique.")





# import streamlit as st
# import pandas as pd
# from pymongo import MongoClient
# import matplotlib.pyplot as plt

# # Connexion à MongoDB
# client = MongoClient("mongodb://localhost:27017/")

# # Liste des bases de données à afficher
# databases = ["sudOuest", "leFigaro"]
# kpi_names = [
#     "Top Toxic Articles",
#     "Top Authors by Article Count",
#     "Most Dominant Labels",
#     "Toxic Articles by Month",
#     "Top Articles by Toxic Comments",
#     "Top Toxic Image Articles",
#     "Toxic Image Percentage",
#     "Articles Containing Toxic Images Percentage",
#     "Top Toxic Image Authors",
#     "Évolution mensuelle des images toxiques"
# ]

# def load_kpi(db, kpi_name):
#     kpi = db.kpi.find_one({"kpi_name": kpi_name})
#     if not kpi or "values" not in kpi or not kpi["values"]:
#         return None, "Aucune donnée disponible."
#     df = pd.DataFrame(kpi["values"])
#     return df, kpi.get("description", "")

# st.title("📊 Tableau de bord des KPIs de toxicité")

# for db_name in databases:
#     st.header(db_name)

#     db = client[db_name]

#     for kpi_name in kpi_names:
#         st.subheader(f"📌 {kpi_name}")
#         df, description = load_kpi(db, kpi_name)

#         if df is None:
#             st.warning(f"❌ {description}")
#         else:
#             st.markdown(f"📄 **Description :** {description}")
#             show_graph = st.button(f"Afficher le graphe pour {kpi_name} ({db_name})", key=f"{kpi_name}_{db_name}")

#             if show_graph:
#                 st.dataframe(df)

#                 # Affichage d’un graphe simple selon la structure du dataframe
#                 st.write("📈 Graphe :")
#                 if "value" in df.columns and "label" in df.columns:
#                     fig, ax = plt.subplots()
#                     ax.barh(df["label"], df["value"])  # Changer le type de graphique pour une barre horizontale
#                     ax.set_title(kpi_name)
#                     ax.set_xlabel("Valeur")  # Ajout de l'étiquette à l'axe des x
#                     ax.set_ylabel("Label")  # Ajout de l'étiquette à l'axe des y
#                     plt.xticks(rotation=45)  # Rotation des labels sur l'axe des X
#                     st.pyplot(fig)
#                 elif df.shape[1] >= 2:
#                     fig, ax = plt.subplots()
#                     ax.barh(df.iloc[:, 0], df.iloc[:, 1])  # Changer le type de graphique pour une barre horizontale
#                     ax.set_title(kpi_name)
#                     ax.set_xlabel("Valeur")
#                     ax.set_ylabel("Label")
#                     plt.xticks(rotation=45)  # Rotation des labels sur l'axe des X
#                     st.pyplot(fig)
#                 else:
#                     st.info("Pas assez de colonnes pour générer un graphique.")



# import streamlit as st
# import pandas as pd
# from pymongo import MongoClient
# import matplotlib.pyplot as plt

# # Connexion à MongoDB
# client = MongoClient("mongodb://localhost:27017/")

# # Liste des bases de données à afficher
# databases = ["sudOuest", "leFigaro"]
# kpi_names = [
#  "Top Toxic Articles",
#     "Top Authors by Article Count",
#     "Most Dominant Labels",
#     "Toxic Articles by Month",
#     "Top Articles by Toxic Comments",
#     "Top Toxic Image Articles",
#     "Toxic Image Percentage",
#     "Articles Containing Toxic Images Percentage",
#     "Top Toxic Image Authors",
#     "Évolution mensuelle des images toxiques"
# ]

# def load_kpi(db, kpi_name):
#     kpi = db.kpi.find_one({"kpi_name": kpi_name})
#     if not kpi or "values" not in kpi or not kpi["values"]:
#       return None, "Aucune donnée disponible."
#     df = pd.DataFrame(kpi["values"])

#     return df, kpi.get("description", "")

# st.title("📊 Tableau de bord des KPIs de toxicité")

# for db_name in databases:
#     st.header(db_name)

#     db = client[db_name]

#     for kpi_name in kpi_names:
#         st.subheader(f"📌 {kpi_name}")
#         df, description = load_kpi(db, kpi_name)

#         if df is None:
#             st.warning(f"❌ {description}")
#         else:
#             st.markdown(f"📄 **Description :** {description}")
#             show_graph = st.button(f"Afficher le graphe pour {kpi_name} ({db_name})", key=f"{kpi_name}_{db_name}")

#             if show_graph:
#                 st.dataframe(df)

#                 # Affichage d’un graphe simple selon la structure du dataframe
#                 st.write("📈 Graphe :")
#                 if "value" in df.columns and "label" in df.columns:
#                     fig, ax = plt.subplots()
#                     ax.bar(df["label"], df["value"])
#                     ax.set_title(kpi_name)
#                     ax.set_ylabel("Valeur")
#                     st.pyplot(fig)
#                 elif df.shape[1] >= 2:
#                     fig, ax = plt.subplots()
#                     ax.bar(df.iloc[:, 0], df.iloc[:, 1])
#                     ax.set_title(kpi_name)
#                     st.pyplot(fig)
#                 else:
#                     st.info("Pas assez de colonnes pour générer un graphique.")




# import streamlit as st
# from pymongo import MongoClient
# import pandas as pd

# # Connexion Mongo
# def connect(database_name):
#     client = MongoClient("mongodb://localhost:27017/")
#     return client[database_name]

# # Fonction pour charger un KPI depuis MongoDB
# def load_kpi(db, kpi_name):
#     kpi = db.kpi.find_one({"kpi_name": kpi_name})
#     if kpi:
#         return pd.DataFrame(kpi["values"]), kpi.get("description", "")
#     else:
#         return None, None

# # Liste des KPIs à afficher
# kpis_to_display = [
#     "Top Toxic Articles",
#     "Top Authors by Article Count",
#     "Most Dominant Labels",
#     "Toxic Articles by Month",
#     "Top Articles by Toxic Comments",
#     "Top Toxic Image Articles",
#     "Toxic Image Percentage",
#     "Articles Containing Toxic Images Percentage",
#     "Top Toxic Image Authors",
#     "Évolution mensuelle des images toxiques"
# ]

# # Interface
# st.title("📊 Tableau de bord des KPIs de toxicité")

# # Onglets pour chaque base
# tabs = st.tabs(["Sud Ouest", "Le Figaro"])

# for i, db_name in enumerate(["sudOuest", "leFigaro"]):
#     with tabs[i]:
#         db = connect(db_name)
#         st.subheader(f"📂 Base de données : {db_name}")

#         for kpi_name in kpis_to_display:
#             df, description = load_kpi(db, kpi_name)
#             st.markdown(f"### 📌 {kpi_name}")
#             if description:
#                 st.markdown(f"**📝 Description**: {description}")
#             if df is not None and not df.empty:
#                 st.dataframe(df)
#             else:
#                 st.info(f"🔍 KPI non disponible ou vide : **{kpi_name}**")
