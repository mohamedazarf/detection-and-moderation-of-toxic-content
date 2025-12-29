FROM python:3.10-slim

WORKDIR /app

# Installer les dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code
COPY detoxicity_detection.py .

# Pas besoin de télécharger les modèles ici — ils seront déjà présents dans le volume partagé
# Donc on enlève les lignes comme celles-ci :
# RUN python -c "from detoxify import Detoxify; Detoxify('multilingual')"
# RUN python -c "from transformers import pipeline; pipeline('image-classification', model='Falconsai/nsfw_image_detection')"

# Spécifie le chemin de cache des modèles (sera monté comme volume)
ENV TRANSFORMERS_CACHE=/app/detoxify_cache
ENV HF_HOME=/app/detoxify_cache

CMD ["python", "detoxicity_detection.py"]


# FROM python:3.10-slim

# WORKDIR /app

# # Définir le cache pour detoxify avant l'installation
# ENV DETOXIFY_CACHE=/app/detoxify_cache
# ENV TRANSFORMERS_CACHE=/app/hf_cache
# RUN mkdir -p $DETOXIFY_CACHE $TRANSFORMERS_CACHE

# COPY requirements.txt .

# # Mise à jour de pip et installation des paquets avec options anti-erreur
# RUN pip install --upgrade pip && \
#     pip install --default-timeout=1000 --no-cache-dir \
#         --trusted-host pypi.org \
#         --trusted-host files.pythonhosted.org \
#         -r requirements.txt

# # # Installation avec timeout étendu
# # RUN pip install --default-timeout=1000 --no-cache-dir -r requirements.txt

# # Téléchargements NLTK
# RUN python -m nltk.downloader punkt && \
#     python -m nltk.downloader punkt_tab

# # Téléchargement des modèles Detoxify avec gestion d'erreur
# RUN python -c "import os; from detoxify import Detoxify; \
#     os.makedirs('$DETOXIFY_CACHE', exist_ok=True); \
#     Detoxify('multilingual')"

# # Téléchargement modèle Hugging Face NSFW
# RUN python -c "from transformers import pipeline; \
#     pipeline('image-classification', model='Falconsai/nsfw_image_detection')"

# COPY detoxicity_detection.py .

# CMD ["python", "detoxicity_detection.py"]

# # Utiliser une image de base Python officielle
# FROM python:3.9-slim

# # Définir le répertoire de travail dans le conteneur
# WORKDIR /app

# # Copier le fichier requirements.txt
# COPY requirements.txt .

# # Installer les dépendances
# RUN pip install --no-cache-dir -r requirements.txt

# # Télécharger les données nécessaires pour NLTK (une seule fois)
# RUN python -m nltk.downloader punkt
# RUN python -m nltk.downloader punkt_tab

# # Télécharger les modèles Detoxify sans spécifier un répertoire de cache
# RUN python -c "from detoxify import Detoxify; Detoxify('multilingual')"<

# # Copier le script Python
# COPY detoxicity_detection.py .

# # Commande pour exécuter le script
# CMD ["python", "detoxicity_detection.py"]



# # Utiliser une image de base Python officielle
# FROM python:3.9-slim

# # Définir le répertoire de travail dans le conteneur
# WORKDIR /app

# # Copier le fichier requirements.txt
# COPY requirements.txt .

# # Installer les dépendances
# RUN pip install --no-cache-dir -r requirements.txt

# # Télécharger les données nécessaires pour NLTK (une seule fois)
# RUN python -m nltk.downloader punkt

# # Télécharger les modèles Detoxify sans spécifier un répertoire de cache
# RUN python -c "from detoxify import Detoxify; Detoxify('multilingual')"

# # Copier le script Python
# COPY detoxicity_detection.py .

# # Commande pour exécuter le script
# CMD ["python", "detoxicity_detection.py"]





# # Utiliser une image de base Python officielle
# FROM python:3.9-slim

# # Définir le répertoire de travail dans le conteneur
# WORKDIR /app

# # Copier le fichier requirements.txt
# COPY requirements.txt .

# # Installer les dépendances
# RUN pip install --no-cache-dir -r requirements.txt

# # Télécharger les données nécessaires pour NLTK (une seule fois)
# RUN python -m nltk.downloader punkt

# # Télécharger les modèles de detoxify (une seule fois)
# RUN python -c "from detoxify import Detoxify; Detoxify('original')"

# # Copier le script Python
# COPY detoxicity_detection.py .

# # Commande pour exécuter le script
# CMD ["python", "detoxicity_detection.py"]