"""Tests unitaires de BioBatch Monitor.

Chaque test tourne sur une base SQLite TEMPORAIRE, créée puis supprimée :
la vraie base (data/users.db) n'est jamais touchée.
Lancement : py -m unittest tests/test_database.py
"""
import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from src.models import database, nc_model
from src.models.database import Database
from src.models.session import Session
from src.controllers.nc_controller import NcController

EMAIL_TECH = "tech.test@biobatch.demo"
EMAIL_AQ = "aq.test@biobatch.demo"
DESCRIPTION = "Température hors de la zone normale pendant 34,5 % de la durée du lot."


class TestBioBatch(unittest.TestCase):
    """Vérifie la base de données, la sécurité et les règles métier des NC."""

    # ---------- Préparation : une base neuve pour chaque test ----------
    def setUp(self):
        dossier = tempfile.mkdtemp()
        self.chemin_base = os.path.join(dossier, "test.db")
        # On redirige toutes les connexions vers la base temporaire
        self.patchs = [patch.object(database, "DB_PATH", self.chemin_base),
                       patch.object(nc_model, "DB_PATH", self.chemin_base)]
        for p in self.patchs:
            p.start()

        Database().setup()
        db = Database()
        db.execute("INSERT INTO lots (numero_lot, statut) VALUES (?, ?)", (95, "libre"))
        db.commit()
        Session(EMAIL_TECH, "MotDePasse-Tech1").signin()
        Session(EMAIL_AQ, "MotDePasse-AQ1").signin()
        db.execute("UPDATE users SET role = ? WHERE email = ?", ("responsable_aq", EMAIL_AQ))
        db.commit()

        self.controller = NcController()
        self.tech = self.controller.model.get_utilisateur(EMAIL_TECH)
        self.aq = self.controller.model.get_utilisateur(EMAIL_AQ)

    def tearDown(self):
        for p in self.patchs:
            p.stop()

    def _declarer_nc(self) -> dict:
        """Déclare une NC valide sur le lot 95 et la renvoie."""
        self.controller.declarer_nc(self.tech, 95, "temperature", DESCRIPTION)
        return self.controller.get_ncs().iloc[0].to_dict()

    # ---------- 1. Base de données ----------
    def test_execute(self):
        """La base répond à une requête simple."""
        res = Database().execute("SELECT * FROM users")
        self.assertIsNotNone(res)

    def test_requete_parametree(self):
        """Une requête avec « ? » insère et relit la bonne ligne (protection injection SQL)."""
        db = Database()
        db.execute("INSERT INTO users (email, password) VALUES (?, ?)", ("x@test.fr", "abc"))
        db.commit()
        ligne = db.execute("SELECT email FROM users WHERE email = ?", ("x@test.fr",)).fetchone()
        self.assertEqual(ligne[0], "x@test.fr")

    def test_injection_sql_sans_effet(self):
        """Une tentative d'injection SQL dans l'e-mail ne permet pas de se connecter."""
        session = Session("' OR '1'='1", "nimporte")
        session.login()
        self.assertFalse(session.logged)

    # ---------- 2. Sécurité du mot de passe ----------
    def test_mot_de_passe_jamais_en_clair(self):
        """Le mot de passe est stocké sous forme d'empreinte SHA-256 (64 caractères)."""
        stocke = Database().execute("SELECT password FROM users WHERE email = ?",
                                    (EMAIL_TECH,)).fetchone()[0]
        self.assertNotEqual(stocke, "MotDePasse-Tech1")
        self.assertEqual(len(stocke), 64)

    # ---------- 3. Règles métier des NC ----------
    def test_description_trop_courte_refusee(self):
        """Une description de moins de 10 caractères est refusée."""
        resultat = self.controller.declarer_nc(self.tech, 95, "temperature", "court")
        self.assertFalse(resultat["success"])

    def test_declaration_met_le_lot_en_quarantaine(self):
        """Déclarer une NC bloque le lot (statut « quarantaine »)."""
        nc = self._declarer_nc()
        self.assertEqual(nc["statut"], "ouverte")
        self.assertEqual(nc["statut_lot"], "quarantaine")

    def test_technicien_ne_peut_pas_decider(self):
        """Seule la responsable AQ peut fixer la criticité et la décision."""
        nc = self._declarer_nc()
        resultat = self.controller.decider(self.tech, nc, "majeure", "Destruction du lot")
        self.assertFalse(resultat["success"])

    # ---------- 4. Piste d'audit (BPF, Annexe 11) ----------
    def test_modification_sans_motif_refusee(self):
        """Modifier une analyse déjà saisie sans motif est refusé ; avec motif, c'est tracé."""
        nc = self._declarer_nc()
        self.controller.documenter_analyse(self.tech, nc, "Analyse d'impact initiale.",
                                           "Cause racine initiale.")
        nc = self.controller.get_ncs().iloc[0].to_dict()

        sans_motif = self.controller.documenter_analyse(self.tech, nc, "Analyse d'impact corrigée.",
                                                        "Cause racine initiale.")
        self.assertFalse(sans_motif["success"])

        avec_motif = self.controller.documenter_analyse(self.tech, nc, "Analyse d'impact corrigée.",
                                                        "Cause racine initiale.",
                                                        "Correction après relecture")
        self.assertTrue(avec_motif["success"])
        historique = self.controller.get_historique(nc["numero_nc"])
        self.assertEqual(len(historique), 3)  # 2 premières saisies + 1 modification

    def test_trace_impossible_a_supprimer(self):
        """Le trigger SQL empêche de supprimer ou de modifier une trace de l'historique."""
        nc = self._declarer_nc()
        self.controller.documenter_analyse(self.tech, nc, "Analyse d'impact initiale.",
                                           "Cause racine initiale.")
        con = sqlite3.connect(self.chemin_base)
        with self.assertRaises(sqlite3.DatabaseError):
            con.execute("DELETE FROM historique_modifications")
        with self.assertRaises(sqlite3.DatabaseError):
            con.execute("UPDATE historique_modifications SET motif = 'falsifié'")
        con.close()


if __name__ == "__main__":
    unittest.main()
