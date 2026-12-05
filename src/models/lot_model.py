"""Accès aux données des lots et des mesures (couche Model du MVC)."""
import sqlite3
import pandas as pd

from src.models.database import DB_PATH


class LotModel:
    """Lit les lots et leurs mesures dans la base SQLite."""

    def get_lots(self) -> pd.DataFrame:
        """Renvoie un tableau avec une ligne par lot : durée, statut, dérive (0/1)."""
        con = sqlite3.connect(DB_PATH)
        query = """
            SELECT l.numero_lot, l.duree_h, l.statut,
                   MAX(m.indicateur_derive) AS en_derive
            FROM lots AS l
            JOIN mesures AS m ON m.numero_lot = l.numero_lot
            GROUP BY l.numero_lot
            ORDER BY l.numero_lot
        """
        df = pd.read_sql_query(query, con)
        con.close()
        return df

    def get_mesures(self, numero_lot: int) -> pd.DataFrame:
        """Renvoie toutes les mesures d'un lot, triées par temps."""
        con = sqlite3.connect(DB_PATH)
        query = """
            SELECT temps_h, ph, temperature, oxygene, penicilline
            FROM mesures
            WHERE numero_lot = ?
            ORDER BY temps_h
        """
        df = pd.read_sql_query(query, con, params=(numero_lot,))
        con.close()
        return df
    
    def get_toutes_mesures(self) -> pd.DataFrame:
        """Renvoie les mesures de tous les lots (pour construire le profil normal)."""
        con = sqlite3.connect(DB_PATH)
        query = """
            SELECT numero_lot, temps_h, ph, temperature, oxygene, penicilline, indicateur_derive
            FROM mesures
            ORDER BY numero_lot, temps_h
        """
        df = pd.read_sql_query(query, con)
        con.close()
        return df