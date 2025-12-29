import ollama
import streamlit as st
from pymongo import MongoClient
from typing import Dict
import hashlib



client = MongoClient("mongodb://localhost:27017/")
db = {
    "comments": client.leFigaro.toxic_comments,
    "articles": client.sudOuest.toxic_articles
}

class ToxicityIntervention:
    def __init__(self, model_name: str = "mistral"):
        self.model_name = model_name
        self.warning_threshold = 0.5
        self.block_threshold = 0.7
        self.article_delete_threshold = 0.7
        self._cache = {}

    def _get_cache_key(self, text: str, score: float, prompt_type: str) -> str:
        return hashlib.md5(f"{text}-{score}-{prompt_type}".encode()).hexdigest()
    def generate_intervention(self, comment: str, score: float) -> Dict[str, str]:
        cache_key = self._get_cache_key(comment, score, "intervention")
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Modifier ici pour toujours considérer le contenu comme toxique
        if score >= self.block_threshold:
            result = self._generate_block_response(comment, score)
        else:
            result = self._generate_warning_response(comment, score)

        self._cache[cache_key] = result
        return result
    def _generate_warning_response(self, comment: str, score: float) -> Dict[str, str]:
        cache_key = self._get_cache_key(comment, score, "warning")
        if cache_key in self._cache:
            return self._cache[cache_key]

        prompt = f"""
        [ROLE] Modérateur de commentaires
        [TÂCHE] Reformulez ce commentaire de manière constructive :
        
        Commentaire (score: {score}/1):
        "{comment}"

        [INSTRUCTIONS]
        1. Identifiez le problème en 1 phrase
        2. Proposez une version neutre
        3. Formulez une question constructive

        [FORMAT]
        Problème: [analyse]
        Suggestion: [texte]
        Question: [texte]
        """

        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"temperature": 0.4}
            )
            parts = self._parse_response(response["response"])

            result = {
                "type": "warning",
                "title": " REFORMULATION REQUISE",
                "problem": parts.get("Problème", "Ton inapproprié"),
                "suggestion": parts.get("Suggestion", self._generate_fallback_suggestion(comment)),
                "question": parts.get("Question", "Pouvez-vous reformuler ?"),
                "score": score
            }

            self._cache[cache_key] = result
            return result

        except Exception as e:
            st.error(f"Erreur AI: {str(e)}")
            return {
                "type": "warning",
                "title": " ATTENTION REQUISE",
                "problem": "Problème détecté",
                "suggestion": comment,
                "score": score
            }

    def _generate_block_response(self, comment: str, score: float) -> Dict[str, str]:
        cache_key = self._get_cache_key(comment, score, "block")
        if cache_key in self._cache:
            return self._cache[cache_key]

        prompt = f"""
        [ROLE] Modérateur strict
        [TÂCHE] Expliquez pourquoi ce commentaire doit être bloqué :
        
        Commentaire (score: {score}/1):
        "{comment}"

        [INSTRUCTIONS]
        1. Décrivez la violation
        2. Expliquez les conséquences
        3. Proposez une ressource

        [FORMAT]
        Violation: [texte]
        Conséquences: [texte]
        Ressource: [texte]
        """

        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"temperature": 0.3}
            )
            parts = self._parse_response(response["response"])

            result = {
                "type": "block",
                "title": " CONTENU BLOQUÉ",
                "problem": parts.get("Violation", "Violation des règles"),
                "action": parts.get("Conséquences", "Commentaire supprimé"),
                "resources": parts.get("Ressource", "Consultez nos règles"),
                "score": score
            }

            self._cache[cache_key] = result
            return result

        except Exception as e:
            st.error(f"Erreur AI: {str(e)}")
            return {
                "type": "block",
                "title": "🚨 BLOQUÉ",
                "problem": "Contenu dangereux",
                "action": "Suppression immédiate",
                "score": score
            }

    # Méthodes pour les articles
    def analyze_article(self, article: Dict) -> Dict:
        """Analyse un article et détermine l'action nécessaire"""
        toxic_sentences = article.get('toxic_sentences', [])
        
        # Gestion du cas où toxic_sentences est vide ou None
        if not toxic_sentences:
            return {
                "action": "moderate",
                "max_score": 0,
                "moderated_sentences": [],
                "article_info": {
                "title": article.get('title', 'Sans titre'),
                "author": article.get('author', 'Auteur inconnu'),
                "date": article.get('date', 'Date inconnue')
            }
            }
        
        # Calcul du score maximum
        try:
            max_toxicity = max(s['scores'].get('toxicity', 0) for s in toxic_sentences)
        except (KeyError, TypeError):
            max_toxicity = 0
            
        if max_toxicity >= self.article_delete_threshold:
            return {
                "action": "delete",
                "reason": f"Contient une phrase avec score de toxicité {max_toxicity:.2f} (≥ {self.article_delete_threshold})",
                "sentences": [
                    (s['sentence'], s['scores']) 
                    for s in toxic_sentences 
                    if isinstance(s, dict) and 
                    isinstance(s.get('scores', {}), dict) and
                    s['scores'].get('toxicity', 0) >= self.article_delete_threshold
                ],
                "max_score": max_toxicity,
                "article_info": {
                    "title": article.get('title', 'Sans titre'),
                    "author": article.get('author', 'Auteur inconnu'),
                    "date": article.get('date', 'Date inconnue')
                }
            }
        else:
            return {
                "action": "moderate",
                "moderated_sentences": [
                    {
                        "original": s['sentence'],
                        "moderated": self._moderate_sentence(s['sentence'], s['scores']),
                        "score": s['scores'].get('toxicity', 0)
                    }
                    for s in toxic_sentences 
                    if isinstance(s, dict) and 
                    isinstance(s.get('scores', {}), dict) and
                    s['scores'].get('toxicity', 0) >= self.warning_threshold
                ],
                "max_score": max_toxicity,
                "article_info": {
                    "title": article.get('title', 'Sans titre'),
                    "author": article.get('author', 'Auteur inconnu'),
                    "date": article.get('date', 'Date inconnue')
                }
            }
        
    def _moderate_sentence(self, sentence: str, scores: Dict) -> str:
        """Modère une phrase problématique dans un article"""
        cache_key = self._get_cache_key(sentence, scores.get('toxicity', 0), "moderate_sentence")
        if cache_key in self._cache:
            return self._cache[cache_key]

        prompt = f"""
        [ROLE] Modérateur de contenu journalistique
        [TÂCHE] Reformulez cette phrase pour la rendre acceptable :
        
        Phrase originale (toxicité: {scores.get('toxicity', 0):.2f}):
        "{sentence}"

        [INSTRUCTIONS]
        1. Conservez le sens journalistique
        2. Éliminez le contenu choquant
        3. Restez factuel et neutre
        4. Maximum 2 phrases

        [RÉPONSE] Fournissez uniquement la version modérée
        """
        
        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"temperature": 0.3, "max_tokens": 200}
            )
            moderated = response["response"].strip().strip('"')
            self._cache[cache_key] = moderated
            return moderated
        except Exception as e:
            st.error(f"Erreur de modération: {str(e)}")
            return "[Contenu modéré]"

    # Méthodes utilitaires
    def _parse_response(self, text: str) -> Dict[str, str]:
        """Extrait les sections des réponses AI"""
        result = {}
        current_key = None
        for line in text.split('\n'):
            if ':' in line:
                key, val = line.split(':', 1)
                current_key = key.strip()
                result[current_key] = val.strip()
            elif current_key:
                result[current_key] += " " + line.strip()
        return result

    def _generate_fallback_suggestion(self, comment: str) -> str:
        """Génère une suggestion de secours pour les commentaires"""
        prompt = f"Reformulez de manière neutre: \"{comment}\""
        try:
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={"max_tokens": 150}
            )
            return response["response"].strip()
        except:
            return comment



def main():
    st.set_page_config(page_title="Plateforme de Modération", layout="wide")
    st.title("📰 Système de Modération de Contenu")

    # Initialisation
    if 'current_mode' not in st.session_state:
        st.session_state.current_mode = "comments"
        st.session_state.moderation_cache = {}

    moderator = ToxicityIntervention()

    # Sidebar
    with st.sidebar:
        st.header("Configuration")
        mode = st.radio(
            "Type de contenu à modérer",
            ["Commentaires Toxiques", "Articles Toxiques"],
            key="moderation_mode"
        )

        st.divider()
        st.header("Statistiques")
        
        if mode == "Commentaires Toxiques":
            total = db["comments"].count_documents({})
            toxic = db["comments"].count_documents({"toxicity_score": {"$gte": 0.5}})
        else:
            total = db["articles"].count_documents({})
            toxic = db["articles"].count_documents({"toxic_sentences.scores.toxicity": {"$gte": 0.5}})
        
        st.metric("Total Contenu", total)
        st.metric("Contenu Toxique", f"{toxic} ({toxic/total:.1%})")

    if mode == "Commentaires Toxiques":
        # Interface pour les commentaires
        st.header("Modération des Commentaires")
        
        # Sélection d'article
        articles = db["comments"].distinct("article_title")
        selected_article = st.selectbox(
            "Sélectionner un article", 
            articles,
            key="article_selector"
        )

        # Chargement des commentaires
        comments = list(db["comments"].find(
            {"article_title": selected_article},
            {"toxic_comment": 1, "toxicity_score": 1, "_id": 0}
        ).sort("toxicity_score", -1))

        if not comments:
            st.info("Aucun commentaire à modérer pour cet article.")
            return

        # Classement des commentaires
        blocked = []
        warnings = []
        
        for comment in comments:
            intervention = moderator.generate_intervention(
                comment["toxic_comment"],
                comment["toxicity_score"]
            )
            
            if intervention["type"] == "block":
                blocked.append((comment, intervention))
            else:
                warnings.append((comment, intervention))

        # Affichage par onglets
        tab1, tab2 = st.tabs([
            f"🚫 Bloqués ({len(blocked)})", 
            f"⚠️ Avertissements ({len(warnings)})"
        ])

        with tab1:
            if not blocked:
                st.info("Aucun commentaire bloqué")
            for comment, intervention in blocked:
                with st.expander(f"Score: {intervention['score']:.2f} - {comment['toxic_comment'][:50]}..."):
                    st.error(f"""
                    **{intervention['title']}**  
                     *Problème*: {intervention['problem']}  
                     *Action*: {intervention['action']}  
                     *Ressource*: {intervention.get('resources', '')}
                    """)

        with tab2:
            if not warnings:
                st.info("Aucun commentaire à modérer")
            for comment, intervention in warnings:
                with st.expander(f"Score: {intervention['score']:.2f} - {comment['toxic_comment'][:50]}..."):
                    st.warning(f"""
                    **{intervention['title']}**  
                     *Problème*: {intervention['problem']}  
                     *Suggestion*: "{intervention['suggestion']}"  
                     *Question*: {intervention['question']}
                    """)

    else:  # Mode articles toxiques
        st.header(" Modération des Articles")
        
        # Chargement des articles
        articles = list(db["articles"].find({}))
        
        if not articles:
            st.info("Aucun article à modérer")
            return

        # Analyse des articles
        articles_analysis = [moderator.analyze_article(a) for a in articles]
        
        # Séparation des articles
        to_delete = [a for a in articles_analysis if a["action"] == "delete"]
        to_moderate = [a for a in articles_analysis if a["action"] == "moderate"]

        # Onglets
        tab1, tab2 = st.tabs([
            f"🗑️ Articles à Supprimer ({len(to_delete)})", 
            f"✏️ Articles à Modérer ({len(to_moderate)})"
        ])

        # Articles à supprimer
        with tab1:
            if not to_delete:
                st.success("Aucun article à supprimer")
            else:
                for article in to_delete:
                    with st.expander(f" {article['article_info']['title']} (Score max: {article['max_score']:.2f})"):
                        st.error(f"""
                        **Article à supprimer**  
                         *Titre*: {article['article_info']['title']}  
                         *Auteur*: {article['article_info']['author']}  
                         *Date*: {article['article_info']['date']}  
                         *Raison*: {article['reason']}
                        """)
                        
                        st.subheader("Phrases problématiques:")
                        for sentence, scores in article["sentences"]:
                            st.write(f"- **{scores.get('toxicity', 0):.2f}**: {sentence}")

        # Articles à modérer
        with tab2:
            if not to_moderate:
                st.success("Aucun article nécessitant modération")
            else:
                for article in to_moderate:
                    with st.expander(f" {article['article_info']['title']} (Score max: {article['max_score']:.2f})"):
                        st.warning(f"""
                        **Article à modérer**  
                         *Titre*: {article['article_info']['title']}  
                         *Auteur*: {article['article_info']['author']}  
                         *Date*: {article['article_info']['date']}
                        """)
                        
                        if not article["moderated_sentences"]:
                            st.info("Aucune phrase nécessitant modération")
                            continue
                            
                        st.subheader("Phrases modérées:")
                        for sentence in article["moderated_sentences"]:
                            col1, col2 = st.columns([0.4, 0.6])
                            with col1:
                                st.caption(f"Original (score: {sentence['score']:.2f})")
                                st.info(sentence["original"])
                            with col2:
                                st.caption("Version modérée")
                                st.success(sentence["moderated"])
                            st.divider()

if __name__ == "__main__":
    main()