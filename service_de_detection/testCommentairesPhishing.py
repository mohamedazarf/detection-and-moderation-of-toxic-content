import requests 
from pymongo import MongoClient
import os

# Configuration
MONGO_URI = os.getenv("MONGO_URI_local", "mongodb://localhost:27017/")
DATABASE_NAME = "leFigaro"
COLLECTION_NAME = "posts"
FASTAPI_URL = "http://localhost:8000"  # change si ton FastAPI tourne ailleurs
USE_BATCH = True  # True = /predict/multiple, False = /predict

# Connexion à MongoDB
client = MongoClient(MONGO_URI)
db = client[DATABASE_NAME]
collection = db[COLLECTION_NAME]

# Récupérer les articles avec commentaires
articles = collection.find({
    "comments_full": {"$exists": True, "$ne": []}
})

all_results = []
phishing_count = 0  # compteur phishing émotionnel

if USE_BATCH:
    batch_size = 10
    comments_batch = []
    comment_refs = []  # Pour relier article+commentaire

    for article in articles:
        article_id = article.get("_id")
        title = article.get("title", "")
        for comment in article["comments_full"]:
            comments_batch.append(comment)
            comment_refs.append((str(article_id), title, comment))
            
            if len(comments_batch) >= batch_size:
                response = requests.post(f"{FASTAPI_URL}/predict/multiple", json={"texts": comments_batch})
                if response.status_code == 200:
                    results = response.json()
                    for (article_id, title, comment), prediction in zip(comment_refs, results):
                        label = prediction["label"]
                        score = prediction["value"]
                        print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {label} (score={score:.2f})")
                        all_results.append({
                            "article_id": article_id,
                            "title": title,
                            "comment": comment,
                            "label": label,
                            "score": score
                        })
                        if label == "Phishing émotionnel":
                            phishing_count += 1
                else:
                    print(f"Erreur API: {response.status_code}, {response.text}")

                comments_batch = []
                comment_refs = []

    # Traiter le dernier batch
    if comments_batch:
        response = requests.post(f"{FASTAPI_URL}/predict/multiple", json={"texts": comments_batch})
        if response.status_code == 200:
            results = response.json()
            for (article_id, title, comment), prediction in zip(comment_refs, results):
                label = prediction["label"]
                score = prediction["value"]
                print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {label} (score={score:.2f})")
                all_results.append({
                    "article_id": article_id,
                    "title": title,
                    "comment": comment,
                    "label": label,
                    "score": score
                })
                if label == "Phishing émotionnel":
                    phishing_count += 1
        else:
            print(f"Erreur API (dernier batch): {response.status_code}, {response.text}")

else:
    # Mode simple, un commentaire à la fois
    for article in articles:
        article_id = article.get("_id")
        title = article.get("title", "")
        for comment in article["comments_full"]:
            response = requests.post(f"{FASTAPI_URL}/predict", json={"text": comment})
            if response.status_code == 200:
                prediction = response.json()
                label = prediction["label"]
                score = prediction["value"]
                print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {label} (score={score:.2f})")
                all_results.append({
                    "article_id": str(article_id),
                    "title": title,
                    "comment": comment,
                    "label": label,
                    "score": score
                })
                if label == "Phishing émotionnel":
                    phishing_count += 1
            else:
                print(f"Erreur API pour le commentaire: {response.status_code}, {response.text}")

print(f"\nNombre total de commentaires phishing émotionnel détectés : {phishing_count}")







# import requests 
# from pymongo import MongoClient
# import os

# # Configuration
# MONGO_URI = os.getenv("MONGO_URI_local", "mongodb://localhost:27017/")
# DATABASE_NAME = "leFigaro"
# COLLECTION_NAME = "posts"
# FASTAPI_URL = "http://localhost:8000"  # change si ton FastAPI tourne ailleurs
# USE_BATCH = True  # True = /predict/multiple, False = /predict

# # Connexion à MongoDB
# client = MongoClient(MONGO_URI)
# db = client[DATABASE_NAME]
# collection = db[COLLECTION_NAME]

# # Récupérer les commentaires
# articles = collection.find({
#     "comments_full": {"$exists": True, "$ne": []}
# })

# all_results = []
# phishing_emotionnel_count = 0  # Nouveau compteur

# if USE_BATCH:
#     # Mode batch (par 10 commentaires)
#     batch_size = 10
#     comments_batch = []
#     comment_refs = []  # Pour relier à l'article et le commentaire

#     for article in articles:
#         article_id = article.get("_id")
#         title = article.get("title", "")
#         for comment in article["comments_full"]:
#             comments_batch.append(comment)
#             comment_refs.append((str(article_id), title, comment))
            
#             if len(comments_batch) >= batch_size:
#                 response = requests.post(f"{FASTAPI_URL}/predict/multiple", json={"texts": comments_batch})
#                 if response.status_code == 200:
#                     results = response.json()["predictions"]
#                     for (article_id, title, comment), prediction in zip(comment_refs, results):
#                         label = prediction["prediction"]
#                         score = prediction["score"]
#                         print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {label} (score={score:.2f})")
                        
#                         if label == "phishing_emotionnel":
#                             phishing_emotionnel_count += 1

#                         all_results.append({
#                             "article_id": article_id,
#                             "title": title,
#                             "comment": comment,
#                             "label": label,
#                             "score": score
#                         })
#                 else:
#                     print(f"❌ Erreur API: {response.status_code}, {response.text}")

#                 comments_batch = []
#                 comment_refs = []

#     # Dernier batch
#     if comments_batch:
#         response = requests.post(f"{FASTAPI_URL}/predict/multiple", json={"texts": comments_batch})
#         if response.status_code == 200:
#             results = response.json()["predictions"]
#             for (article_id, title, comment), prediction in zip(comment_refs, results):
#                 label = prediction["prediction"]
#                 score = prediction["score"]
#                 print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {label} (score={score:.2f})")
                
#                 if label == "phishing_emotionnel":
#                     phishing_emotionnel_count += 1

#                 all_results.append({
#                     "article_id": article_id,
#                     "title": title,
#                     "comment": comment,
#                     "label": label,
#                     "score": score
#                 })
#         else:
#             print(f"❌ Erreur API (dernier batch): {response.status_code}, {response.text}")

# else:
#     # Mode simple, un commentaire à la fois
#     for article in articles:
#         article_id = article.get("_id")
#         title = article.get("title", "")
#         for comment in article["comments_full"]:
#             response = requests.post(f"{FASTAPI_URL}/predict", data={"text": comment})
#             if response.status_code == 200:
#                 prediction = response.json()
#                 label = prediction["label"]
#                 score = prediction["value"]
#                 print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {label} (score={score:.2f})")

#                 if label == "phishing_emotionnel":
#                     phishing_emotionnel_count += 1

#                 all_results.append({
#                     "article_id": str(article_id),
#                     "title": title,
#                     "comment": comment,
#                     "label": label,
#                     "score": score
#                 })
#             else:
#                 print(f"❌ Erreur API pour le commentaire: {response.status_code}, {response.text}")

# # Affichage du total à la fin
# print("\n🔍 Total de commentaires détectés comme phishing émotionnel :", phishing_emotionnel_count)














# import requests
# from pymongo import MongoClient
# import os

# # Configuration
# MONGO_URI = os.getenv("MONGO_URI_local", "mongodb://localhost:27017/")
# DATABASE_NAME = "leFigaro"
# COLLECTION_NAME = "posts"
# FASTAPI_URL = "http://localhost:8000"  # change si ton FastAPI tourne ailleurs
# USE_BATCH = True  # True = /predict/multiple, False = /predict

# # Connexion à MongoDB
# client = MongoClient(MONGO_URI)
# db = client[DATABASE_NAME]
# collection = db[COLLECTION_NAME]

# # Récupérer les commentaires
# articles = collection.find({
#     "comments_full": {"$exists": True, "$ne": []}
# })

# all_results = []

# if USE_BATCH:
#     # Mode batch (par 10 commentaires)
#     batch_size = 10
#     comments_batch = []
#     comment_refs = []  # Pour relier à l'article et le commentaire

#     for article in articles:
#         article_id = article.get("_id")
#         title = article.get("title", "")
#         for comment in article["comments_full"]:
#             comments_batch.append(comment)
#             comment_refs.append((str(article_id), title, comment))
            
#             # Quand batch est plein, envoyer la requête
#             if len(comments_batch) >= batch_size:
#                 response = requests.post(f"{FASTAPI_URL}/predict/multiple", json={"texts": comments_batch})
#                 if response.status_code == 200:
#                     results = response.json()
#                     for (article_id, title, comment), prediction in zip(comment_refs, results):
#                         print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {prediction['label']} (score={prediction['value']:.2f})")
#                         all_results.append({
#                             "article_id": article_id,
#                             "title": title,
#                             "comment": comment,
#                             "label": prediction["label"],
#                             "score": prediction["value"]
#                         })
#                 else:
#                     print(f" Erreur API: {response.status_code}, {response.text}")

#                 comments_batch = []
#                 comment_refs = []

#     # Dernier batch
#     if comments_batch:
#         response = requests.post(f"{FASTAPI_URL}/predict/multiple", json={"texts": comments_batch})
#         if response.status_code == 200:
#             results = response.json()
#             for (article_id, title, comment), prediction in zip(comment_refs, results):
#                 print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {prediction['label']} (score={prediction['value']:.2f})")
#                 all_results.append({
#                     "article_id": article_id,
#                     "title": title,
#                     "comment": comment,
#                     "label": prediction["label"],
#                     "score": prediction["value"]
#                 })
#         else:
#             print(f" Erreur API (dernier batch): {response.status_code}, {response.text}")

# else:
#     # Mode simple, un commentaire à la fois
#     for article in articles:
#         article_id = article.get("_id")
#         title = article.get("title", "")
#         for comment in article["comments_full"]:
#             response = requests.post(f"{FASTAPI_URL}/predict", data={"text": comment})
#             if response.status_code == 200:
#                 prediction = response.json()
#                 print(f"[{title}] ➤ Commentaire: \"{comment[:60]}...\" ➜ Label: {prediction['label']} (score={prediction['value']:.2f})")
#                 all_results.append({
#                     "article_id": str(article_id),
#                     "title": title,
#                     "comment": comment,
#                     "label": prediction["label"],
#                     "score": prediction["value"]
#                 })
#             else:
#                 print(f" Erreur API pour le commentaire: {response.status_code}, {response.text}")


