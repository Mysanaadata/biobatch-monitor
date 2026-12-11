"""Vue Accueil : présentation de BioBatch Monitor (couche View du MVC)."""
import streamlit as st

from src.controllers.dashboard_controller import DashboardController
from src.controllers.home_controller import HomeController


@st.cache_data
def charger_recap():
    """Récapitulatif des 100 lots (statut réel + détection), calculé une seule fois."""
    controller = DashboardController()
    return controller.calculer_recap(controller.get_toutes_mesures())


def load_view():
    """Présente le contexte, la solution, les chiffres clés et la répartition des lots."""
    controller = HomeController()
    chiffres = controller.get_chiffres()

    # ---------- 1. Titre ----------
    st.title("BioBatch Monitor")
    st.subheader("Suivi des lots de fermentation et gestion des non-conformités")

    gauche, droite = st.columns([3, 2])

    # ---------- 2. Contexte, solution et chiffres clés ----------
    with gauche:
        st.markdown(
            "**Le contexte.** Pendant la fermentation de la pénicilline, une dérive du pH ou de la "
            "température peut réduire le rendement et conduire à une non-conformité, voire au rejet du lot."
        )
        st.markdown(
            "**La solution.** BioBatch Monitor aide à repérer les lots qui s'écartent d'un profil "
            "de référence et permet de suivre la non-conformité jusqu'à sa clôture : investigation, "
            "décision qualité et CAPA."
        )
        col1, col2, col3 = st.columns(3)
        col1.metric("Lots suivis", chiffres["nb_lots"])
        col2.metric("Lots en quarantaine", chiffres["nb_quarantaine"])
        col3.metric("NC en cours", chiffres["nb_nc_ouvertes"])
        st.caption("Seuls les lots ayant fait l'objet d'une NC sont mis en quarantaine.")

    # ---------- 3. Graphique : répartition des lots ----------
    with droite:
        st.plotly_chart(controller.graphique_repartition(charger_recap()))

    # ---------- 4. Mode d'emploi ----------
    st.subheader("Comment utiliser l'application")
    st.markdown(
        "1. **Jeu de données** : les lots et leurs données de procédé\n"
        "2. **Analyse** : les écarts et leur lien avec le rendement\n"
        "3. **Non-conformités** : déclaration, investigation, décision qualité, CAPA\n"
        "4. **Conclusion** : résultats, limites et perspectives"
    )
    st.caption("Données simulées à des fins pédagogiques (IndPenSim). Aucune donnée industrielle "
               "ou confidentielle n'est utilisée.")
