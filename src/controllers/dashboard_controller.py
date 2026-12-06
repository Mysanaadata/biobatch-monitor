"""Logique métier du suivi des lots (couche Controller du MVC)."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import mannwhitneyu

from src.models.lot_model import LotModel

# Paramètres suivis : nom de la colonne -> (titre affiché, unité)
PARAMETRES = {
    "ph": ("pH", "pH"),
    "temperature": ("Température", "°C"),
    "oxygene": ("Oxygène dissous", "mg/L"),
    "penicilline": ("Pénicilline", "g/L"),
}
COULEURS = {"Conforme": "#2b8cbe", "En dérive": "#d7301f"}

# Règle de détection validée dans le notebook : un lot est en alerte si
# la température est hors zone plus de 20 % du temps OU le pH plus de 18 % du temps
SEUIL_TEMPERATURE = 20
SEUIL_PH = 18


class DashboardController:
    """Prépare les données, la détection et les graphiques pour la vue Analyse."""

    def __init__(self) -> None:
        self.model = LotModel()

    # ---------- 1. Données ----------
    def get_toutes_mesures(self) -> pd.DataFrame:
        """Mesures de tous les lots, avec le statut réel de chaque lot (Conforme / En dérive)."""
        mesures = self.model.get_toutes_mesures()
        derive_du_lot = mesures.groupby("numero_lot")["indicateur_derive"].transform("max")
        mesures["statut"] = derive_du_lot.map({0: "Conforme", 1: "En dérive"})
        return mesures

    # ---------- 2. Analyse (méthode du notebook) ----------
    def calculer_reference(self, mesures: pd.DataFrame, colonne: str) -> pd.DataFrame:
        """Profil normal : médiane et zone 5 %–95 % des lots conformes, à chaque instant."""
        conformes = mesures[mesures["statut"] == "Conforme"]
        return conformes.groupby("temps_h")[colonne].agg(
            mediane="median",
            bas=lambda x: x.quantile(0.05),
            haut=lambda x: x.quantile(0.95),
        )

    def calculer_recap(self, mesures: pd.DataFrame) -> pd.DataFrame:
        """Tableau récapitulatif : une ligne par lot (statut réel, % hors zone, détection)."""
        recap = mesures.groupby("numero_lot").agg(
            statut=("statut", "first"),
            duree_h=("temps_h", "max"),
            penicilline_finale=("penicilline", "last"),
        )
        recap["penicilline_finale"] = recap["penicilline_finale"].round(2)

        # % du temps hors de la zone normale, pour le pH et la température
        for colonne in ["ph", "temperature"]:
            d = mesures.join(self.calculer_reference(mesures, colonne), on="temps_h")
            hors_zone = (d[colonne] < d["bas"]) | (d[colonne] > d["haut"])
            recap[f"hors_zone_{colonne}"] = (hors_zone.groupby(d["numero_lot"]).mean() * 100).round(1)

        # Règle de détection
        alerte = ((recap["hors_zone_temperature"] > SEUIL_TEMPERATURE)
                  | (recap["hors_zone_ph"] > SEUIL_PH))
        recap["detection"] = alerte.map({True: "Alerte", False: "OK"})
        return recap

    def get_indicateurs(self, recap: pd.DataFrame) -> dict:
        """Les 4 chiffres clés affichés en haut de la page."""
        defaut = recap["statut"] == "En dérive"
        alerte = recap["detection"] == "Alerte"
        return {
            "nb_lots": len(recap),
            "nb_defauts": int(defaut.sum()),
            "nb_alertes": int(alerte.sum()),
            "nb_defauts_trouves": int((alerte & defaut).sum()),
            "nb_fausses_alertes": int((alerte & ~defaut).sum()),
        }

    def filtrer_recap(self, recap: pd.DataFrame, filtre: str) -> pd.DataFrame:
        """Filtre du tableau : Tous / Alerte / En dérive / Fausses alertes."""
        if filtre == "Alerte":
            return recap[recap["detection"] == "Alerte"]
        if filtre == "En dérive":
            return recap[recap["statut"] == "En dérive"]
        if filtre == "Fausses alertes":
            return recap[(recap["detection"] == "Alerte") & (recap["statut"] == "Conforme")]
        return recap

    def tableau_validation(self, recap: pd.DataFrame) -> pd.DataFrame:
        """Matrice de confusion : statut de référence (lignes) x détection (colonnes)."""
        return pd.crosstab(recap["statut"], recap["detection"])

    def tester_impact(self, recap: pd.DataFrame) -> dict:
        """Compare la pénicilline finale des lots conformes et en dérive (test de Mann-Whitney)."""
        conformes = recap.loc[recap["statut"] == "Conforme", "penicilline_finale"]
        derives = recap.loc[recap["statut"] == "En dérive", "penicilline_finale"]
        _, p_value = mannwhitneyu(conformes, derives, alternative="two-sided")
        return {
            "mediane_conformes": round(float(conformes.median()), 1),
            "mediane_derives": round(float(derives.median()), 1),
            "p_value": round(float(p_value), 4),
        }

    # ---------- 3. Graphiques ----------
    def graphique_profil(self, mesures: pd.DataFrame, reference: pd.DataFrame,
                         colonne: str, numero_lot: int):
        """Courbe du lot choisi sur la zone normale (même graphique que le notebook)."""
        titre, unite = PARAMETRES[colonne]
        lot = mesures[mesures["numero_lot"] == numero_lot]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=reference.index, y=reference["haut"], mode="lines",
            line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=reference.index, y=reference["bas"], mode="lines",
            line=dict(width=0), fill="tonexty", fillcolor="rgba(173, 216, 230, 0.5)",
            name="Zone normale (90 % des lots conformes)", hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=reference.index, y=reference["mediane"], mode="lines",
            line=dict(color="black", width=1.5), name="Profil médian des lots conformes"))
        fig.add_trace(go.Scatter(
            x=lot["temps_h"], y=lot[colonne], mode="lines",
            line=dict(color="#d7301f", width=1.5), name=f"Lot {numero_lot}"))
        titre_court = titre if titre == "pH" else titre.lower()
        fig.update_layout(
            title=f"Lot {numero_lot} : {titre_court} par rapport au profil normal",
            xaxis_title="Temps (h)",
            yaxis_title=titre if titre == unite else f"{titre} ({unite})",
            template="plotly_white", height=400,
            legend=dict(orientation="h", y=1.12, x=1, xanchor="right"),
        )
        return fig

    def graphique_barres(self, recap: pd.DataFrame, colonne: str, seuil: float):
        """Barres des 100 lots : % du temps hors zone, couleur = statut réel, ligne = seuil."""
        titre, _ = PARAMETRES[colonne]
        fig = px.bar(
            recap.reset_index(), x="numero_lot", y=f"hors_zone_{colonne}", color="statut",
            color_discrete_map=COULEURS,
            labels={"numero_lot": "Numéro de lot", f"hors_zone_{colonne}": "% du temps hors zone",
                    "statut": "Statut de référence"},
            title=f"{titre} : % du temps hors de la zone normale",
            template="plotly_white",
        )
        fig.add_hline(y=seuil, line_dash="dash", line_color="black",
                      annotation_text=f"seuil d'alerte : {seuil} %", annotation_position="top left")
        fig.update_layout(height=380, legend=dict(orientation="h", y=1.12, x=1, xanchor="right"))
        return fig

    def graphique_impact(self, recap: pd.DataFrame):
        """Boxplot de la pénicilline finale : lots conformes vs lots en dérive."""
        effectifs = recap["statut"].value_counts()
        fig = px.box(
            recap.reset_index(), x="statut", y="penicilline_finale", color="statut",
            color_discrete_map=COULEURS, points="all", hover_data=["numero_lot"],
            labels={"statut": "", "penicilline_finale": "Pénicilline finale (g/L)"},
            title="Les lots en dérive produisent moins de pénicilline",
            template="plotly_white",
        )
        fig.for_each_trace(lambda t: t.update(name=f"{t.name} (n = {effectifs[t.name]})"))
        fig.update_layout(height=420)
        return fig