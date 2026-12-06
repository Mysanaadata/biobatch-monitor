"""Logique métier des non-conformités et des CAPA (couche Controller du MVC)."""
import json
from datetime import date, datetime

from src.models.nc_model import NcModel

# Rôle qui peut décider, ajouter des CAPA et clôturer (les autres sont techniciens)
ROLE_AQ = "responsable_aq"

CRITICITES = ["mineure", "majeure", "critique"]
# Décision de l'AQ -> statut du lot une fois la NC clôturée
DECISIONS = {
    "Libération du lot (dérogation)": "libere",
    "Retraitement du lot": "libre",
    "Destruction du lot": "detruit",
}
TYPES_CAPA = ["corrective", "preventive"]

# Validation des champs texte des formulaires
LONGUEUR_MIN = 10
LONGUEUR_MAX = 1000
MOTIF_PREMIERE_SAISIE = "Première saisie"


def _texte(valeur) -> str:
    """Valeur lue en base -> texte (une case vide devient une chaîne vide)."""
    return "" if valeur is None or valeur != valeur else str(valeur)  # valeur != valeur : NaN


class NcController:
    """Applique les règles du processus NC : rôles, validation, cycle de vie."""

    def __init__(self) -> None:
        self.model = NcModel()

    # ---------- Utilisateur et rôles ----------
    def get_utilisateur_connecte(self):
        """Lit l'e-mail de la session et renvoie l'utilisateur (uid, email, role)."""
        with open("session.json") as fichier:
            email = json.load(fichier)["email"]
        return self.model.get_utilisateur(email)

    def est_aq(self, utilisateur) -> bool:
        """Vrai si l'utilisateur est responsable Assurance Qualité."""
        return utilisateur is not None and utilisateur["role"] == ROLE_AQ

    # ---------- Validation des formulaires ----------
    def _verifier_texte(self, texte: str, nom_champ: str):
        """Renvoie un message d'erreur si le texte est trop court ou trop long, sinon None."""
        texte = texte.strip()
        if len(texte) < LONGUEUR_MIN:
            return f"« {nom_champ} » doit contenir au moins {LONGUEUR_MIN} caractères."
        if len(texte) > LONGUEUR_MAX:
            return f"« {nom_champ} » ne doit pas dépasser {LONGUEUR_MAX} caractères."
        return None

    # ---------- CREATE ----------
    def declarer_nc(self, utilisateur, numero_lot: int, parametre: str, description: str) -> dict:
        """Déclare une NC et met le lot en quarantaine."""
        if utilisateur is None:
            return {"success": False, "message": "Vous devez être connecté(e)."}
        erreur = self._verifier_texte(description, "Description")
        if erreur:
            return {"success": False, "message": erreur}

        numero_nc = self.model.creer_nc(date.today().isoformat(), int(numero_lot), parametre,
                                        description.strip(), int(utilisateur["uid"]))
        self.model.changer_statut_lot(int(numero_lot), "quarantaine")
        return {"success": True,
                "message": f"NC n° {numero_nc} déclarée. Le lot {numero_lot} est mis en quarantaine."}

    def ajouter_capa(self, utilisateur, numero_nc: int, description: str,
                     type_capa: str, date_echeance: date) -> dict:
        """Ajoute une CAPA à une NC (réservé à l'AQ)."""
        if not self.est_aq(utilisateur):
            return {"success": False, "message": "Action réservée à la responsable Assurance Qualité."}
        erreur = self._verifier_texte(description, "Description de la CAPA")
        if erreur:
            return {"success": False, "message": erreur}
        if type_capa not in TYPES_CAPA:
            return {"success": False, "message": "Type de CAPA invalide."}
        if date_echeance < date.today():
            return {"success": False, "message": "La date d'échéance ne peut pas être dans le passé."}

        self.model.creer_capa(int(numero_nc), description.strip(), type_capa, date_echeance.isoformat())
        return {"success": True, "message": "CAPA ajoutée."}

    # ---------- READ ----------
    def get_ncs(self, filtre_statut: str = "Toutes"):
        """Liste des NC, filtrée par statut si besoin."""
        ncs = self.model.get_ncs()
        if filtre_statut != "Toutes":
            ncs = ncs[ncs["statut"] == filtre_statut]
        return ncs

    def get_capas(self, numero_nc: int):
        """Liste des CAPA d'une NC."""
        return self.model.get_capas(int(numero_nc))

    def get_historique(self, numero_nc: int):
        """Piste d'audit d'une NC."""
        return self.model.get_historique(int(numero_nc))

    # ---------- Piste d'audit ----------
    def _changements(self, nc: dict, nouvelles_valeurs: dict) -> list:
        """Liste des champs réellement modifiés : (libellé, ancienne valeur, nouvelle valeur)."""
        changements = []
        for (colonne, libelle), nouvelle in nouvelles_valeurs.items():
            ancienne = _texte(nc.get(colonne))
            if ancienne != nouvelle:
                changements.append((libelle, ancienne, nouvelle))
        return changements

    def _verifier_motif(self, changements: list, motif: str):
        """Le motif est obligatoire dès qu'une valeur déjà saisie est modifiée (BPF)."""
        modifie_existant = any(ancienne != "" for _, ancienne, _ in changements)
        if modifie_existant and len(motif.strip()) < LONGUEUR_MIN:
            return (f"Vous modifiez une valeur déjà enregistrée : le motif de la modification "
                    f"est obligatoire (au moins {LONGUEUR_MIN} caractères).")
        return None

    def _tracer(self, utilisateur, numero_nc: int, changements: list, motif: str) -> None:
        """Enregistre chaque changement dans la piste d'audit : qui, quand, avant, après, pourquoi."""
        horodatage = datetime.now().isoformat(sep=" ", timespec="seconds")
        for libelle, ancienne, nouvelle in changements:
            self.model.ajouter_historique(
                int(numero_nc), libelle, ancienne or None, nouvelle,
                motif.strip() or MOTIF_PREMIERE_SAISIE, horodatage, int(utilisateur["uid"]))

    # ---------- UPDATE ----------
    def documenter_analyse(self, utilisateur, nc: dict, analyse: str, cause: str, motif: str = "") -> dict:
        """Le technicien documente l'analyse d'impact et la cause racine (avec piste d'audit)."""
        if utilisateur is None:
            return {"success": False, "message": "Vous devez être connecté(e)."}
        for texte, nom in [(analyse, "Analyse d'impact"), (cause, "Cause racine")]:
            erreur = self._verifier_texte(texte, nom)
            if erreur:
                return {"success": False, "message": erreur}

        changements = self._changements(nc, {("analyse_impact", "Analyse d'impact"): analyse.strip(),
                                             ("cause_racine", "Cause racine"): cause.strip()})
        if not changements:
            return {"success": False, "message": "Aucune modification à enregistrer."}
        erreur = self._verifier_motif(changements, motif)
        if erreur:
            return {"success": False, "message": erreur}

        self.model.enregistrer_analyse(int(nc["numero_nc"]), analyse.strip(), cause.strip())
        self._tracer(utilisateur, nc["numero_nc"], changements, motif)
        return {"success": True, "message": "Analyse enregistrée et tracée (statut : en analyse)."}

    def decider(self, utilisateur, nc: dict, criticite: str, decision: str, motif: str = "") -> dict:
        """L'AQ fixe la criticité et la décision (avec piste d'audit)."""
        if not self.est_aq(utilisateur):
            return {"success": False, "message": "Action réservée à la responsable Assurance Qualité."}
        if criticite not in CRITICITES or decision not in DECISIONS:
            return {"success": False, "message": "Criticité ou décision invalide."}

        changements = self._changements(nc, {("criticite", "Criticité"): criticite,
                                             ("decision", "Décision"): decision})
        if not changements:
            return {"success": False, "message": "Aucune modification à enregistrer."}
        erreur = self._verifier_motif(changements, motif)
        if erreur:
            return {"success": False, "message": erreur}

        self.model.enregistrer_decision(int(nc["numero_nc"]), criticite, decision)
        self._tracer(utilisateur, nc["numero_nc"], changements, motif)
        return {"success": True, "message": "Décision enregistrée et tracée (statut : décision prise)."}

    def valider_efficacite(self, utilisateur, numero_capa: int) -> dict:
        """L'AQ confirme que la CAPA a été efficace."""
        if not self.est_aq(utilisateur):
            return {"success": False, "message": "Action réservée à la responsable Assurance Qualité."}
        self.model.valider_efficacite(int(numero_capa))
        return {"success": True, "message": "Efficacité de la CAPA vérifiée."}

    def cloturer(self, utilisateur, nc: dict) -> dict:
        """L'AQ clôture la NC, si la décision est prise et toutes les CAPA sont efficaces."""
        if not self.est_aq(utilisateur):
            return {"success": False, "message": "Action réservée à la responsable Assurance Qualité."}
        if nc["statut"] != "décision prise":
            return {"success": False, "message": "La criticité et la décision doivent être fixées avant la clôture."}
        capas = self.get_capas(nc["numero_nc"])
        if capas.empty:
            return {"success": False, "message": "Ajoutez au moins une CAPA avant de clôturer."}
        if (capas["efficacite_verifiee"] == 0).any():
            return {"success": False, "message": "L'efficacité de toutes les CAPA doit être vérifiée avant la clôture."}

        self.model.changer_statut_lot(int(nc["numero_lot"]), DECISIONS[nc["decision"]])
        self.model.cloturer_nc(int(nc["numero_nc"]), date.today().isoformat())
        return {"success": True, "message": f"NC n° {nc['numero_nc']} clôturée."}