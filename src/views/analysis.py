"""Vue Analyse : suivi des lots de fermentation (couche View du MVC)."""
import streamlit as st

from src.controllers.dashboard_controller import (
    DashboardController, SEUIL_PH, SEUIL_TEMPERATURE,
)

# Noms des colonnes affichés dans le tableau récapitulatif
NOMS_COLONNES = {
    "statut": "Statut de référence",
    "duree_h": "Durée (h)",
    "penicilline_finale": "Pénicilline finale (g/L)",
    "hors_zone_ph": "pH : % du temps hors zone",
    "hors_zone_temperature": "Température : % du temps hors zone",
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
               "Zone normale : intervalle qui contient, à chaque instant, 90 % des lots conformes "
               "(du 5e au 95e percentile). Données simulées IndPenSim.")

    # ---------- 1. Les 4 indicateurs clés ----------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Nombre de lots", kpi["nb_lots"])
    col2.metric("Lots en dérive (référence simulée)", kpi["nb_defauts"])
    col3.metric("Lots en alerte", kpi["nb_alertes"])
    col4.metric("Fausses alertes", kpi["nb_fausses_alertes"])
    st.caption("⚠️ Limite : les seuils ont été choisis et évalués sur les mêmes 100 lots. "
               "Le résultat est donc optimiste.")

    onglet1, onglet2, onglet3, onglet4 = st.tabs(
        ["📋 Récapitulatif", "🔍 Contrôle d'un lot", "📊 Vue d'ensemble", "🧪 Impact sur la production"])

    # ---------- 2. Tableau récapitulatif avec filtre ----------
    with onglet1:
        filtre = st.radio("Afficher", ["Tous", "Alerte", "En dérive", "Fausses alertes"], horizontal=True)
        tableau = controller.filtrer_recap(recap, filtre)
        st.dataframe(tableau.rename(columns=NOMS_COLONNES).rename_axis("N° de lot"))
        pluriel = "s" if len(tableau) > 1 else ""
        st.caption(f"{len(tableau)} lot{pluriel} affiché{pluriel}.")

    # ---------- 3. Contrôle d'un lot ----------
    with onglet2:
        numero_lot = int(st.selectbox("Choisir un lot", recap.index, placeholder="Choisir un lot"))
        info = recap.loc[numero_lot]

        if info["detection"] == "Alerte":
            temp = str(info["hors_zone_temperature"]).replace(".", ",")
            ph = str(info["hors_zone_ph"]).replace(".", ",")
            st.error(f"⚠️ ALERTE — Lot {numero_lot} : critère d'alerte dépassé (température {temp} % "
                     f"du temps hors zone, pH {ph} %). Déclarer une NC.")
        else:
            st.success(f"✅ Conforme à la règle — Lot {numero_lot} : aucun critère d'alerte dépassé.")

        c1, c2, c3 = st.columns(3)
        c1.metric("Statut de référence (simulation)", info["statut"])
        c2.metric("Détection", info["detection"])
        c3.metric("Pénicilline finale (g/L)", str(info["penicilline_finale"]).replace(".", ","))

        for colonne in ["ph", "temperature"]:
            fig = controller.graphique_profil(mesures, charger_reference(colonne), colonne, numero_lot)
            st.plotly_chart(fig)
            valeur = str(info[f"hors_zone_{colonne}"]).replace(".", ",")
            st.caption(f"{valeur} % du temps hors de la zone normale.")

    # ---------- 4. Vue d'ensemble des 100 lots ----------
    with onglet3:
        st.plotly_chart(controller.graphique_barres(recap, "temperature", SEUIL_TEMPERATURE))
        st.plotly_chart(controller.graphique_barres(recap, "ph", SEUIL_PH))

        st.subheader("Validation de la règle de détection")
        st.dataframe(controller.tableau_validation(recap))
        nb_conformes = kpi["nb_lots"] - kpi["nb_defauts"]
        sensibilite = round(100 * kpi["nb_defauts_trouves"] / kpi["nb_defauts"])
        specificite = round(100 * (nb_conformes - kpi["nb_fausses_alertes"]) / nb_conformes)
        st.caption(f"{kpi['nb_defauts_trouves']} lots en dérive détectés sur {kpi['nb_defauts']} "
                   f"(sensibilité {sensibilite} %). {kpi['nb_fausses_alertes']} fausses alertes sur "
                   f"{nb_conformes} lots conformes (spécificité {specificite} %). "
                   "Limite : seuils choisis et testés sur les mêmes lots (résultat optimiste).")

    # ---------- 5. Impact sur la production ----------
    with onglet4:
        st.plotly_chart(controller.graphique_impact(recap))
        resultat = controller.tester_impact(recap)
        conformes = str(resultat["mediane_conformes"]).replace(".", ",")
        derives = str(resultat["mediane_derives"]).replace(".", ",")
        p_value = f"{resultat['p_value']:.3f}".replace(".", ",")
        st.write(f"Pénicilline finale médiane : **{conformes} g/L** (lots conformes) "
                 f"contre **{derives} g/L** (lots en dérive).")
        st.write(f"Test de Mann-Whitney : p = {p_value} (< 0,05). La différence entre les deux "
                 "groupes est statistiquement significative.")