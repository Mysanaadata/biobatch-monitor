"""Vue Accueil : présentation de BioBatch Monitor (couche View du MVC)."""
import streamlit as st

from src.controllers.home_controller import HomeController


def load_view():
    """Présente le contexte, la solution et les chiffres clés de l'application."""
    chiffres = HomeController().get_chiffres()

    # ---------- 1. Titre ----------
    st.title("BioBatch Monitor")
    st.subheader("Suivi des lots de fermentation et gestion des non-conformités")

    # ---------- 2. Le contexte ----------
    st.markdown(
        "**Le contexte.** Lors d'un procédé de fermentation pour la production de pénicilline, "
        "des dérives de paramètres critiques tels que le pH ou la température peuvent survenir. "
        "Ces écarts peuvent avoir un impact sur la qualité du produit, le rendement du procédé "
        "et la conformité du lot. En l'absence d'une détection et d'une traçabilité appropriées, "
        "le lot peut faire l'objet d'une non-conformité pouvant conduire à sa mise en quarantaine "
        "ou à son rejet."
    )

    # ---------- 3. La solution ----------
    st.markdown(
        "**La solution.** BioBatch Monitor assure le suivi des paramètres critiques du procédé "
        "et compare chaque lot à un profil de référence établi à partir de lots conformes. "
        "L'application identifie les écarts potentiels, facilite la déclaration et le traitement "
        "des non-conformités (NC), documente l'analyse d'impact et la recherche de causes racines, "
        "et permet le suivi des décisions qualité ainsi que des actions correctives et préventives (CAPA), "
        "dans une démarche inspirée des exigences BPF."
    )

    # ---------- 4. Chiffres clés (lus dans la base) ----------
    col1, col2, col3 = st.columns(3)
    col1.metric("Lots suivis", chiffres["nb_lots"])
    col2.metric("Lots en quarantaine", chiffres["nb_quarantaine"])
    col3.metric("NC en cours", chiffres["nb_nc_ouvertes"])
    st.caption(
        "Conformément aux pratiques qualité, seuls les lots ayant fait l'objet d'une déclaration "
        "de non-conformité sont placés en quarantaine. Les lots présentant des écarts détectés "
        "par les règles de surveillance sont disponibles dans la page Analyse pour investigation."
    )

    # ---------- 5. Mode d'emploi ----------
    st.subheader("Comment utiliser l'application")
    st.markdown(
        "1. **Jeu de données** : consulter les lots de fermentation et les données de procédé associées.\n"
        "2. **Analyse** : identifier les écarts de paramètres critiques et évaluer leur impact potentiel.\n"
        "3. **Non-conformités** : enregistrer une NC, réaliser l'investigation, documenter la décision "
        "qualité et suivre les CAPA.\n"
        "4. **Conclusion** : présenter les résultats, les limites de l'approche et les perspectives "
        "d'amélioration."
    )

    st.caption(
        "Jeu de données simulé à des fins pédagogiques, basé sur IndPenSim. "
        "Aucune donnée industrielle ou confidentielle n'est utilisée."
    )