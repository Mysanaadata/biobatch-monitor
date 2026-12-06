"""Vue Accueil : présentation de BioBatch Monitor (couche View du MVC)."""
import streamlit as st

from src.controllers.home_controller import HomeController


def load_view():
    """Présente le problème, la solution et les chiffres clés de l'application."""
    chiffres = HomeController().get_chiffres()

    # ---------- 1. Titre ----------
    st.title("BioBatch Monitor")
    st.subheader("Suivi des lots de fermentation et gestion des non-conformités")

    # ---------- 2. Le problème ----------
    st.markdown(
        "**Le problème.** Dans une fermentation industrielle de pénicilline, une dérive du pH "
        "ou de la température pendant le procédé peut réduire la production de pénicilline. "
        "Si elle n'est pas détectée pendant le procédé, le lot risque d'être rejeté sans que "
        "l'écart soit documenté."
    )

    # ---------- 3. La solution ----------
    st.markdown(
        "**La solution.** BioBatch Monitor compare chaque lot à un **profil normal** construit "
        "à partir des lots conformes, signale les lots en alerte, et permet de déclarer et "
        "traiter une **non-conformité (NC)** jusqu'à sa clôture : analyse d'impact, cause racine, "
        "décision sur le lot et actions correctives et préventives (CAPA)."
    )

    # ---------- 4. Chiffres clés (lus dans la base) ----------
    col1, col2, col3 = st.columns(3)
    col1.metric("Lots suivis", chiffres["nb_lots"])
    col2.metric("Lots en quarantaine", chiffres["nb_quarantaine"])
    col3.metric("NC en cours", chiffres["nb_nc_ouvertes"])
    st.caption("Seuls les lots pour lesquels une NC a été déclarée passent en quarantaine. "
               "Les lots en alerte de la règle de détection sont listés dans la page Analyse.")

    # ---------- 5. Mode d'emploi ----------
    st.subheader("Comment utiliser l'application")
    st.markdown(
        "1. **Jeu de données** : découvrir les 100 lots simulés et leur préparation.\n"
        "2. **Analyse** : repérer les lots en alerte et mesurer l'impact des dérives sur la production.\n"
        "3. **Non-conformités** : déclarer une NC, l'analyser, décider du devenir du lot et suivre les CAPA.\n"
        "4. **Conclusion** : les résultats, les limites et les pistes d'amélioration."
    )

    st.caption("Données publiques simulées (IndPenSim) — aucune donnée d'entreprise n'est utilisée.")