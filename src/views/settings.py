"""Vue Paramètres : compte, mot de passe et suppression du compte (couche View du MVC)."""
import streamlit as st

from src.controllers.nc_controller import NcController
from src.controllers.settings_controller import LONGUEUR_MIN_MOT_DE_PASSE, SettingsController
from src.router import redirect

ROLES = {"technicien": "Technicien(ne) contrôle qualité", "responsable_aq": "Responsable Assurance Qualité"}


def afficher_resultat(resultat: dict) -> None:
    """Affiche le message du controller (vert si succès, rouge sinon)."""
    if resultat["success"]:
        st.success(resultat["message"])
    else:
        st.error(resultat["message"])


def load_view():
    """Page Paramètres : 3 sections (mon compte, mot de passe, suppression)."""
    utilisateur = NcController().get_utilisateur_connecte()
    if utilisateur is None:
        st.warning("Connectez-vous pour accéder à vos paramètres.")
        return
    controller = SettingsController()

    st.title("Paramètres")

    # ---------- 1. READ : mon compte ----------
    st.subheader("Mon compte")
    col1, col2 = st.columns(2)
    col1.text_input("E-mail", utilisateur["email"], disabled=True)
    col2.text_input("Rôle", ROLES.get(utilisateur["role"], utilisateur["role"]), disabled=True)
    st.caption("Données personnelles conservées : votre e-mail, votre rôle et l'empreinte "
               "de votre mot de passe (jamais le mot de passe en clair).")

    # ---------- 2. UPDATE : changer le mot de passe ----------
    st.subheader("Changer mon mot de passe")
    with st.form("form_mot_de_passe", clear_on_submit=True):
        ancien = st.text_input("Mot de passe actuel", type="password")
        nouveau = st.text_input("Nouveau mot de passe", type="password",
                                help=f"Au moins {LONGUEUR_MIN_MOT_DE_PASSE} caractères.")
        confirmation = st.text_input("Confirmer le nouveau mot de passe", type="password")
        if st.form_submit_button("Modifier le mot de passe"):
            afficher_resultat(controller.changer_mot_de_passe(utilisateur, ancien, nouveau, confirmation))

    # ---------- 3. DELETE : supprimer mon compte (RGPD) ----------
    st.subheader("Supprimer mon compte")
    with st.expander("⚠️ Droit à l'effacement (RGPD)"):
        st.markdown(
            "- Si vous n'avez déclaré **aucune NC**, votre compte est **supprimé définitivement**.\n"
            "- Si vous avez des **NC ou des modifications tracées**, votre compte est **anonymisé** : "
            "votre e-mail est effacé, mais les données qualité restent tracées (exigence BPF)."
        )
        with st.form("form_suppression"):
            confirme = st.checkbox("Je confirme vouloir supprimer mon compte.")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Supprimer mon compte"):
                resultat = controller.supprimer_compte(utilisateur, confirme, mot_de_passe)
                afficher_resultat(resultat)
                if resultat["success"]:
                    redirect("login", reload=True)