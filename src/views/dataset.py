"""Vue Jeu de données : présentation des données IndPenSim (couche View du MVC)."""
import streamlit as st

from src.controllers.dataset_controller import (
    GROUPES_DE_LOTS, PARAMETRES_COURBES, VARIABLES, DatasetController,
)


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
        "**IndPenSim** : simulation d'un fermenteur industriel de pénicilline de **100 000 L**, "
        "validée sur des données industrielles (Goldrick et al., 2015 et 2019). "
        "Données publiques (Kaggle), **aucune donnée d'entreprise**."
    )

    # ---------- 1. Chiffres clés ----------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Lots", resume["nb_lots"])
    col2.metric("Mesures", f"{resume['nb_mesures']:,}".replace(",", " "))
    col3.metric("Valeurs manquantes", resume["nb_manquants"])
    col4.metric("Doublons", resume["nb_doublons"])

    # ---------- 2. Graphique : les 100 lots au cours du temps ----------
    st.subheader("Les 100 lots au cours du temps")
    nom = st.selectbox("Paramètre", list(PARAMETRES_COURBES))
    st.plotly_chart(controller.graphique_courbes(mesures, PARAMETRES_COURBES[nom]))

    # ---------- 3. Les lots et les variables ----------
    # Petits tableaux fixes de documentation : st.table (sans tri ni défilement),
    # rangés dans des expanders pour ne pas surcharger la page
    with st.expander("Les 4 groupes de lots"):
        st.table(GROUPES_DE_LOTS.set_index("Lots"))
    with st.expander("Dictionnaire des variables"):
        st.table(VARIABLES.set_index("Variable"))

    # ---------- 4. Préparation des données ----------
    st.subheader("Préparation des données")
    st.markdown(
        "- **Réduction** : 2,5 Go et 2 239 colonnes → 9 Mo et 14 colonnes (6 utilisées)\n"
        "- **Qualité** : 0 valeur manquante, 0 doublon\n"
        "- **Anomalie** : en-têtes CSV décalés → numéro de lot reconstruit à partir du temps\n"
        "- **Transformation** : kelvins → °C, puis chargement dans SQLite"
    )

    # ---------- 5. Aperçu et statistiques ----------
    with st.expander("Aperçu des mesures"):
        st.dataframe(mesures.head(20).round(3), hide_index=True)
    with st.expander("Statistiques descriptives (113 935 mesures, 100 lots)"):
        st.dataframe(controller.get_statistiques(mesures))