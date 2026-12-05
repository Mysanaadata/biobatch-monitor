"""Vue Non-conformités : déclarer, suivre et traiter les NC (couche View du MVC)."""
from datetime import date

import streamlit as st

from src.controllers.dashboard_controller import PARAMETRES
from src.controllers.nc_controller import CRITICITES, DECISIONS, TYPES_CAPA, NcController

STATUTS = ["Toutes", "ouverte", "en analyse", "décision prise", "clôturée"]

# Noms des colonnes affichés dans la liste des NC
NOMS_COLONNES = {
    "numero_nc": "N° NC", "date_ouverture": "Ouverture", "numero_lot": "Lot",
    "statut_lot": "Statut du lot", "parametre_derive": "Paramètre", "description": "Description",
    "analyse_impact": "Analyse d'impact", "cause_racine": "Cause racine", "criticite": "Criticité",
    "decision": "Décision", "statut": "Statut NC", "date_cloture": "Clôture", "declarant": "Déclarant",
}


def afficher_resultat(resultat: dict) -> None:
    """Affiche le message renvoyé par le controller (vert si succès, rouge sinon)."""
    if resultat["success"]:
        st.success(resultat["message"])
    else:
        st.error(resultat["message"])


def load_view():
    """Page des non-conformités : 3 onglets (déclarer, lister, traiter)."""
    controller = NcController()
    utilisateur = controller.get_utilisateur_connecte()
    if utilisateur is None:
        st.warning("Connectez-vous pour accéder aux non-conformités.")
        return
    est_aq = controller.est_aq(utilisateur)

    st.title("Non-conformités")
    role = "Responsable Assurance Qualité" if est_aq else "Technicien(ne) contrôle qualité"
    st.caption(f"Connecté(e) : {utilisateur['email']} — rôle : {role}")

    onglet1, onglet2, onglet3 = st.tabs(["➕ Déclarer une NC", "📋 Liste des NC", "🛠️ Traiter une NC"])

    # ---------- 1. CREATE : déclarer une NC ----------
    with onglet1:
        with st.form("form_declarer", clear_on_submit=True):
            numero_lot = st.number_input("Numéro du lot", min_value=1, max_value=100, step=1)
            parametre = st.selectbox("Paramètre en dérive", list(PARAMETRES),
                                     format_func=lambda c: PARAMETRES[c][0])
            description = st.text_area("Description de l'écart constaté", max_chars=1000)
            envoyer = st.form_submit_button("Déclarer la NC")
        if envoyer:
            afficher_resultat(controller.declarer_nc(utilisateur, numero_lot, parametre, description))

    # ---------- 2. READ : liste des NC ----------
    with onglet2:
        filtre = st.radio("Statut", STATUTS, horizontal=True)
        ncs = controller.get_ncs(filtre)
        if ncs.empty:
            st.info("Aucune non-conformité pour ce statut.")
        else:
            st.dataframe(ncs.rename(columns=NOMS_COLONNES), hide_index=True)

    # ---------- 3. UPDATE : traiter une NC ----------
    with onglet3:
        ncs = controller.get_ncs()
        a_traiter = ncs[ncs["statut"] != "clôturée"]
        if a_traiter.empty:
            st.info("Aucune non-conformité à traiter.")
            return

        numero_nc = st.selectbox("Choisir une NC", a_traiter["numero_nc"],
                                 format_func=lambda n: f"NC n° {n}")
        nc = a_traiter[a_traiter["numero_nc"] == numero_nc].iloc[0].to_dict()
        st.markdown(f"**Lot {nc['numero_lot']}** (statut du lot : {nc['statut_lot']}) — "
                    f"paramètre : {PARAMETRES[nc['parametre_derive']][0]} — statut de la NC : **{nc['statut']}**")
        st.write(f"Description : {nc['description']}")

        # 3a. Analyse (technicien ou AQ)
        st.subheader("1. Analyse d'impact et cause racine")
        with st.form("form_analyse"):
            analyse = st.text_area("Analyse d'impact", value=nc["analyse_impact"] or "")
            cause = st.text_area("Cause racine", value=nc["cause_racine"] or "")
            if st.form_submit_button("Enregistrer l'analyse"):
                afficher_resultat(controller.documenter_analyse(numero_nc, analyse, cause))

        if not est_aq:
            st.info("La décision, les CAPA et la clôture sont réservées à la responsable Assurance Qualité.")
            return

        # 3b. Décision (AQ)
        st.subheader("2. Criticité et décision (AQ)")
        with st.form("form_decision"):
            criticite = st.selectbox("Criticité", CRITICITES,
                                     index=CRITICITES.index(nc["criticite"]) if nc["criticite"] in CRITICITES else 0)
            liste_decisions = list(DECISIONS)
            decision = st.selectbox("Décision", liste_decisions,
                                    index=liste_decisions.index(nc["decision"]) if nc["decision"] in DECISIONS else 0)
            if st.form_submit_button("Enregistrer la décision"):
                afficher_resultat(controller.decider(utilisateur, numero_nc, criticite, decision))

        # 3c. CAPA (AQ)
        st.subheader("3. Actions correctives et préventives (CAPA)")
        capas = controller.get_capas(numero_nc)
        if not capas.empty:
            st.dataframe(capas, hide_index=True)
            non_verifiees = capas[capas["efficacite_verifiee"] == 0]
            if not non_verifiees.empty:
                numero_capa = st.selectbox("CAPA dont l'efficacité est vérifiée", non_verifiees["numero_capa"],
                                           format_func=lambda n: f"CAPA n° {n}")
                if st.button("Valider l'efficacité"):
                    afficher_resultat(controller.valider_efficacite(utilisateur, numero_capa))

        with st.form("form_capa", clear_on_submit=True):
            description_capa = st.text_area("Description de l'action", max_chars=1000)
            type_capa = st.selectbox("Type", TYPES_CAPA)
            echeance = st.date_input("Date d'échéance", min_value=date.today())
            if st.form_submit_button("Ajouter la CAPA"):
                afficher_resultat(controller.ajouter_capa(utilisateur, numero_nc, description_capa,
                                                          type_capa, echeance))

        # 3d. Clôture (AQ)
        st.subheader("4. Clôture")
        if st.button("Clôturer la NC"):
            afficher_resultat(controller.cloturer(utilisateur, nc))