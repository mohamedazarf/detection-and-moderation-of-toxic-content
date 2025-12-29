import time
import nltk
from detoxify import Detoxify
from nltk.tokenize import sent_tokenize
from pymongo.errors import BulkWriteError
from pymongo import MongoClient
import os
from pymongo import MongoClient
from PIL import Image
import requests
from io import BytesIO
from transformers import pipeline
import os
# from dotenv import load_dotenv
# load_dotenv()

# # Lire la variable MODE
# mode = os.getenv('MODE', 'dev')  # 'dev' par défaut si la variable n'existe pas
# print(" Test d'import Detoxify...")
# if mode == 'prod':
#     client = MongoClient('mongodb://mongo:27017/')
# else:
#     client = MongoClient('mongodb://localhost:27017/')
client = MongoClient('mongodb://mongo:27017/')
model = Detoxify("multilingual")
print(" Detoxify chargé")
print(" Test d'import Detoxify...")
model = Detoxify("multilingual")
print(" Detoxify chargé")

print(" Test d'import image classifier...")
classifier = pipeline("image-classification", model="Falconsai/nsfw_image_detection")
print(" Classifier chargé")


def connect(database_name):
    # client = MongoClient('mongodb://localhost:27017/')  # Pour exécution locale
    db = client[database_name]
    return db


# Charger le modèle Detoxify (multilingue)
def analyze_articles(database_name):
    print(f"Début de `analyze_articles` pour {database_name}")
    # Connexion à la base de données MongoDB
    db = connect(database_name=database_name)
    collection = db["posts"]
    toxic_collection = db["toxic_articles"]
    toxic_comments_collection = db["toxic_comments"]

    # Démarrer le chronomètre
    start_time = time.time()

    # Paramètres d'optimisation
    batch_size = 10
    batch = []
    analyzed_count = 0
    stored_count = 0

    # Récupérer uniquement les articles non analysés
    articles = collection.find({"analyzed": {"$ne": True}})
    for article in articles:
        analyzed_count += 1  # Compter le nombre d'articles analysés

        if "content" in article and "title" in article:
            sentences = sent_tokenize(article["content"])
            toxic_sentences = []

            for sentence in sentences:
                toxicity_scores = model.predict(sentence)  # Prédiction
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
                stored_count += 1  # Incrémenter le nombre d'articles stockés

                

            # Insérer par lot (batch) avec upsert
            if len(batch) >= batch_size:
                for labeled_article in batch:
                    try:
                        toxic_collection.update_one(
                            {"id": labeled_article["id"]},  # Chercher par l'ID
                            {"$set": labeled_article},  # Mettre à jour
                            upsert=True  # Créer un document s'il n'existe pas
                        )
                    except BulkWriteError as e:
                        print(f"Erreur d'insertion des documents : {e}")
                batch.clear()

        if "comments_full" in article and article["comments_full"]:
                    for comment in article["comments_full"]:
                        comment_toxicity = model.predict(comment)
                        print(f"Comment: {comment} => Toxicity prediction: {comment_toxicity}")
                        if "toxicity" in comment_toxicity:
                            print(f"Toxicity: {float(comment_toxicity['toxicity'])}")
                        else:
                            print(f"No toxicity score found for comment: {comment}")

                        if comment_toxicity['toxicity'] > 0.5:  # Si le commentaire est toxique
                            toxic_comment = {
                                "article_id": article["_id"],  # ID de l'article
                                "article_title": article["title"],  # Titre de l'article
                                "toxic_comment": comment,  # Commentaire toxique
                                "toxicity_score": float(comment_toxicity['toxicity'])  # Score de toxicité
                            }
                            toxic_comments_collection.insert_one(toxic_comment)  # Insérer dans la collection toxic_comments
                            print(f"Commentaire toxique trouvé: {comment}")

    # Insérer le dernier lot restant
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

    # Marquer TOUS les articles analysés comme traités
    if analyzed_count > 0:
        collection.update_many({"analyzed": {"$ne": True}}, {"$set": {"analyzed": True}})

    # Temps total d'exécution
    processing_time = time.time() - start_time
    

    # Affichage des résultats
    print(f"resultat d'analyse pour {database_name}")
    print(f"{analyzed_count} article(s) analysé(s), {stored_count} stocké(s) dans MongoDB.")
    print(f"Temps total d'exécution : {processing_time:.4f} secondes")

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



