"""Accès aux non-conformités (NC) et aux CAPA (couche Model du MVC)."""
import sqlite3
import pandas as pd

from src.models.database import DB_PATH


class NcModel:
    """Lit et écrit les non-conformités et les CAPA dans la base SQLite."""

    # ---------- Outils internes ----------
    def _ecrire(self, query: str, params: tuple = ()) -> int:
        """Exécute une requête d'écriture (INSERT / UPDATE), valide, et renvoie l'id créé."""
        con = sqlite3.connect(DB_PATH)
        con.execute("PRAGMA foreign_keys = ON")
        curseur = con.execute(query, params)
        con.commit()
        id_cree = curseur.lastrowid
        con.close()
        return id_cree

    def _lire(self, query: str, params: tuple = ()) -> pd.DataFrame:
        """Exécute une requête de lecture (SELECT) et renvoie un tableau pandas."""
        con = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(query, con, params=params)
        con.close()
        return df

    # ---------- Utilisateur connecté ----------
    def get_utilisateur(self, email: str):
        """Renvoie l'identifiant et le rôle de l'utilisateur, ou None s'il n'existe pas."""
        df = self._lire("SELECT uid, email, role FROM users WHERE email = ?", (email,))
        return None if df.empty else df.iloc[0].to_dict()

    # ---------- CREATE ----------
    def creer_nc(self, date_ouverture: str, numero_lot: int, parametre_derive: str,
                 description: str, numero_utilisateur: int) -> int:
        """Déclare une nouvelle NC (statut « ouverte ») et renvoie son numéro."""
        return self._ecrire(
            """INSERT INTO non_conformites
               (date_ouverture, numero_lot, parametre_derive, description, numero_utilisateur, statut)
               VALUES (?, ?, ?, ?, ?, 'ouverte')""",
            (date_ouverture, numero_lot, parametre_derive, description, numero_utilisateur),
        )

    def creer_capa(self, numero_nc: int, description: str, type_capa: str, date_echeance: str) -> int:
        """Ajoute une CAPA (action corrective ou préventive) à une NC."""
        return self._ecrire(
            """INSERT INTO capas (numero_nc, description, type, date_echeance)
               VALUES (?, ?, ?, ?)""",
            (numero_nc, description, type_capa, date_echeance),
        )

    def ajouter_historique(self, numero_nc: int, champ: str, ancienne_valeur, nouvelle_valeur,
                           motif: str, date_modif: str, numero_utilisateur: int) -> int:
        """Ajoute une trace dans la piste d'audit (INSERT seulement, jamais d'UPDATE ni de DELETE)."""
        return self._ecrire(
            """INSERT INTO historique_modifications
               (numero_nc, champ, ancienne_valeur, nouvelle_valeur, motif, date_modif, numero_utilisateur)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (numero_nc, champ, ancienne_valeur, nouvelle_valeur, motif, date_modif, numero_utilisateur),
        )

    # ---------- READ ----------
    def get_ncs(self) -> pd.DataFrame:
        """Liste de toutes les NC, avec le statut du lot et l'e-mail du déclarant."""
        return self._lire(
            """SELECT nc.numero_nc, nc.date_ouverture, nc.numero_lot, l.statut AS statut_lot,
                      nc.parametre_derive, nc.description, nc.analyse_impact, nc.cause_racine,
                      nc.criticite, nc.decision, nc.statut, nc.date_cloture, u.email AS declarant
               FROM non_conformites AS nc
               JOIN lots AS l ON l.numero_lot = nc.numero_lot
               JOIN users AS u ON u.uid = nc.numero_utilisateur
               ORDER BY nc.numero_nc DESC"""
        )

    def get_capas(self, numero_nc: int) -> pd.DataFrame:
        """Liste des CAPA d'une NC."""
        return self._lire(
            """SELECT numero_capa, description, type, date_echeance, efficacite_verifiee
               FROM capas WHERE numero_nc = ? ORDER BY numero_capa""",
            (numero_nc,),
        )

    def get_historique(self, numero_nc: int) -> pd.DataFrame:
        """Piste d'audit d'une NC, de la plus ancienne à la plus récente modification."""
        return self._lire(
            """SELECT h.date_modif, h.champ, h.ancienne_valeur, h.nouvelle_valeur, h.motif,
                      u.email AS auteur
               FROM historique_modifications AS h
               JOIN users AS u ON u.uid = h.numero_utilisateur
               WHERE h.numero_nc = ?
               ORDER BY h.numero_modif""",
            (numero_nc,),
        )

    # ---------- UPDATE ----------
    def changer_statut_lot(self, numero_lot: int, statut: str) -> None:
        """Change le statut d'un lot (libre, quarantaine, libere, detruit)."""
        self._ecrire("UPDATE lots SET statut = ? WHERE numero_lot = ?", (statut, numero_lot))

    def enregistrer_analyse(self, numero_nc: int, analyse_impact: str, cause_racine: str) -> None:
        """Le technicien documente l'impact et la cause racine (statut « en analyse »)."""
        self._ecrire(
            """UPDATE non_conformites
               SET analyse_impact = ?, cause_racine = ?, statut = 'en analyse'
               WHERE numero_nc = ?""",
            (analyse_impact, cause_racine, numero_nc),
        )

    def enregistrer_decision(self, numero_nc: int, criticite: str, decision: str) -> None:
        """La responsable AQ fixe la criticité et la décision (statut « décision prise »)."""
        self._ecrire(
            """UPDATE non_conformites
               SET criticite = ?, decision = ?, statut = 'décision prise'
               WHERE numero_nc = ?""",
            (criticite, decision, numero_nc),
        )

    def cloturer_nc(self, numero_nc: int, date_cloture: str) -> None:
        """La responsable AQ clôture la NC (statut « clôturée » + date de clôture)."""
        self._ecrire(
            "UPDATE non_conformites SET statut = 'clôturée', date_cloture = ? WHERE numero_nc = ?",
            (date_cloture, numero_nc),
        )

    def valider_efficacite(self, numero_capa: int) -> None:
        """Marque une CAPA comme efficace (vérification faite)."""
        self._ecrire("UPDATE capas SET efficacite_verifiee = 1 WHERE numero_capa = ?", (numero_capa,))