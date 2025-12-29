import logging
import sys
import os

# Ajouter le répertoire parent au chemin Python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sudOuest_driver.drivers import SudOuestDriver
from leFigaro_driver.drivers import leFigaroDriver
from pymongo import MongoClient
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)
# Initialisation du driver et de MongoDB
driver = SudOuestDriver()
# client = MongoClient('mongodb://localhost:27017/') #connexion avec mongo en locale
# mongo_uri = os.getenv('MONGO_URI', 'mongodb://mongo:27017/')
# client = MongoClient(mongo_uri)
# from dotenv import load_dotenv

# # Charger les variables d'environnement
# load_dotenv()

# # Lire la variable MODE
# mode = os.getenv('MODE', 'dev')  # 'dev' par défaut si la variable n'existe pas

# # Choisir l'URL en fonction du mode
# if mode == 'prod':
#     client = MongoClient('mongodb://mongo:27017/')
# else:
#     client = MongoClient('mongodb://localhost:27017/')
client = MongoClient('mongodb://localhost:27017/')
db = client['sudOuest']
collection=db['posts']

logging.info("Démarrage de l'extraction...")

# Collecte des publications
publications = []
keywords = [
    # Mots initiaux
    "violence", "abus", "harcelement", "racisme", "agression",
    "Méchanceté", "Hostilité", "Insulte", "haine", "toxicité",
    "Maltraitance", "mépris", "Sadisme", "Barbarie",
    "Cyberharcèlement", "viol", "férocité", "sauvagerie", "vengeance",

    # Violence et agression
    "brutalité", "coups", "meurtre", "homicide", "attaque",
    "intimidation", "destruction", "massacre", "tortures",

    # Haine et discrimination
    "xénophobie", "homophobie", "antisémitisme", "sexisme", "intolérance",
    "stigmatisation", "ostracisme", "fanatisme",

    # Insultes et langage toxique
    "injures", "obscénités", "propos haineux", "diffamation", "calomnie",
    "moquerie", "humiliation", "propos offensants",

    # Souffrance et peur
    "terreur", "traumatisme", "angoisse", "panique", "détresse", "persécution",

    # Cyberviolence
    "menaces", "doxing", "troll", "spam haineux", "chantage", "manipulation", "harcèlement sexuel"
]

nb_publications = 10
since = "2025-03-01 00:00"
len=0
total_inserted = 0
total_duplicates = 0
# Appelez la méthode avec les paramètres
for article in driver.get_publications_from_search(keywords=keywords, nb_publications=nb_publications, since=since):
        publications.append(article)
        # Vérifie si un article avec la même URL est déjà en base
        if not collection.find_one({"url": article["url"]}):
            collection.insert_one(article)
            logging.info(f"[OK] Article inséré : {article['title']}")
            total_inserted += 1
        else:
            logging.warning(f"[SKIP] Doublon détecté : {article['title']}")
            total_duplicates += 1


# Résumé global
logging.info("\n======  RÉSUMÉ GLOBAL pour sudOuest ======")
logging.info(f"Total insérés      : {total_inserted}")
logging.info(f"Total doublons     : {total_duplicates}")


driver = leFigaroDriver()
db = client['leFigaro']
collection = db['posts']  # nom de la collection
publications = []


date_min = "01-03-2025"
# Compteurs globaux
total_inserted = 0
total_duplicates = 0
for keyword in keywords:
    print(f"\n[TEST] Recherche de 10 articles pour le mot-clé : '{keyword}'")

    search_url = f"https://recherche.lefigaro.fr/recherche/{keyword}/?datemin={date_min}&datemax="
    inserted = 0
    duplicates = 0

    for article in driver.fetch_and_yield_articles(search_url, nb_publications=10, since=since):

        article["mot_cle"] = keyword  # pour garder trace du mot-clé
        publications.append(article)
        # Vérifie si un article avec la même URL est déjà en base
        if not collection.find_one({"url": article["url"]}):
            collection.insert_one(article)
            logging.info(f"[OK] Article inséré : {article['title']}")
            inserted += 1
        else:
            logging.warning(f"[SKIP] Doublon détecté : {article['title']}")
            duplicates += 1

    total_inserted += inserted
    total_duplicates += duplicates

# print(f"\n[TEST] Extraction terminée. {len(publications)} articles collectés.")
# Résumé pour ce mot-clé
    logging.info(f"\n Résumé pour '{keyword}': {inserted} inséré(s), {duplicates} doublon(s)")
    total_inserted += inserted
    total_duplicates += duplicates

# Résumé global
logging.info("\n======  RÉSUMÉ GLOBAL pour le figaro ======")
logging.info(f"Total insérés      : {total_inserted}")
logging.info(f"Total doublons     : {total_duplicates}")



