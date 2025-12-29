import datetime
from pymongo import MongoClient
import pandas as pd
from collections import Counter
from dateutil import parser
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

def insert_kpi(db_connection, kpi_name, description, df, value_columns):
    if df is None:
        print(f" Aucune donnée à insérer pour le KPI '{kpi_name}'")
        return
    
    if not all(col in df.columns for col in value_columns):
        raise ValueError("Une ou plusieurs colonnes spécifiées n'existent pas dans le DataFrame.")

    kpi_data = {
        "kpi_name": kpi_name,
        "description": description,
        "values": df[value_columns].to_dict(orient="records"),
        "last_updated": datetime.datetime.now().strftime("%Y-%m-%d")
    }
    collection = db_connection["kpi"]
    collection.update_one({"kpi_name": kpi_name}, {"$set": kpi_data}, upsert=True)
    print(f"KPI '{kpi_name}' inséré avec succès avec les colonnes : {value_columns}")


def extract_and_insert_kpis():
    # client = MongoClient("mongodb://localhost:27017/")
    db_source_sudouest = client["sudOuest"]
    db_source_lefigaro = client["leFigaro"]
    db_kpis = client["kpis_store"]

    all_articles = list(db_source_sudouest["toxic_articles"].find()) + list(db_source_lefigaro["toxic_articles"].find())
    all_comments= list(db_source_sudouest["toxic_comments"].find()) + list(db_source_lefigaro["toxic_comments"].find())
    # Normalisation des noms d'auteurs
    for article in all_articles:
        if 'author' in article and article['author']:
            article['author'] = article['author'].strip().lower()
        else:
            article['author'] = "inconnu"

    # KPI 1 : Top Toxic Articles
    article_scores = []
    seen_titles = set()  # Pour garder trace des titres déjà traités

    for article in all_articles:
        # Vérifier si l'article est un doublon
        title = article.get("title", "Titre inconnu")
        if title in seen_titles:
            continue
        seen_titles.add(title)
        
        toxic_sentences = article.get("toxic_sentences", [])
        if not toxic_sentences:
            continue
            
        scores = [sent["scores"]["toxicity"] for sent in toxic_sentences 
                if "scores" in sent and "toxicity" in sent["scores"]]
        
        if scores:
            avg_score = sum(scores) / len(scores)
            article_scores.append({
                "title": title,
                "global_score": round(avg_score, 3)
            })

    df_top_articles = pd.DataFrame(article_scores).sort_values(by="global_score", ascending=False).head(10)
    insert_kpi(db_kpis, "Top Toxic Articles", "Articles ayant les scores de toxicité moyens les plus élevés", df_top_articles, ["title", "global_score"])

    # KPI 2 : Top Authors by Article Count
    toxic_authors = Counter()
    for article in all_articles:
        if article.get("toxic_sentences"):
            toxic_authors[article["author"]] += 1
    df_top_authors = pd.DataFrame(toxic_authors.items(), columns=["author", "num_articles"]).sort_values(by="num_articles", ascending=False).head(5)
    insert_kpi(db_kpis, "Top Authors by Article Count", "Auteurs ayant le plus d’articles toxiques", df_top_authors, ["author", "num_articles"])

    # KPI 3 : Most Dominant Labels
    # On suppose que les types de toxicité sont des clés dans `scores`, on filtre tout sauf "toxicity"
    label_counter = Counter()
    for article in all_articles:
        for sentence in article.get("toxic_sentences", []):
            scores = sentence.get("scores", {})
            for label, score in scores.items():
                if label != "toxicity" and score >= 0.5:  # seuil de toxicité
                    label_counter[label] += 1
    df_labels = pd.DataFrame(label_counter.items(), columns=["Toxicity Type", "Count"]).sort_values(by="Count", ascending=False)
    insert_kpi(db_kpis, "Most Dominant Labels", "Types de toxicité les plus fréquents détectés", df_labels, ["Toxicity Type", "Count"])

    # KPI 4 : Toxic Articles by Month
    month_counter = Counter()
    for article in all_articles:
        date_str = article.get("date", "")
        if date_str.lower().startswith("date inconnue"):
            continue
        try:
            parsed_date = parser.parse(date_str, fuzzy=True)
            year_month = parsed_date.strftime("%Y-%m")
            if article.get("toxic_sentences"):
                month_counter[year_month] += 1
        except Exception:
            continue
    df_months = pd.DataFrame(month_counter.items(), columns=["year_month", "toxic_article_count"]).sort_values(by="year_month")
    insert_kpi(db_kpis, "Toxic Articles by Month", "Nombre d’articles toxiques publiés par mois", df_months, ["year_month", "toxic_article_count"])

    # KPI 5 : Top Articles by Toxic Comments
    
    counter = Counter()
    title_map = {}
    for comment in all_comments:
        article_id = str(comment["article_id"])
        counter[article_id] += 1
        title_map[article_id] = comment.get("article_title", "Titre inconnu")
        
    data = [{
            "article_title": title_map[aid],
            "num_toxic_comments": count
        } for aid, count in counter.items()]
        
    df = pd.DataFrame(data).sort_values(by="num_toxic_comments", ascending=False).head(10)
    insert_kpi(db_kpis, "Top Articles by Toxic Comments", "Articles ayant les plus nombreux commentaires toxiques", df, ["article_title", "num_toxic_comments"])


    # KPI 6 : Top Articles by Emotional Phishing Comments
    phishing_counter = Counter()
    phishing_title_map = {}

    for comment in all_comments:
        if comment.get("phishing_label") == True:
            article_id = str(comment["article_id"])
            phishing_counter[article_id] += 1
            phishing_title_map[article_id] = comment.get("article_title", "Titre inconnu")

    phishing_data = [{
        "article_title": phishing_title_map[aid],
        "num_phishing_comments": count
    } for aid, count in phishing_counter.items()]

    df_phishing = pd.DataFrame(phishing_data).sort_values(by="num_phishing_comments", ascending=False).head(10)

    insert_kpi(
        db_kpis,
        "Top Articles by Emotional Phishing Comments",
        "Articles ayant le plus de commentaires classés comme phishing émotionnels",
        df_phishing,
        ["article_title", "num_phishing_comments"]
    )


# Exécution
extract_and_insert_kpis()






