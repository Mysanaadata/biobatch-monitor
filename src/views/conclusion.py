"""Vue Conclusion : réponse à la problématique, limites et perspectives (couche View du MVC)."""
import streamlit as st


def load_view():
    """Présente les résultats de l'analyse, leurs limites et les pistes d'amélioration."""
    st.title("Conclusion")

    # ---------- 1. Rappel de la question ----------
    st.markdown(
        "**Question de départ.** Peut-on repérer automatiquement les lots de fermentation en "
        "dérive à partir du pH et de la température, et ces dérives sont-elles associées à une "
        "baisse de la production de pénicilline ?"
    )

    # ---------- 2. Résultats ----------
    st.subheader("Résultats")
    col1, col2, col3 = st.columns(3)
    col1.metric("Pénicilline médiane — lots conformes", "27,9 g/L")
    col2.metric("Pénicilline médiane — lots en dérive", "11,1 g/L")
    col3.metric("Test de Mann-Whitney", "p = 0,006")

    st.markdown(
        "1. **Les dérives sont associées à une perte de qualité.** Les 10 lots en dérive "
        "produisent environ 2,5 fois moins de pénicilline que les 90 lots conformes. "
        "La différence est statistiquement significative (p = 0,006).\n"
        "2. **La température est le meilleur signal.** Les lots en dérive passent en médiane "
        "24 % du temps hors de la zone normale de température, contre 8 % pour les lots "
        "conformes (pH : 19 % contre 9 %).\n"
        "3. **Une règle simple détecte les dérives.** La température seule (plus de 20 % du temps "
        "hors zone) trouve 7 lots en dérive sur 10 avec 4 fausses alertes. En ajoutant le pH "
        "(plus de 18 %), les 10 lots sont trouvés, mais avec 16 fausses alertes : c'est le "
        "compromis entre ne rien rater et ne pas alerter pour rien.\n"
        "4. **Une démarche qualité intégrée.** Comme en environnement GMP, l'écart détecté fait "
        "l'objet d'une non-conformité : la NC est déclarée et le lot est placé en quarantaine. "
        "La technicienne mène ensuite l'investigation (analyse d'impact, cause racine), puis la "
        "responsable Assurance Qualité décide du sort du lot, définit les CAPA et clôture la NC. "
        "Chaque étape est tracée."
    )

    # ---------- 3. Limites ----------
    st.subheader("Limites")
    st.markdown(
        "- **Données simulées** : IndPenSim reproduit un procédé industriel, mais ce ne sont pas "
        "des mesures réelles.\n"
        "- **Peu de lots en dérive** : 10 lots seulement, les résultats doivent être confirmés "
        "sur plus de données.\n"
        "- **Résultat optimiste** : les seuils ont été choisis et testés sur les mêmes 100 lots. "
        "Il faudrait les valider sur de nouveaux lots.\n"
        "- **Validation avant usage** : en environnement réglementé (ISO 13485, GMP), une règle "
        "de détection doit être validée et documentée avant de servir à libérer ou bloquer un lot. "
        "Ici, elle reste un outil d'aide à la décision."
        # Ajoute la ligne suivante seulement si ton crosstab par mode de pilotage la confirme :
        # "\n- **pH plus bruité** pour les lots pilotés par contrôle avancé (lots 61 à 90), "
        # "ce qui crée une partie des fausses alertes."
    )

    # ---------- 4. Perspectives ----------
    st.subheader("Perspectives")
    st.markdown(
        "- Utiliser la règle comme **contrôle en cours de procédé** : alerter pendant la "
        "fermentation, pour corriger la dérive avant que le lot soit perdu.\n"
        "- Analyser le **refroidissement** de la cuve, pour expliquer les dérives de température.\n"
        "- Relier les NC à leurs **causes racines** les plus fréquentes, pour orienter les "
        "actions préventives.\n"
        "- Tester un modèle de **machine learning** pour réduire les fausses alertes.\n"
        "- **Valider la règle** sur de nouveaux lots avant toute utilisation en production."
    )

    st.info(
        "Ce projet relie six années en contrôle qualité et l'analyse de données : la donnée ne "
        "remplace pas la décision qualité, elle permet de la prendre plus tôt et de la tracer."
    )