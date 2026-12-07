"""Logique métier de la page Paramètres (couche Controller du MVC)."""
from src.controllers.auth import logout
from src.models.compte_model import CompteModel
from src.models.session import Session

LONGUEUR_MIN_MOT_DE_PASSE = 8


class SettingsController:
    """Applique les règles de sécurité du compte : mot de passe et suppression (RGPD)."""

    def __init__(self) -> None:
        self.model = CompteModel()

    def _mot_de_passe_correct(self, utilisateur, mot_de_passe: str) -> bool:
        """Vérifie le mot de passe actuel (comparaison des empreintes SHA-256)."""
        return Session(utilisateur["email"], mot_de_passe).exist()

    # ---------- UPDATE : changer le mot de passe ----------
    def changer_mot_de_passe(self, utilisateur, ancien: str, nouveau: str, confirmation: str) -> dict:
        """Change le mot de passe si l'ancien est correct et le nouveau valide."""
        if utilisateur is None:
            return {"success": False, "message": "Vous devez être connecté(e)."}
        if not self._mot_de_passe_correct(utilisateur, ancien):
            return {"success": False, "message": "Le mot de passe actuel est incorrect."}
        if len(nouveau) < LONGUEUR_MIN_MOT_DE_PASSE:
            return {"success": False,
                    "message": f"Le nouveau mot de passe doit contenir au moins {LONGUEUR_MIN_MOT_DE_PASSE} caractères."}
        if nouveau != confirmation:
            return {"success": False, "message": "Les deux nouveaux mots de passe ne sont pas identiques."}
        if nouveau == ancien:
            return {"success": False, "message": "Le nouveau mot de passe doit être différent de l'ancien."}

        nouveau_hash = Session(utilisateur["email"], nouveau).hash()
        self.model.changer_mot_de_passe(int(utilisateur["uid"]), nouveau_hash)
        return {"success": True, "message": "Mot de passe modifié."}

    # ---------- DELETE : supprimer le compte (droit à l'effacement, RGPD) ----------
    def supprimer_compte(self, utilisateur, confirme: bool, mot_de_passe: str) -> dict:
        """Supprime le compte, ou l'anonymise s'il a des traces qualité (BPF)."""
        if utilisateur is None:
            return {"success": False, "message": "Vous devez être connecté(e)."}
        if not confirme:
            return {"success": False, "message": "Cochez la case de confirmation."}
        if not self._mot_de_passe_correct(utilisateur, mot_de_passe):
            return {"success": False, "message": "Mot de passe incorrect : compte non supprimé."}

        uid = int(utilisateur["uid"])
        if self.model.compter_traces_qualite(uid) > 0:
            self.model.anonymiser_compte(uid)
            message = ("Compte anonymisé : vos données personnelles sont effacées, "
                       "vos NC restent tracées (exigence BPF).")
        else:
            self.model.supprimer_compte(uid)
            message = "Compte supprimé définitivement."
        logout()
        return {"success": True, "message": message}