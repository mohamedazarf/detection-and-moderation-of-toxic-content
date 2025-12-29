import datetime
from pymongo import MongoClient
from collections import Counter
# client = MongoClient("mongodb://localhost:27017/")
def connect(database_name):
    client = MongoClient('MONGO_URI_conteneur','mongodb://mongo:27017/') # Pour exécution en conteneur
    # client = MongoClient('MongoDB_URI_local','mongodb://localhost:27017/')  # Pour exécution locale
    db = client[database_name]
    return db
def insert_kpi(db_connection,kpi_name, description, df, value_columns):
    """
    Insère un KPI dans MongoDB avec uniquement les colonnes spécifiées.

    - kpi_name : Nom du KPI
    - description : Description du KPI
    - df : DataFrame contenant les valeurs du KPI
    - value_columns : Liste des colonnes à stocker (ex: ["title", "global_score"])
    """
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
    # Insérer ou mettre à jour (évite les doublons)
    collection.update_one({"kpi_name": kpi_name}, {"$set": kpi_data}, upsert=True)
    print(f"✅ KPI '{kpi_name}' inséré avec succès avec les colonnes : {value_columns}")

import matplotlib.pyplot as plt
import pandas as pd
toxicity_labels = ["toxicity", "severe_toxicity", "obscene", "threat", "insult", "identity_attack", "sexual_explicit"]

def compute_toxicity_average_score(articles):
    results = []
    
    for article in articles:
        title = article.get("title", "Titre inconnu")  # Gérer les titres manquants
        toxic_sentences = article.get("toxic_sentences", [])
        
        total_scores = {key: 0 for key in toxicity_labels}
        count = len(toxic_sentences)

        if count > 0:
            for sentence in toxic_sentences:
                scores = sentence.get("scores", {})
                for key in toxicity_labels:
                    total_scores[key] += scores.get(key, 0)

            # Calcul des moyennes
            avg_scores = {key: round(value / count, 3) for key, value in total_scores.items()}
        else:
            avg_scores = {key: 0 for key in toxicity_labels}  # Éviter la division par zéro

        # Score global pondéré
        weights = {
            "toxicity": 0.3,
            "severe_toxicity": 0.2,
            "obscene": 0.1,
            "threat": 0.1,
            "insult": 0.1,
            "identity_attack": 0.1,
            "sexual_explicit": 0.1
        }   
        global_score = sum(avg_scores[key] * weights[key] for key in weights)
        avg_scores["global_score"] = round(global_score, 3)
        
        # # Debug: Afficher les scores avant d'ajouter au résultat
        # print(f"Scores pour {title}: {avg_scores}")
        
        results.append({"title": title, **avg_scores})  # Utiliser le titre corrigé

    # Vérification des résultats avant création du DataFrame
    # print(f"Résultats avant création du DataFrame : {results}")
    
    # Créer le DataFrame
    df_scores = pd.DataFrame(results)
    
    # # Vérifier les colonnes du DataFrame juste avant dropna()
    # print(f"Colonnes du DataFrame avant dropna : {df_scores.columns}")
    
    df_scores = df_scores.dropna(subset=["title", "global_score"])

    # # Afficher les résultats après suppression des lignes NaN
    # print(f"DataFrame après dropna: {df_scores.head()}")
    
    # Trier et retourner les 5 meilleurs articles
    df = df_scores.sort_values(by="global_score", ascending=False).drop_duplicates(subset=["title"]).head(5)
    return df



def toxicity_by_author(articles):
    author_toxicity = {}
    author_articles_count = {}

    for article in articles:
        author = article.get("author", "Auteur inconnu")  # Gérer les auteurs manquants
        scores = []
        
        # Vérifier si "toxic_sentences" est présent et non vide
        toxic_sentences = article.get("toxic_sentences", [])
        for sentence in toxic_sentences:
            scores.extend([sentence.get("scores", {}).get(label, 0) for label in toxicity_labels])
        
        if scores:
            avg_toxicity = sum(scores) / len(scores)  # Moyenne de toxicité
            if author not in author_toxicity:
                author_toxicity[author] = []
                author_articles_count[author] = 0
            author_toxicity[author].append(avg_toxicity)
            author_articles_count[author] += 1

    if not author_toxicity:  # Vérifier si aucun auteur n'a été trouvé
        return pd.DataFrame(columns=["author", "avg_toxicity", "num_articles"])

    # Convertir en DataFrame
    author_KPI = {
        "author": list(author_toxicity.keys()),
        "avg_toxicity": [sum(scores) / len(scores) for scores in author_toxicity.values()],
        "num_articles": [author_articles_count[a] for a in author_toxicity.keys()]
    }

    return pd.DataFrame(author_KPI)




def toxicity_label_by_frequency_kpi(articles) -> pd.DataFrame:
    articles = list(articles)
    toxicity_counts = {label: 0 for label in toxicity_labels if label != "toxicity"}

    for article in articles:
        toxic_sentences = article.get("toxic_sentences", [])  # Évite KeyError
        for sentence in toxic_sentences:    
            for label in toxicity_labels:
                if label == "toxicity":
                    continue
                score = sentence.get("scores", {}).get(label, 0)  # Évite KeyError si "scores" n'existe pas
                if score > 0.5:
                    toxicity_counts[label] += 1

    # Convertir en DataFrame
    toxicity_df = pd.DataFrame(list(toxicity_counts.items()), columns=["Toxicity Type", "Count"]).sort_values(by="Count", ascending=False)
    
    return toxicity_df


def toxic_articles_by_date(articles):
    valid_articles = [
        article for article in articles
        if "date" in article and article["date"] not in [None, "date inconnue", "Date inconnue", ""]
    ]
    # Convertir en DataFrame
    df = pd.DataFrame(valid_articles)
    # Supprimer les espaces inutiles et convertir en datetime
    df["date"] = df["date"].str.strip()
    df["date"] = pd.to_datetime(df["date"], format="%Y/%m/%d %H:%M", errors="coerce")
    df["year_month"] = df["date"].dt.to_period("M")

    df["year_month"] = df["year_month"].astype(str)
    toxic_counts = df.groupby("year_month").size().reset_index(name="toxic_article_count")

    return toxic_counts
    
def compute_image_toxicity_kpis(articles):
    total_images = 0
    total_toxic_images = 0
    total_articles = len(articles)
    articles_with_toxic_images = 0
    toxic_articles_list = []

    for article in articles:
        images = article.get("toxic_images", [])
        toxic_count = 0

        for image in images:
            scores = image.get("scores", {})
            if scores.get("toxicity", 0) > 0.5:
                toxic_count += 1

        total_images += len(images)

        if toxic_count > 0:
            articles_with_toxic_images += 1
            toxic_articles_list.append({
                "post_id": article.get("post_id"),
                "title": article.get("article_title"),
                "toxic_image_count": toxic_count
            })

    pct_toxic_images = (total_toxic_images / total_images * 100) if total_images > 0 else 0
    pct_articles_with_toxic_images = (articles_with_toxic_images / total_articles * 100) if total_articles > 0 else 0

    return toxic_articles_list, {
        "total_images": total_images,
        "total_toxic_images": sum([a["toxic_image_count"] for a in toxic_articles_list]),
        "percentage": round(pct_toxic_images, 2)
    }, {
        "total_articles": total_articles,
        "articles_with_toxic_images": articles_with_toxic_images,
        "percentage": round(pct_articles_with_toxic_images, 2)
    }
    
def top_articles_by_toxic_comments(db_connection):
    try:
        print(f"Recherche des commentaires toxiques dans {db_connection.name}...")
        
        # Pipeline corrigé
        pipeline = [
            {
                "$match": {
                    "toxicity_score": {"$gt": 0.5},  # Seuil de toxicité
                    "article_title": {"$exists": True}  # Vérifie que le titre existe
                }
            },
            {
                "$group": {
                    "_id": "$article_title",
                    "toxic_comment_count": {"$sum": 1},
                    "avg_toxicity": {"$avg": "$toxicity_score"}
                }
            },
            {"$sort": {"toxic_comment_count": -1}},
            {"$limit": 5}
        ]

        results = list(db_connection["toxic_comments"].aggregate(pipeline))
        
        if not results:
            print("Aucun résultat après agrégation")
            return None

        df = pd.DataFrame(results)
        df.rename(columns={"_id": "article_title"}, inplace=True)
        
        print(f"Articles trouvés avec commentaires toxiques: {len(df)}")
        print(df)

        # Insertion du KPI
        insert_kpi(
            db_connection,
            kpi_name="Top Articles by Toxic Comments",
            description="Top 5 des articles avec le plus de commentaires toxiques (score > 0.5)",
            df=df,
            value_columns=["article_title", "toxic_comment_count", "avg_toxicity"]
        )
        
        return df

    except Exception as e:
        print(f" Erreur dans top_articles_by_toxic_comments: {str(e)}")
        return None
    
def compute_monthly_toxic_image_trend(db):
    toxic_images = db.toxic_images.find({})
    posts = db.posts
    monthly_counter = Counter()

    for image in toxic_images:
        post_id = image.get("post_id")
        post = posts.find_one({"post_id": post_id})
        
        if post:
            date_str = post.get("date")
            date = parse_date(date_str)
            if date:
                year_month = date.strftime("%Y-%m")
                monthly_counter[year_month] += 1
            else:
                print(f"[!] Date invalide : {date_str}")

    df = pd.DataFrame([
        {"month": month, "toxic_image_count": count}
        for month, count in monthly_counter.items()
    ])

    return df[["month", "toxic_image_count"]]

def compute_top_toxic_image_authors(db, top_n=10):
    from collections import Counter
    import pandas as pd

    toxic_images = db.toxic_images.find({})
    posts = db.posts
    author_counter = Counter()

    for image in toxic_images:
        post_id = image.get("post_id")
        post = posts.find_one({"post_id": post_id})
        
        if post:
            author = post.get("author", "Inconnu")
            author_counter[author] += 1

    top_authors = author_counter.most_common(top_n)

    df = pd.DataFrame([
        {"author": author, "toxic_image_count": count}
        for author, count in top_authors
    ])

    return df[["author", "toxic_image_count"]]


def compute_kpis_for_both_databases():
    try:
        # Connexion aux bases
        db_sudouest = connect("sudOuest")
        db_lefigaro = connect("leFigaro")

        # Traitement pour SudOuest
        print("\n=== Traitement SudOuest ===")
        process_articles_and_comments(db_sudouest)

        # Traitement pour Le Figaro
        print("\n=== Traitement Le Figaro ===")
        process_articles_and_comments(db_lefigaro)

        print("\n✅ Tous les KPIs ont été traités")
        return True

    except Exception as e:
        print(f"\n❌ Erreur critique: {str(e)}")
        return False

def process_articles_and_comments(db):
    """Traite à la fois les articles et commentaires pour une base donnée"""
    # Traitement des articles
    articles = list(db["toxic_articles"].find())
    if articles:
        print("Traitement des articles...")
        process_kpis_for_db(db, articles)
    else:
        print(" Aucun article trouvé")
    
    # Traitement des commentaires avec vérification améliorée
    if db["toxic_comments"].count_documents({"toxicity_score": {"$gt": 0.5}}) > 0:
        print("Traitement des commentaires toxiques...")
        top_articles_by_toxic_comments(db)
    else:
        print(" Aucun commentaire suffisamment toxique trouvé (score > 0.5)")

def process_kpis_for_db(db_connection, articles):
    """Traite tous les KPIs pour une base de données spécifique"""
    try:
        # KPI 1: Top des articles toxiques
        df_scores = compute_toxicity_average_score(articles)
        if df_scores is not None:
            insert_kpi(db_connection, "Top Toxic Articles", 
                      "Liste des articles les plus toxiques", 
                      df_scores, ["title", "global_score"])

        # KPI 2: Auteurs avec le plus d'articles
        author_kpi = toxicity_by_author(articles)
        if author_kpi is not None:
            top_authors = author_kpi.sort_values("num_articles", ascending=False).head(5)
            insert_kpi(db_connection, "Top Authors by Article Count",
                      "Top 5 auteurs par nombre d'articles",
                      top_authors, ["author", "num_articles"])

        # KPI 3: Labels de toxicité dominants
        toxicity_freq = toxicity_label_by_frequency_kpi(articles)
        if toxicity_freq is not None:
            insert_kpi(db_connection, "Most Dominant Labels",
                      "Types de toxicité les plus fréquents",
                      toxicity_freq, ["Toxicity Type", "Count"])

        # KPI 4: Articles toxiques par mois
        toxic_by_month = toxic_articles_by_date(articles)
        if toxic_by_month is not None:
            insert_kpi(db_connection, "Toxic Articles by Month",
                      "Nombre d'articles toxiques par mois",
                      toxic_by_month, ["year_month", "toxic_article_count"])
            
        #  KPI 5, 6, 7: Images toxiques
        toxic_articles_kpi, img_pct_kpi, article_pct_kpi = compute_image_toxicity_kpis(articles)

        # KPI 5 : Liste des articles avec images toxiques
        if toxic_articles_kpi:
            insert_kpi(db_connection,
                       "Top Toxic Image Articles",
                       "Articles contenant au moins une image toxique",
                       pd.DataFrame(toxic_articles_kpi),
                       ["post_id", "title", "toxic_image_count"])

        # KPI 6 : Pourcentage d’images toxiques
        insert_kpi(db_connection,
                   "Toxic Image Percentage",
                   "Pourcentage d’images toxiques parmi toutes les images d’articles",
                   pd.DataFrame([img_pct_kpi]),
                   ["total_images", "total_toxic_images", "percentage"])

        # KPI 7 : Pourcentage d’articles contenant des images toxiques
        insert_kpi(db_connection,
                   "Articles Containing Toxic Images Percentage",
                   "Pourcentage d’articles contenant au moins une image toxique",
                   pd.DataFrame([article_pct_kpi]),
                   ["total_articles", "articles_with_toxic_images", "percentage"])
        
        # KPI 8 : Auteurs avec le plus d’images toxiques
        top_toxic_image_authors = compute_top_toxic_image_authors(db_connection)
        if top_toxic_image_authors is not None:
            insert_kpi(db_connection,
                       "Top Toxic Image Authors",
                       "Auteurs avec le plus d’images toxiques",
                       top_toxic_image_authors,
                       ["author", "toxic_image_count"])

        # KPI 9 : Evolution mensuelle des images toxiques
        df_monthly = compute_monthly_toxic_image_trend(db_connection)
        insert_kpi(db_connection, "Évolution mensuelle des images toxiques",
           "Nombre d’images toxiques détectées par mois",
           df_monthly, ["month", "toxic_image_count"])


    except Exception as e:
        print(f" Erreur lors du traitement des KPIs: {str(e)}")

# Appeler la fonction pour calculer et insérer les KPIs dans les deux bases
compute_kpis_for_both_databases()





