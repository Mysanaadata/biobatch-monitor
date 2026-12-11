"""Vue Conclusion : réponse à la problématique, limites et perspectives (couche View du MVC)."""
import streamlit as st

from src.controllers.dashboard_controller import DashboardController


@st.cache_data
def charger_recap():
    """Récapitulatif des 100 lots (pénicilline finale, statut), calculé une seule fois."""
    controller = DashboardController()
    return controller.calculer_recap(controller.get_toutes_mesures())


def load_view():
    """Présente les résultats de l'analyse, leurs limites et les pistes d'amélioration."""
    st.title("Conclusion")
    st.markdown(
        "**Question de départ.** Peut-on repérer les lots en dérive à partir du pH et de la "
        "température, et ces dérives sont-elles associées à une baisse de production ?"
    )

    # ---------- 1. Résultats en chiffres ----------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Pénicilline médiane — conformes", "27,9 g/L")
    col2.metric("Pénicilline médiane — en dérive", "11,1 g/L")
    col3.metric("Mann-Whitney", "p = 0,006")
    col4.metric("Lots en dérive détectés", "10 / 10")

    # ---------- 2. Graphique + ce que l'on retient ----------
    gauche, droite = st.columns([3, 2])
    with gauche:
        st.plotly_chart(DashboardController().graphique_impact(charger_recap()))
    with droite:
        st.subheader("Ce que l'on retient")
        st.markdown(
            "- **Production** : pénicilline médiane plus basse dans les lots en dérive (lien observé, pas une cause prouvée).\n"
            "- **Sur les 2 paramètres étudiés**, la température s'écarte le plus : hors zone 24 % du temps contre 8 % "
            "(pH : 19 % contre 9 %).\n"
            "- **Règle de détection** : sensibilité 100 %, spécificité 82 % (16 fausses alertes), seuils testés sur les mêmes lots.\n"
            "- **Démarche qualité** : chaque écart devient une NC tracée, de la déclaration à la clôture."
        )

    # ---------- 3. Limites et perspectives ----------
    gauche, droite = st.columns(2)
    with gauche:
        st.subheader("Limites")
        st.markdown(
            "- Données simulées\n"
            "- 10 lots en dérive seulement\n"
            "- Seuils testés sur les mêmes lots : résultat optimiste\n"
            "- D'autres facteurs peuvent expliquer les défauts (aération, alimentation en sucre)\n"
            "- Règle à valider avant tout usage en production (BPF)"
        )
    with droite:
        st.subheader("Perspectives")
        st.markdown(
            "- Contrôle en cours de procédé, pour corriger la dérive à temps\n"
            "- Débits de refroidissement et de chauffage (Fc, Fh)\n"
            "- Causes racines les plus fréquentes, pour orienter les CAPA\n"
            "- Apprentissage automatique pour réduire les fausses alertes"
        )

    st.info("Ce projet relie six années d'expérience en contrôle qualité et l'analyse de données : "
            "la donnée ne remplace pas la décision qualité, elle permet de la prendre plus tôt et de la tracer.")
