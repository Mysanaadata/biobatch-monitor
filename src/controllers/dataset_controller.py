"""Logique métier de la page Jeu de données (couche Controller du MVC)."""
import pandas as pd
import plotly.graph_objects as go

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
             "Concentration de pénicilline (rendement du lot)",
             "Statut de référence (simulé) : sert uniquement à valider la règle de détection"],
})

NOMS_COLONNES = {
    "numero_lot": "Lot", "temps_h": "Temps (h)", "ph": "pH", "temperature": "Température (°C)",
    "oxygene": "Oxygène dissous (mg/L)", "penicilline": "Pénicilline (g/L)", "indicateur_derive": "Dérive (0/1)",
}


# Paramètres proposés dans le graphique des courbes (nom affiché -> colonne)
PARAMETRES_COURBES = {
    "Pénicilline (g/L)": "Pénicilline (g/L)",
    "Température (°C)": "Température (°C)",
    "pH": "pH",
    "Oxygène dissous (mg/L)": "Oxygène dissous (mg/L)",
}
COULEURS_STATUT = {"Conforme": "#2b8cbe", "En dérive": "#d7301f"}
# Même couleur que les lignes, mais transparente (20 %) pour les zones
COULEURS_ZONE = {"Conforme": "rgba(43, 140, 190, 0.2)", "En dérive": "rgba(215, 48, 31, 0.2)"}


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

    def graphique_courbes(self, mesures: pd.DataFrame, colonne: str):
        """Profil médian des lots conformes et des lots en dérive, avec la bande 25 %–75 %."""
        donnees = mesures.copy()
        donnees["Statut"] = (donnees.groupby("Lot")["Dérive (0/1)"].transform("max")
                             .map({0: "Conforme", 1: "En dérive"}))
        # Temps arrondi à l'heure : tous les lots partagent la même grille de temps
        donnees["Temps (h)"] = donnees["Temps (h)"].round()
        groupes = donnees.groupby(["Statut", "Temps (h)"])
        profil = groupes[colonne].quantile([0.25, 0.5, 0.75]).unstack()
        # On ne garde que les instants où au moins 5 lots sont encore en cours
        profil = profil[groupes["Lot"].nunique() >= 5]

        # Nombre de lots de chaque groupe, affiché dans la légende
        nb_lots = donnees.groupby("Statut")["Lot"].nunique()

        fig = go.Figure()
        for statut, couleur in COULEURS_STATUT.items():
            p = profil.loc[statut]
            fig.add_trace(go.Scatter(x=p.index, y=p[0.75], mode="lines", line=dict(width=0),
                                     showlegend=False, hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=p.index, y=p[0.25], mode="lines", line=dict(width=0),
                                     fill="tonexty", fillcolor=COULEURS_ZONE[statut],
                                     showlegend=False, hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=p.index, y=p[0.5], mode="lines", line=dict(color=couleur, width=3),
                                     name=f"{statut}, n = {nb_lots[statut]} (médiane)"))
        fig.update_layout(title=f"{colonne} : profil médian des lots conformes et des lots en dérive",
                          xaxis_title="Temps (h)", yaxis_title=colonne, template="plotly_white",
                          height=420, legend=dict(orientation="h", y=1.12, x=1, xanchor="right"))
        fig.add_annotation(text="Zone colorée : la moitié des mesures (25e – 75e percentile)",
                           xref="paper", yref="paper", x=0, y=-0.18, showarrow=False, font=dict(size=12))
        return fig
