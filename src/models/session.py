import hashlib
from src.models.database import Database
import time
import json

class Session:
    """Gère la connexion et l'inscription d'un utilisateur (couche Model du MVC)."""

    def __init__(self, email, password) -> None:
        self.logged : bool = False
        self.email : str = email
        self._password : str = password

    def hash(self) -> str:
        """Transforme le mot de passe en empreinte SHA-256 (jamais stocké en clair)."""
        return hashlib.sha256(self._password.encode(encoding="utf-32")).hexdigest()

    def exist(self) -> bool:
        """Vérifie si le couple email / mot de passe existe dans la base."""
        db = Database()
        # Requête paramétrée : les "?" protègent contre l'injection SQL
        res = db.execute("SELECT uid FROM users WHERE password = ? AND email = ?",
                         (self.hash(), self.email))
        return res.fetchone() is not None

    def getUID(self):
        """Renvoie l'identifiant (uid) de l'utilisateur."""
        db = Database()
        res = db.execute("SELECT uid FROM users WHERE password = ? AND email = ?",
                         (self.hash(), self.email))
        return res.fetchone()[0]

    def login(self):
        """Connecte l'utilisateur et enregistre la connexion dans les logs."""
        if self.exist():
            db = Database()
            db.execute("INSERT INTO logs (uid, action, value) VALUES (?, ?, ?)",
                       (self.getUID(), "logged", int(time.time())))
            db.commit()
            self.logged = True
        else:
            print("User doesn't exist in DB")

    def signin(self):
        """Crée un nouveau compte si l'email n'est pas déjà utilisé."""
        if not self.exist():
            db = Database()
            db.execute("INSERT INTO users (email, password) VALUES (?, ?)",
                       (self.email, self.hash()))
            db.commit()
            print("User has been created")
            return True
        else:
            print("User already exists in DB")
            return False

    def persist(self):
        """Sauvegarde l'email de l'utilisateur connecté dans session.json."""
        data = {
                "email" : self.email
        }
        with open("session.json", 'w') as outfile:
            json.dump(data, outfile)