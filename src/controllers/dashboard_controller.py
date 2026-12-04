"""Logique métier du tableau de bord des lots (couche Controller du MVC)."""
import pandas as pd
import plotly.express as px

from src.models.lot_model import LotModel

# Paramètres suivis : nom de la colonne -> (titre affiché, unité)
PARAMETRES = {
    "ph": ("pH", "pH"),
    "temperature": ("Température", "°C"),
    "oxygene": ("Oxygène dissous", "mg/L"),
    "penicilline": ("Pénicilline", "g/L"),
}


class DashboardController:
    """Prépare les indicateurs et les graphiques pour la vue Analyse."""

    def __init__(self) -> None:
        self.model = LotModel()

    def get_lots(self) -> pd.DataFrame:
        """Demande au Model la liste des lots."""
        return self.model.get_lots()

    def get_indicateurs(self, lots: pd.DataFrame) -> dict:
        """Calcule les 3 chiffres clés affichés en haut de la page."""
        return {
            "nb_lots": len(lots),
            "nb_derive": int(lots["en_derive"].sum()),
            "duree_moyenne": round(float(lots["duree_h"].mean()), 1),
        }

    def get_mesures(self, numero_lot: int) -> pd.DataFrame:
        """Demande au Model les mesures d'un lot (int() : SQLite n'accepte pas les types numpy)."""
        return self.model.get_mesures(int(numero_lot))

    def graphique_parametre(self, mesures: pd.DataFrame, colonne: str):
        """Construit la courbe d'un paramètre (pH, température...) en fonction du temps."""
        titre, unite = PARAMETRES[colonne]
        fig = px.line(
            mesures,
            x="temps_h",
            y=colonne,
            title=f"{titre} ({unite})",
            labels={"temps_h": "Temps (h)", colonne: f"{titre} ({unite})"},
        )
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10))
        return fig