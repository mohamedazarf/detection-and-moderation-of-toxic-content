# Utilise une image de base Python
FROM python:3.9-slim

# Répertoire de travail dans le conteneur
WORKDIR /app

# Copier le fichier de script dans le conteneur
COPY insertionKPIS.py /app/insertionKPIS.py

# Copier le fichier requirements.txt (si tu l'as déjà préparé)
COPY requirements.txt /app/requirements.txt

# Installer les dépendances à partir de requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Commande pour exécuter le script Python
CMD ["python", "insertionKPIS.py"]
