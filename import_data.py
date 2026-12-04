"""Import des données IndPenSim (CSV) dans la base SQLite : mini pipeline ETL."""
import sqlite3
import pandas as pd

CSV_PATH = "data/indpensim/dataset_reduit.csv"
DB_PATH = "data/users.db"

# ---------- 1. EXTRAIRE : lire le fichier CSV ----------
df = pd.read_csv(CSV_PATH)

# ---------- 2. TRANSFORMER : nettoyer et préparer ----------
# Renommer les colonnes anglaises avec les noms de nos tables SQL
df = df.rename(columns={
    "Time (h)": "temps_h",
    "Penicillin concentration(P:g/L)": "penicilline",
    "pH(pH:pH)": "ph",
    "Temperature(T:K)": "temperature",
    "Dissolved oxygen concentration(DO2:mg/L)": "oxygene",
    "Vessel Volume(V:L)": "volume",
    "Fault reference(Fault_ref:Fault ref)": "indicateur_derive",
})

# Numéro de lot : le temps repart à zéro au début de chaque nouveau lot
df["numero_lot"] = (df["temps_h"].diff() < 0).cumsum() + 1

# Température : conversion Kelvin -> degrés Celsius
df["temperature"] = (df["temperature"] - 273.15).round(2)

# Table "mesures" : on garde seulement les colonnes utiles
mesures = df[["temps_h", "penicilline", "ph", "temperature",
              "oxygene", "volume", "indicateur_derive", "numero_lot"]]

# Table "lots" : une ligne par lot, avec sa durée (temps maximum)
lots = df.groupby("numero_lot").agg(duree_h=("temps_h", "max")).reset_index()
lots["statut"] = "libre"

# ---------- 3. CHARGER : écrire dans la base SQLite ----------
con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")

deja_importe = con.execute("SELECT COUNT(*) FROM lots").fetchone()[0]
if deja_importe > 0:
    print(f"Données déjà importées ({deja_importe} lots) : rien à faire.")
else:
    lots.to_sql("lots", con, if_exists="append", index=False)
    mesures.to_sql("mesures", con, if_exists="append", index=False)
    con.commit()
    print(f"Import terminé : {len(lots)} lots et {len(mesures)} mesures.")

con.close()