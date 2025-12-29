from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["leFigaro"]  # ou "sudOuest"

source_col = db["toxic_comments_Or_phishing"]
target_col = db["toxic_comments"]

# Filtrer les commentaires avec phishing_label = True et phishing_score >= 0.9
query = {
    "phishing_label": True,
    "phishing_score": {"$gte": 0.9}
}

# Parcourir les commentaires concernés
for doc in source_col.find(query):
    article_id = doc["article_id"]
    toxic_comment = doc["toxic_comment"]
    
    # Chercher dans la collection cible
    existing = target_col.find_one({
        "article_id": article_id,
        "toxic_comment": toxic_comment
    })

    if existing:
        # Mise à jour si déjà présent
        target_col.update_one(
            {"_id": existing["_id"]},
            {"$set": {
                "phishing_label": doc["phishing_label"],
                "phishing_score": doc["phishing_score"]
            }}
        )
    else:
        # Insertion si non présent
        new_doc = {
            "article_id": doc["article_id"],
            "article_title": doc["article_title"],
            "toxic_comment": doc["toxic_comment"],
            "toxicity_score": doc["toxicity_score"],
            "phishing_label": doc["phishing_label"],
            "phishing_score": doc["phishing_score"]
        }
        target_col.insert_one(new_doc)

print("Synchronisation terminée.")




# from pymongo import MongoClient

# # Connexion MongoDB
# client = MongoClient("mongodb://localhost:27017")
# db = client["leFigaro"]  # ou "sudOuest" selon ta base
# collection = db["toxic_comments_Or_phishing"]

# # Filtrer les documents avec phishing_score >= 0.9
# query = {"phishing_score": {"$gte": 0.9}}

# # Extraire les IDs d'article uniques
# article_ids = collection.distinct("article_id", query)

# # Afficher le résultat
# print(f"📊 Nombre d'articles avec au moins un commentaire phishing_score ≥ 0.9 : {len(article_ids)}")

