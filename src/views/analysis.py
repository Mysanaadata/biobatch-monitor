"""Vue Analyse : suivi des lots de fermentation (couche View du MVC)."""
import streamlit as st

from src.controllers.dashboard_controller import (
    DashboardController, SEUIL_PH, SEUIL_TEMPERATURE,
)

# Noms des colonnes affichés dans le tableau récapitulatif
NOMS_COLONNES = {
    "statut": "Statut réel",
    "duree_h": "Durée (h)",
    "penicilline_finale": "Pénicilline finale (g/L)",
    "hors_zone_ph": "% hors zone pH",
    "hors_zone_temperature": "% hors zone température",
    "detection": "Détection",
}


@st.cache_data
def charger_donnees():
    """Charge les mesures et calcule le récapitulatif une seule fois (mise en cache)."""
    controller = DashboardController()
    mesures = controller.get_toutes_mesures()
    return mesures, controller.calculer_recap(mesures)


@st.cache_data
def charger_reference(colonne: str):
    """Calcule la zone normale d'un paramètre une seule fois (mise en cache)."""
    mesures, _ = charger_donnees()
    return DashboardController().calculer_reference(mesures, colonne)


def load_view():
    """Page de suivi : indicateurs, récapitulatif, contrôle d'un lot, vue d'ensemble, impact."""
    controller = DashboardController()
    mesures, recap = charger_donnees()
    kpi = controller.get_indicateurs(recap)

    st.title("Suivi des lots de fermentation")
    st.caption(f"Règle de détection : un lot est en alerte si sa température est hors de la zone "
               f"normale plus de {SEUIL_TEMPERATURE} % du temps, ou son pH plus de {SEUIL_PH} % du temps. "
               "Zone normale = 90 % des lots conformes (données simulées IndPenSim).")

    # ---------- 1. Les 4 indicateurs clés ----------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Nombre de lots", kpi["nb_lots"])
    col2.metric("Lots non conformes (réel)", kpi["nb_defauts"])
    col3.metric("Lots en alerte", kpi["nb_alertes"])
    col4.metric("Fausses alertes", kpi["nb_fausses_alertes"])
    st.caption("⚠️ Limite : seuils choisis et évalués sur les mêmes 100 lots : résultat optimiste.")

    onglet1, onglet2, onglet3, onglet4 = st.tabs(
        ["📋 Récapitulatif", "🔍 Contrôle d'un lot", "📊 Vue d'ensemble", "🧪 Impact qualité"])

    # ---------- 2. Tableau récapitulatif avec filtre ----------
    with onglet1:
        filtre = st.radio("Afficher", ["Tous", "Alerte", "Non conforme", "Fausses alertes"], horizontal=True)
        tableau = controller.filtrer_recap(recap, filtre)
        st.dataframe(tableau.rename(columns=NOMS_COLONNES))
        st.caption(f"{len(tableau)} lot(s) affiché(s).")

    # ---------- 3. Contrôle d'un lot ----------
    with onglet2:
        numero_lot = int(st.selectbox("Choisir un lot", recap.index))
        info = recap.loc[numero_lot]

        if info["detection"] == "Alerte":
            st.error(f"⚠️ ALERTE — Lot {numero_lot} : ouvrir une non-conformité.")
        else:
            st.success(f"✅ OK — Lot {numero_lot} : aucun écart significatif détecté.")

        c1, c2, c3 = st.columns(3)
        c1.metric("Statut réel", info["statut"])
        c2.metric("Détection", info["detection"])
        c3.metric("Pénicilline finale (g/L)", info["penicilline_finale"])

        for colonne in ["ph", "temperature"]:
            fig = controller.graphique_profil(mesures, charger_reference(colonne), colonne, numero_lot)
            st.plotly_chart(fig)
            st.caption(f"{info[f'hors_zone_{colonne}']} % du temps hors de la zone normale.")

    # ---------- 4. Vue d'ensemble des 100 lots ----------
    with onglet3:
        st.plotly_chart(controller.graphique_barres(recap, "temperature", SEUIL_TEMPERATURE))
        st.plotly_chart(controller.graphique_barres(recap, "ph", SEUIL_PH))

        st.subheader("Validation de la règle de détection")
        st.dataframe(controller.tableau_validation(recap))
        st.caption(f"{kpi['nb_defauts_trouves']} lots non conformes détectés sur {kpi['nb_defauts']}, "
                   f"{kpi['nb_fausses_alertes']} fausses alertes sur "
                   f"{kpi['nb_lots'] - kpi['nb_defauts']} lots conformes. "
                   "Limite : seuils choisis et testés sur les mêmes lots (résultat optimiste).")

    # ---------- 5. Impact qualité ----------
    with onglet4:
        st.plotly_chart(controller.graphique_impact(recap))
        resultat = controller.tester_impact(recap)
        st.write(f"Pénicilline finale médiane : **{resultat['mediane_conformes']} g/L** (lots conformes) "
                 f"contre **{resultat['mediane_derives']} g/L** (lots non conformes).")
        st.write(f"Test de Mann-Whitney : p = {resultat['p_value']} "
                 "(inférieur à 0,05 : il est peu probable que la différence soit due au hasard).")