# Utiliser une image de base Python officielle
FROM python:3.9-slim

# Définir le répertoire de travail dans le conteneur
WORKDIR /app

# Copier uniquement le fichier de dépendances d'abord
COPY requirements.txt .  

# Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Copier le dossier sudOuest_driver dans le conteneur
COPY ./sudOuest_driver /app/sudOuest_driver
COPY ./leFigaro_driver /app/leFigaro_driver

# Copier le reste du code
COPY . .

# Commande à exécuter lorsque le conteneur démarre
CMD ["python", "insertion.py"]  