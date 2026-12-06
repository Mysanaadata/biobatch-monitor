# ---------- Image de BioBatch Monitor ----------
# 1. Point de départ : une image officielle Python, légère (version "slim")
FROM python:3.12-slim

# 2. Dossier de travail dans le conteneur
WORKDIR /app

# 3. Installer les bibliothèques en premier : Docker garde cette étape en cache,
#    elle n'est refaite que si requirements.txt change
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copier le code de l'application (sauf ce qui est listé dans .dockerignore)
COPY . .

# 5. Port utilisé par Streamlit
EXPOSE 8501

# 6. Au démarrage : créer les tables, importer les 100 lots (si pas déjà fait), lancer l'application
CMD ["sh", "-c", "python setup.py && python import_data.py && streamlit run main.py --server.address=0.0.0.0 --server.port=8501"]
