import requests
from pymongo import MongoClient

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["leFigaro"]  # ou "sudOuest"
collection = db["posts"]

# Récupération des commentaires non analysés
docs = collection.find({"comments_full": {"$exists": True, "$ne": []}})

# Fonction de prédiction via l'API FastAPI
def detect_phishing_emotionnel(text):
    try:
        response = requests.post("http://localhost:8000/predict", data={"text": text})
        if response.status_code == 200:
            result = response.json()
            return result["label"] == "Phishing émotionnel", float(result["value"])
        else:
            print(f"❌ Erreur API phishing : {response.status_code}")
            return False, 0.0
    except Exception as e:
        print(f"❌ Exception appel API phishing : {e}")
        return False, 0.0

# Traitement des commentaires
for doc in docs:
    article_id = doc["_id"]
    article_title = doc.get("title", "Titre inconnu")
    comments = doc.get("comments_full", [])
    
    print(f"\n📄 Article : {article_title} ({len(comments)} commentaires)")
    
    for comment in comments:
        if not comment.strip():
            continue
        
        is_phishing, score = detect_phishing_emotionnel(comment)
        if is_phishing:
            print(f"⚠️ Commentaire suspect : \"{comment}\" (score = {score:.2f})")

print("\n✅ Fin de l’analyse sans insertion.")
