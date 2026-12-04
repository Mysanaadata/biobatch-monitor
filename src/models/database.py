import sqlite3

DB_PATH = "data/users.db"

class Database:
    """Accès à la base SQLite (couche Model du MVC)."""

    def __init__(self) -> None:
        self.__db = sqlite3.connect(DB_PATH)
        # SQLite ne vérifie pas les clés étrangères par défaut : on l'active
        self.__db.execute("PRAGMA foreign_keys = ON")

    def setup(self):
        """Crée toutes les tables du MPD si elles n'existent pas encore."""
        self.execute("""CREATE TABLE IF NOT EXISTS users(
            uid INTEGER PRIMARY KEY AUTOINCREMENT,
            email VARCHAR(100) UNIQUE NOT NULL,
            password VARCHAR(64) NOT NULL)""")
        # Ajoute la colonne "role" si elle n'existe pas (base déjà créée avant)
        try:
            self.execute("ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'technicien'")
        except sqlite3.OperationalError:
            pass  # la colonne existe déjà

        self.execute("""CREATE TABLE IF NOT EXISTS logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid INTEGER REFERENCES users(uid),
            action VARCHAR(50),
            value VARCHAR(50))""")

        self.execute("""CREATE TABLE IF NOT EXISTS lots(
            numero_lot INTEGER PRIMARY KEY,
            date_debut DATE,
            duree_h REAL,
            statut VARCHAR(20) NOT NULL DEFAULT 'libre'
                CHECK (statut IN ('libre', 'quarantaine', 'libere', 'detruit')))""")

        self.execute("""CREATE TABLE IF NOT EXISTS mesures(
            numero_mesure INTEGER PRIMARY KEY AUTOINCREMENT,
            temps_h REAL, penicilline REAL, ph REAL, temperature REAL,
            oxygene REAL, volume REAL, indicateur_derive INTEGER,
            numero_lot INTEGER NOT NULL REFERENCES lots(numero_lot))""")

        self.execute("""CREATE TABLE IF NOT EXISTS non_conformites(
            numero_nc INTEGER PRIMARY KEY AUTOINCREMENT,
            date_ouverture DATE NOT NULL,
            parametre_derive VARCHAR(50),
            description TEXT,
            analyse_impact TEXT,
            cause_racine TEXT,
            criticite VARCHAR(10) CHECK (criticite IN ('mineure', 'majeure', 'critique')),
            decision VARCHAR(50),
            statut VARCHAR(30) NOT NULL DEFAULT 'ouverte',
            date_cloture DATE,
            numero_lot INTEGER NOT NULL REFERENCES lots(numero_lot),
            numero_utilisateur INTEGER NOT NULL REFERENCES users(uid))""")

        self.execute("""CREATE TABLE IF NOT EXISTS capas(
            numero_capa INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            type VARCHAR(12) CHECK (type IN ('corrective', 'preventive')),
            date_echeance DATE,
            efficacite_verifiee INTEGER NOT NULL DEFAULT 0,
            numero_nc INTEGER NOT NULL REFERENCES non_conformites(numero_nc))""")

        # Sécurité : supprime l'ancien compte "admin" créé avec un mot de passe en clair
        self.execute("DELETE FROM users WHERE email = ?", ("admin",))
        self.commit()

    def execute(self, query: str, params: tuple = ()):
        """Exécute une requête SQL paramétrée (protection contre l'injection SQL)."""
        return self.__db.execute(query, params)

    def commit(self):
        return self.__db.commit()

    def close(self):
        self.__db.close()