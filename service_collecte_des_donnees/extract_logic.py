import logging
import sys
import os

# Ajouter le répertoire parent au chemin Python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from leFigaro_driver.drivers import leFigaroDriver
from sudOuest_driver.drivers import SudOuestDriver
from pymongo import MongoClient
import logging
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Lire la variable MODE
mode = os.getenv('MODE', 'dev')  # 'dev' par défaut si la variable n'existe pas
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
def extract_articles(keywords: list[str]) -> dict:

    results = {"sudOuest": {"inserted": 0, "duplicates": 0},
               "leFigaro": {"inserted": 0, "duplicates": 0}}

    # MongoDB
    # client = MongoClient('mongodb://localhost:27017/')


    # Choisir l'URL en fonction du mode
    if mode == 'prod':
        client = MongoClient('mongodb://mongo:27017/')
    else:
        client = MongoClient('mongodb://localhost:27017/')

    #### SUD OUEST ####
    driver = SudOuestDriver()
    db = client['sudOuest']
    collection = db['posts']
    since = "2025-03-01 00:00"

    for article in driver.get_publications_from_search(keywords=keywords, nb_publications=10, since=since):
        if not collection.find_one({"url": article["url"]}):
            collection.insert_one(article)
            results["sudOuest"]["inserted"] += 1
        else:
            results["sudOuest"]["duplicates"] += 1

    ### LE FIGARO ####
    driver = leFigaroDriver()
    db = client['leFigaro']
    collection = db['posts']
    date_min = "01-03-2025"

    for keyword in keywords:
        search_url = f"https://recherche.lefigaro.fr/recherche/{keyword}/?datemin={date_min}&datemax="
        for article in driver.fetch_and_yield_articles(search_url, nb_publications=10, since=since):
            article["mot_cle"] = keyword
            if not collection.find_one({"url": article["url"]}):
                collection.insert_one(article)
                results["leFigaro"]["inserted"] += 1
            else:
                results["leFigaro"]["duplicates"] += 1

    return results
