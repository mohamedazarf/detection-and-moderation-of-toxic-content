import logging
from requests import RequestException
from requests_html import HTMLSession
from .configs.defaults import BASE_URL, DEFAULT_REQUESTS_TIMEOUT
from .mixins.Publication_mixin import PublicationMixin
from typing import Optional, Dict, Any
import os
# Créer un logger spécifique à ce module
logger = logging.getLogger(__name__)

def setup_logging() -> None:
    """Configure le logging pour l'application."""
    base_dir = os.path.dirname(__file__)
    log_dir = os.path.join(base_dir, 'logs')
    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(log_dir, 'scraper.log')
    # Crée un gestionnaire de flux pour afficher dans la console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Crée un gestionnaire de fichier pour enregistrer dans un fichier
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.INFO)
    
    # Définir le format du message de log
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # Ajouter les gestionnaires au logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.setLevel(logging.INFO)  # Définir le niveau de log pour le logger

    logger.info("Logging configuré.")

setup_logging()

class SudOuestDriver(PublicationMixin):
    """Classe pour gérer le scraping des publications du site SudOuest."""

    default_headers = {
        'Accept-Language': 'fr-FR,fr;q=0.9',
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
    }

    def __init__(self, session: Optional[HTMLSession] = None, requests_kwargs: Optional[Dict[str, Any]] = None, **kwargs: Any) -> None:
        if session is None:
            session = HTMLSession()
            session.headers.update(self.default_headers)

        if requests_kwargs is None:
            requests_kwargs = {}

        self.base_url = BASE_URL
        self.session = session
        self.requests_kwargs = requests_kwargs
        self.request_count = 0
        self.requests_kwargs['timeout'] = kwargs.pop('timeout', DEFAULT_REQUESTS_TIMEOUT)

    def set_user_agent(self, user_agent: str) -> None:
        """Définit un user-agent personnalisé."""
        self.session.headers["User-Agent"] = user_agent

    def close(self) -> None:
        """Ferme la session HTML."""
        self.session.close()

    def get(self, url: str, **kwargs: Any) -> Any:
        """Effectue une requête GET avec gestion des erreurs."""
        try:
            self.request_count += 1
            response = self.session.get(url=url, **self.requests_kwargs, **kwargs)
            response.html.html = response.html.html.replace('<!--', '').replace('-->', '')
            response.raise_for_status()
            logging.info(f"Requête vers {url} effectuée. Statut de la requête: {response.status_code}")
            return response
        except RequestException as e:
            logging.exception(f"Erreur lors de la requête vers {url}: {str(e)}")
            raise