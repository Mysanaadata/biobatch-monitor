"""Accès aux données du compte utilisateur (couche Model du MVC)."""
import sqlite3

from src.models.database import DB_PATH


class CompteModel:
    """Lit, modifie, supprime ou anonymise le compte d'un utilisateur."""

    def _executer(self, query: str, params: tuple = ()) -> int:
        """Exécute une requête d'écriture, valide, et renvoie le nombre de lignes touchées."""
        con = sqlite3.connect(DB_PATH)
        con.execute("PRAGMA foreign_keys = ON")
        curseur = con.execute(query, params)
        con.commit()
        nb_lignes = curseur.rowcount
        con.close()
        return nb_lignes

    def compter_traces_qualite(self, uid: int) -> int:
        """Nombre de NC déclarées + modifications tracées par cet utilisateur (données BPF)."""
        con = sqlite3.connect(DB_PATH)
        nb_nc = con.execute("SELECT COUNT(*) FROM non_conformites WHERE numero_utilisateur = ?",
                            (uid,)).fetchone()[0]
        nb_historique = con.execute(
            "SELECT COUNT(*) FROM historique_modifications WHERE numero_utilisateur = ?",
            (uid,)).fetchone()[0]
        con.close()
        return nb_nc + nb_historique

    # ---------- UPDATE ----------
    def changer_mot_de_passe(self, uid: int, nouveau_hash: str) -> int:
        """Remplace l'empreinte du mot de passe."""
        return self._executer("UPDATE users SET password = ? WHERE uid = ?", (nouveau_hash, uid))

    def anonymiser_compte(self, uid: int) -> int:
        """Efface l'email et le mot de passe, mais garde la ligne pour la traçabilité BPF."""
        return self._executer("UPDATE users SET email = ?, password = '' WHERE uid = ?",
                              (f"compte-supprime-{uid}", uid))

    # ---------- DELETE ----------
    def supprimer_compte(self, uid: int) -> int:
        """Supprime l'historique de connexion puis le compte (utilisateur sans trace qualité)."""
        self._executer("DELETE FROM logs WHERE uid = ?", (uid,))
        return self._executer("DELETE FROM users WHERE uid = ?", (uid,))