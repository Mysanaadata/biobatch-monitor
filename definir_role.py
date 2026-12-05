"""Administration : attribuer un rôle à un utilisateur.

Usage : py definir_role.py <email> <role>
Rôles : technicien, responsable_aq
"""
import sys

from src.models.database import Database

ROLES = ["technicien", "responsable_aq"]

if len(sys.argv) != 3 or sys.argv[2] not in ROLES:
    print("Usage : py definir_role.py <email> <technicien|responsable_aq>")
    sys.exit(1)

email, role = sys.argv[1], sys.argv[2]
db = Database()
curseur = db.execute("UPDATE users SET role = ? WHERE email = ?", (role, email))
db.commit()

if curseur.rowcount == 1:
    print(f"Rôle « {role} » attribué à {email}.")
else:
    print(f"Aucun compte trouvé pour {email}.")