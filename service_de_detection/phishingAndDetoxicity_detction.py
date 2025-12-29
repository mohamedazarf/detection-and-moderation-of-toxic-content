import time
import nltk
from detoxify import Detoxify
from nltk.tokenize import sent_tokenize
from pymongo.errors import BulkWriteError
from pymongo import MongoClient
import os
import requests  # pour appel API phishing
from transformers import pipeline  # toujours importé mais pas utilisé ici
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Lire la variable MODE
mode = os.getenv('MODE', 'dev')  # 'dev' par défaut si la variable n'existe pas
print(" Test d'import Detoxify...")
if mode == 'prod':
    client = MongoClient('mongodb://mongo:27017/')
else:
    client = MongoClient('mongodb://localhost:27017/')
model = Detoxify("multilingual")
print(" Detoxify chargé")

def connect(database_name):
    # client = MongoClient('mongodb://localhost:27017/')
    db = client[database_name]
    return db

# Nouvelle fonction : appel à l’API de phishing émotionnel
def detect_phishing_emotionnel(text):
    try:
        response = requests.post("http://localhost:8000/predict", data={"text": text})
        if response.status_code == 200:
            result = response.json()
            return result["label"] == "Phishing émotionnel", float(result["value"])
        else:
            print(f"Erreur API phishing : {response.status_code}")
            return False, 0.0
    except Exception as e:
        print(f"Exception appel API phishing : {e}")
        return False, 0.0

def analyze_articles(database_name):
    print(f"Début de `analyze_articles` pour {database_name}")
    db = connect(database_name=database_name)
    collection = db["posts"]
    toxic_collection = db["toxic_articles"]
    # toxic_comments_collection = db["toxic_comments"]
    toxic_comments_collection = db["toxic_comments_Or_phishing"]
    start_time = time.time()
    batch_size = 10
    batch = []
    analyzed_count = 0
    stored_count = 0
    stored_comments_count = 0
    articles = collection.find({"analyzed": {"$ne": True}})
    for article in articles:
        analyzed_count += 1

        if "content" in article and "title" in article:
            sentences = sent_tokenize(article["content"])
            toxic_sentences = []

            for sentence in sentences:
                toxicity_scores = model.predict(sentence)
                detected_toxicity = {k: float(v) for k, v in toxicity_scores.items() if v > 0.5}

                if detected_toxicity:
                    toxic_sentences.append({"sentence": sentence, "scores": detected_toxicity})

            if toxic_sentences:
                labeled_article = {
                    "title": article["title"],
                    "id": article.get("_id"),
                    "author": article.get("author", "Inconnu"),
                    "date": article.get("date", "Date inconnue"),
                    "toxic_sentences": toxic_sentences,
                    "analyzed": True
                }
                batch.append(labeled_article)
                stored_count += 1

            if len(batch) >= batch_size:
                for labeled_article in batch:
                    try:
                        toxic_collection.update_one(
                            {"id": labeled_article["id"]},
                            {"$set": labeled_article},
                            upsert=True
                        )
                    except BulkWriteError as e:
                        print(f"Erreur d'insertion des documents : {e}")
                batch.clear()

        # Partie modifiée : analyse des commentaires
        if "comments_full" in article and article["comments_full"]:
            for comment in article["comments_full"]:
                comment_toxicity = model.predict(comment)
                phishing_label, phishing_score = detect_phishing_emotionnel(comment)

                doc = {
                    "article_id": article["_id"],
                    "article_title": article["title"],
                    "toxic_comment": comment,
                    "toxicity_score": float(comment_toxicity.get("toxicity", 0.0)),
                    "phishing_label": phishing_label,
                    "phishing_score": phishing_score
                }

                # N'insère que si toxicité > 0.5 ou phishing détecté
                if doc["toxicity_score"] > 0.5 or phishing_label:
                    stored_comments_count += 1
                    toxic_comments_collection.insert_one(doc)
                    print(f" Commentaire analysé : {comment[:60]}...")
                    if doc["toxicity_score"] > 0.5:
                        print(f"   → Toxicité : {doc['toxicity_score']}")
                    if phishing_label:
                        print(f"   → Phishing émotionnel détecté : score {phishing_score}")

    # Insertion finale des articles
    if batch:
        for labeled_article in batch:
            try:
                toxic_collection.update_one(
                    {"id": labeled_article["id"]},
                    {"$set": labeled_article},
                    upsert=True
                )
            except BulkWriteError as e:
                print(f"Erreur d'insertion des documents : {e}")
        batch.clear()

    # Marquage des articles comme analysés
    if analyzed_count > 0:
        collection.update_many({"analyzed": {"$ne": True}}, {"$set": {"analyzed": True}})

    processing_time = time.time() - start_time
    print(f"\nRésultat analyse {database_name}")
    print(f"{analyzed_count} article(s) analysé(s), {stored_count} stocké(s) dans MongoDB.")
    print(f"{stored_comments_count} commentaire(s) stocké(s) dans MongoDB.")
    print(f"Temps total : {processing_time:.2f} s")

print(" Appel de analyze_articles pour sudOuest")
try:
    analyze_articles("sudOuest")
except Exception as e:
    print(f" Erreur dans analyze_articles sudOuest : {e}")

print(" Appel de analyze_articles pour leFigaro")
try:
    analyze_articles("leFigaro")
except Exception as e:
    print(f" Erreur dans analyze_articles leFigaro : {e}")
