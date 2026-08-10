import pandas as pd

# Liste des colonnes utiles (les 39 premières, sans le Raman)
colonnes_utiles = [
    "Time (h)",
    "Aeration rate(Fg:L/h)",
    "Agitator RPM(RPM:RPM)",
    "Sugar feed rate(Fs:L/h)",
    "Acid flow rate(Fa:L/h)",
    "Base flow rate(Fb:L/h)",
    "Dissolved oxygen concentration(DO2:mg/L)",
    "Penicillin concentration(P:g/L)",
    "Vessel Volume(V:L)",
    "pH(pH:pH)",
    "Temperature(T:K)",
    "Fault reference(Fault_ref:Fault ref)",
    "Fault flag",
    "Batch ID"
]

# On lit le fichier par petits morceaux (chunks) pour ne pas saturer la mémoire
chunks = pd.read_csv(
    "data/indpensim/100_Batches_IndPenSim_V3.csv",
    usecols=colonnes_utiles,
    chunksize=100000
)

# On rassemble tous les morceaux en un seul DataFrame
df_reduit = pd.concat(chunks)

# On sauvegarde le résultat dans un nouveau fichier, plus léger
df_reduit.to_csv("data/indpensim/dataset_reduit.csv", index=False)

print("Fichier réduit créé :", df_reduit.shape)
