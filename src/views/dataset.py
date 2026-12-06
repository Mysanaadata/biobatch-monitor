"""Vue Jeu de données : présentation des données IndPenSim (couche View du MVC)."""
import streamlit as st

from src.controllers.dataset_controller import GROUPES_DE_LOTS, VARIABLES, DatasetController


@st.cache_data
def charger_mesures():
    """Charge les mesures une seule fois (mise en cache)."""
    return DatasetController().get_mesures()


def load_view():
    """Présente l'origine, la préparation et un aperçu du jeu de données."""
    controller = DatasetController()
    mesures = charger_mesures()
    resume = controller.get_resume(mesures)

    st.title("Jeu de données IndPenSim")
    st.markdown(
        "Les données proviennent d'**IndPenSim**, une simulation d'un fermenteur industriel "
        "de pénicilline de **100 000 L**, dont le modèle a été validé sur des données "
        "industrielles (Goldrick et al., 2015 et 2019 — Université de Manchester et "
        "University College London). Elles sont publiques et téléchargées sur Kaggle. "
        "**Aucune donnée d'entreprise n'est utilisée.**"
    )

    # ---------- 1. Chiffres clés ----------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Lots", resume["nb_lots"])
    col2.metric("Mesures", f"{resume['nb_mesures']:,}".replace(",", " "))
    col3.metric("Valeurs manquantes", resume["nb_manquants"])
    col4.metric("Doublons", resume["nb_doublons"])

    # ---------- 2. Les 4 groupes de lots ----------
    st.subheader("Les 100 lots")
    st.dataframe(GROUPES_DE_LOTS, hide_index=True)

    # ---------- 3. Les variables utilisées ----------
    st.subheader("Variables utilisées")
    st.dataframe(VARIABLES, hide_index=True)

    # ---------- 4. Préparation des données ----------
    st.subheader("Préparation des données")
    st.markdown(
        "- **Réduction** : le fichier d'origine (2,5 Go, 2 239 colonnes dont plus de 2 000 de "
        "spectres Raman) a été lu par blocs de 100 000 lignes ; seules les 14 colonnes utiles "
        "ont été gardées (9 Mo), dont 6 sont utilisées dans l'application.\n"
        "- **Qualité** : 0 valeur manquante, 0 doublon.\n"
        "- **Anomalie détectée** : un nom de colonne contient des virgules, ce qui décale les "
        "en-têtes du fichier CSV : les colonnes « Batch ID » et « Fault flag » sont donc "
        "inexploitables. Le numéro de lot est reconstruit (le temps repart à zéro à chaque lot) "
        "et la dérive est lue dans « Fault reference ».\n"
        "- **Transformation** : température convertie de kelvins (K) en degrés Celsius (°C), puis "
        "chargement dans la base SQLite (tables lots et mesures)."
    )

    # ---------- 5. Aperçu et statistiques ----------
    st.subheader("Aperçu des mesures")
    st.dataframe(mesures.head(20).round(3), hide_index=True)

    st.subheader("Statistiques descriptives")
    st.caption("Statistiques calculées sur les 113 935 mesures des 100 lots, lots en dérive inclus.")
    st.dataframe(controller.get_statistiques(mesures))