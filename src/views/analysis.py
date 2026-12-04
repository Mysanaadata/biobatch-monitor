"""Vue Analyse : tableau de bord des lots (couche View du MVC)."""
import streamlit as st

from src.controllers.dashboard_controller import DashboardController, PARAMETRES


def load_view():
    """Affiche les indicateurs, le choix du lot et les 4 graphiques."""
    controller = DashboardController()

    st.title("Tableau de bord des lots")
    st.caption("Suivi des paramètres critiques des lots de fermentation (données simulées IndPenSim).")

    # ---------- 1. Indicateurs clés (KPI) ----------
    lots = controller.get_lots()
    kpi = controller.get_indicateurs(lots)

    col1, col2, col3 = st.columns(3)
    col1.metric("Nombre de lots", kpi["nb_lots"])
    col2.metric("Lots en dérive", kpi["nb_derive"])
    col3.metric("Durée moyenne (h)", kpi["duree_moyenne"])

    st.divider()

    # ---------- 2. Choix du lot ----------
    numero_lot = st.selectbox("Choisir un lot", lots["numero_lot"])

    lot = lots[lots["numero_lot"] == numero_lot].iloc[0]
    if lot["en_derive"] == 1:
        st.error(f"Lot {numero_lot} : dérive détectée. Une non-conformité doit être ouverte.")
    else:
        st.success(f"Lot {numero_lot} : aucun écart détecté.")

    # ---------- 3. Graphiques (2 lignes de 2) ----------
    mesures = controller.get_mesures(numero_lot)

    zones = st.columns(2) + st.columns(2)
    for zone, colonne in zip(zones, PARAMETRES):
        zone.plotly_chart(controller.graphique_parametre(mesures, colonne))