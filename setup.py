from src.models.database import Database

import json 

db = Database()
db.setup()

# Pas de compte par défaut (un mot de passe "admin" serait une faille de sécurité).
# Les comptes se créent avec le bouton « S'inscrire », puis le rôle se donne avec :
#   py definir_role.py <email> responsable_aq

# Réinitialiser la session fichier
data = {
    "email": ""
}

with open("session.json", 'w') as outfile:
    json.dump(data, outfile)