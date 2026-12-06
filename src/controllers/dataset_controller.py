"""Logique métier de la page Jeu de données (couche Controller du MVC)."""
import pandas as pd

from src.models.lot_model import LotModel

# Les 4 groupes de lots décrits par les auteurs du jeu de données (Goldrick et al., 2019)
GROUPES_DE_LOTS = pd.DataFrame({
    "Lots": ["1 à 30", "31 à 60", "61 à 90", "91 à 100"],
    "Mode de pilotage / particularité": ["Recette fixe", "Pilotage par l'opérateur",
                                         "Contrôle avancé (spectroscopie Raman)",
                                         "Lots en dérive (défauts simulés du procédé)"],
})

# Les variables utilisées dans l'application
VARIABLES = pd.DataFrame({
    "Variable": ["Temps", "pH", "Température", "Oxygène dissous", "Pénicilline", "Indicateur de dérive"],
    "Unité": ["h", "—", "°C", "mg/L", "g/L", "0 / 1"],
    "Rôle": ["Axe du temps de chaque lot", "Paramètre critique du procédé (CPP), régulé",
             "Paramètre critique du procédé (CPP), régulé",
             "Indicateur de l'activité des micro-organismes",
             "Concentration finale (indicateur de rendement du lot)",
             "Statut de référence (simulé) : sert uniquement à valider la règle de détection"],
})

NOMS_COLONNES = {
    "numero_lot": "Lot", "temps_h": "Temps (h)", "ph": "pH", "temperature": "Température (°C)",
    "oxygene": "Oxygène dissous (mg/L)", "penicilline": "Pénicilline (g/L)", "indicateur_derive": "Dérive (0/1)",
}


class DatasetController:
    """Prépare la présentation du jeu de données IndPenSim pour la vue."""

    def __init__(self) -> None:
        self.model = LotModel()

    def get_mesures(self) -> pd.DataFrame:
        """Toutes les mesures, avec des noms de colonnes lisibles."""
        return self.model.get_toutes_mesures().rename(columns=NOMS_COLONNES)

    def get_resume(self, mesures: pd.DataFrame) -> dict:
        """Chiffres clés de la qualité des données."""
        return {
            "nb_mesures": len(mesures),
            "nb_lots": mesures["Lot"].nunique(),
            "nb_manquants": int(mesures.isna().sum().sum()),
            "nb_doublons": int(mesures.duplicated().sum()),
        }

    def get_statistiques(self, mesures: pd.DataFrame) -> pd.DataFrame:
        """Statistiques descriptives des paramètres mesurés (moyenne, min, max…)."""
        colonnes = ["pH", "Température (°C)", "Oxygène dissous (mg/L)", "Pénicilline (g/L)"]
        stats = mesures[colonnes].describe().T
        stats = stats.rename(columns={"count": "Nombre", "mean": "Moyenne", "std": "Écart-type",
                                      "min": "Min", "25%": "Q1", "50%": "Médiane", "75%": "Q3",
                                      "max": "Max"})
        return stats.round(2)