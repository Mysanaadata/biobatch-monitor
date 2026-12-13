# 🧪 BioBatch Monitor

Application web de suivi des lots de fermentation et de gestion des non-conformités (NC),
réalisée dans le cadre du titre RNCP « Concepteur Développeur Data Analyse IA » (DataRockstars).

**Auteure :** Sanaa Hagouchi

## Le projet

- **Détection des lots en dérive** : chaque lot est comparé à un profil de référence
  (zone 5 %–95 % des lots conformes) sur le pH et la température.
- **Impact sur la production** : pénicilline finale médiane de 27,9 g/L (lots conformes)
  contre 11,1 g/L (lots en dérive), test de Mann-Whitney p = 0,006. Lien observé, pas une cause prouvée.
- **Gestion des NC** : déclaration, quarantaine, analyse, décision de l'Assurance Qualité,
  CAPA, clôture, avec une piste d'audit protégée (BPF).

Données : [IndPenSim](https://data.mendeley.com/datasets/pdnjz7zz5x/2) (Goldrick et al., 2019 ; simulation publique, 100 lots). Aucune donnée d'entreprise.

## Technologies

Python 3.12 · Streamlit · pandas · Plotly · SciPy · SQLite · unittest · Docker · GitHub Actions
Architecture **Model – View – Controller**.

## Lancer l'application

### Avec Python
```
pip install -r requirements.txt
python setup.py
python import_data.py
streamlit run main.py
```

### Avec Docker
```
docker build -t biobatch .
docker run -p 8501:8501 biobatch
```

Ouvrir ensuite http://localhost:8501, puis créer un compte avec « S'inscrire ».

## Tests
```
python -m unittest tests/test_database.py -v
```

## Documentation

Les documents de conception (cas d'utilisation, séquence, MCD, MLD, MPD, maquettes, charte graphique)
sont dans le dossier `docs/`. L'analyse exploratoire est dans `notebooks/analyse_lots.ipynb`.