"""Logique métier de la page Accueil (couche Controller du MVC)."""
from src.models.lot_model import LotModel
from src.models.nc_model import NcModel


class HomeController:
    """Calcule les chiffres clés affichés sur la page d'accueil."""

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