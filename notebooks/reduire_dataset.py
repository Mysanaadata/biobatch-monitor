import pandas as pd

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

chunks = pd.read_csv(
    "data/indpensim/100_Batches_IndPenSim_V3.csv",
    usecols=colonnes_utiles,
    chunksize=100000
)

df_reduit = pd.concat(chunks)

df_reduit.to_csv("data/indpensim/dataset_reduit.csv", index=False)

print("Fichier réduit créé :", df_reduit.shape)


