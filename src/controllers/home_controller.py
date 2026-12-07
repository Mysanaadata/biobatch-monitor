"""Logique métier de la page Accueil (couche Controller du MVC)."""
import pandas as pd
import plotly.express as px

from src.models.lot_model import LotModel
from src.models.nc_model import NcModel

# Catégories du graphique de répartition des lots, et leurs couleurs
COULEURS_REPARTITION = {
    "Conforme, sans alerte": "#2b8cbe",
    "Fausse alerte": "#f2a541",
    "Dérive détectée": "#d7301f",
    "Dérive non détectée": "#7f0000",
}


class HomeController:
    """Calcule les chiffres clés et le graphique affichés sur la page d'accueil."""

    def __init__(self) -> None:
        self.lot_model = LotModel()
        self.nc_model = NcModel()

    def get_chiffres(self) -> dict:
        """Nombre de lots suivis, de lots en quarantaine et de NC encore ouvertes."""
        lots = self.lot_model.get_lots()
        ncs = self.nc_model.get_ncs()
        return {
            "nb_lots": len(lots),
            "nb_quarantaine": int((lots["statut"] == "quarantaine").sum()),
            "nb_nc_ouvertes": int((ncs["statut"] != "clôturée").sum()),
        }

    def graphique_repartition(self, recap: pd.DataFrame):
        """Anneau : répartition des 100 lots selon leur statut réel et la règle de détection."""
        derive = recap["statut"] == "En dérive"
        alerte = recap["detection"] == "Alerte"
        categories = pd.Series("Conforme, sans alerte", index=recap.index)
        categories[~derive & alerte] = "Fausse alerte"
        categories[derive & alerte] = "Dérive détectée"
        categories[derive & ~alerte] = "Dérive non détectée"
        comptes = categories.value_counts().rename_axis("categorie").reset_index(name="lots")

        fig = px.pie(comptes, names="categorie", values="lots", hole=0.55,
                     color="categorie", color_discrete_map=COULEURS_REPARTITION,
                     title="Les 100 lots selon la règle de détection")
        fig.update_traces(textinfo="value", textfont_size=16, sort=False)
        fig.update_layout(height=360, margin=dict(t=60, b=10, l=10, r=10),
                          legend=dict(orientation="h", y=-0.05))
        return fig
