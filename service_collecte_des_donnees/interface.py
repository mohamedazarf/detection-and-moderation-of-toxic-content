import streamlit as st
import requests

# Liste de mots-clés toxiques
keywords = [
    "violence", "abus", "harcelement", "racisme", "agression", "Méchanceté",
    "Hostilité", "Insulte", "haine", "toxicité", "Maltraitance", "mépris",
    "Sadisme", "Barbarie", "Cyberharcèlement", "viol", "férocité", "sauvagerie",
    "vengeance", "brutalité", "coups", "meurtre", "homicide", "attaque",
    "intimidation", "destruction", "massacre", "tortures", "xénophobie",
    "homophobie", "antisémitisme", "sexisme", "intolérance", "stigmatisation",
    "ostracisme", "fanatisme", "injures", "obscénités", "propos haineux",
    "diffamation", "calomnie", "moquerie", "humiliation", "propos offensants",
    "terreur", "traumatisme", "angoisse", "panique", "détresse", "persécution",
    "menaces", "doxing", "troll", "spam haineux", "chantage", "manipulation",
    "harcèlement sexuel","déshumanisation","lynchage","avilissement"
]

st.title("📰 Extraction d’articles toxiques")

# Initialisation de la sélection dans session_state si pas déjà défini
if "selected_keywords" not in st.session_state:
    st.session_state.selected_keywords = []

# Bouton "Tout sélectionner"
if st.button("Tout sélectionner"):
    st.session_state.selected_keywords = keywords.copy()

# Multiselect lié à la session
selected_keywords = st.multiselect("Choisissez des mots-clés :", options=keywords, 
                                   default=st.session_state.selected_keywords,
                                   key="selected_keywords")

# Bouton Extract
if st.button("Extract"):
    if not st.session_state.selected_keywords:
        st.warning("Veuillez sélectionner au moins un mot-clé.")
    else:
        with st.spinner("🔍 Scraping articles with those keywords..."):
            response = requests.post("http://localhost:8000/extract", json={"keywords": st.session_state.selected_keywords})
            if response.ok:
                result = response.json()
                st.success("Extraction terminée ✅")
                st.markdown("### Résumé global :")
                for source, stats in result.items():
                    st.markdown(f"**{source}** : {stats['inserted']} insérés, {stats['duplicates']} doublons")
            else:
                st.error("Erreur lors de l’extraction.")






# import streamlit as st
# import requests

# # Liste de mots-clés toxiques
# keywords = [
#     "violence", "abus", "harcelement", "racisme", "agression", "Méchanceté",
#     "Hostilité", "Insulte", "haine", "toxicité", "Maltraitance", "mépris",
#     "Sadisme", "Barbarie", "Cyberharcèlement", "viol", "férocité", "sauvagerie",
#     "vengeance", "brutalité", "coups", "meurtre", "homicide", "attaque",
#     "intimidation", "destruction", "massacre", "tortures", "xénophobie",
#     "homophobie", "antisémitisme", "sexisme", "intolérance", "stigmatisation",
#     "ostracisme", "fanatisme", "injures", "obscénités", "propos haineux",
#     "diffamation", "calomnie", "moquerie", "humiliation", "propos offensants",
#     "terreur", "traumatisme", "angoisse", "panique", "détresse", "persécution",
#     "menaces", "doxing", "troll", "spam haineux", "chantage", "manipulation",
#     "harcèlement sexuel","déshumanisation","lynchage","avilissement"
# ]

# st.title("📰 Extraction d’articles toxiques")

# selected_keywords = st.multiselect("Choisissez des mots-clés :", options=keywords, default=[])

# if st.button("Tout sélectionner"):
#     selected_keywords = keywords
#     st.rerun()

# if st.button("Extract"):
#     if not selected_keywords:
#         st.warning("Veuillez sélectionner au moins un mot-clé.")
#     else:
#         with st.spinner("🔍 Scraping articles with those keywords..."):
#             response = requests.post("http://localhost:8000/extract", json={"keywords": selected_keywords})
#             if response.ok:
#                 result = response.json()
#                 st.success("Extraction terminée ✅")
#                 st.markdown("### Résumé global :")
#                 for source, stats in result.items():
#                     st.markdown(f"**{source}** : {stats['inserted']} insérés, {stats['duplicates']} doublons")
#             else:
#                 st.error("Erreur lors de l’extraction.")
