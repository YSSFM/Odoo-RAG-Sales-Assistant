"""
OdooBot Ventes : interface de chat Streamlit connectée au workflow n8n.

Rôle de ce fichier :
  1. afficher une page de chat dans le navigateur ;
  2. envoyer chaque question au webhook de n8n (requête HTTP POST) ;
  3. afficher la réponse renvoyée par n8n, avec le temps de réponse.

Aucun calcul ni aucune IA ici : tout le traitement se fait dans n8n
(routeur, Odoo, calculs, Llama). Streamlit ne fait que l'affichage.

Lancement :  streamlit run app.py
"""

# ---------------------------------------------------------------------------
# 1. IMPORTS (bibliothèques utilisées)
# ---------------------------------------------------------------------------
import time   # pour mesurer le temps de réponse
import uuid   # pour générer un identifiant unique de conversation

import requests               # pour envoyer la requête HTTP à n8n
import streamlit as st        # pour créer l'interface web

# ---------------------------------------------------------------------------
# 2. PARAMÈTRES (à modifier ici si besoin)
# ---------------------------------------------------------------------------
# URL de PRODUCTION : ne répond que si le workflow n8n est "Publié".
URL_PROD = "http://localhost:5678/webhook/odoo-chat"
# URL de TEST : ne répond que si vous avez cliqué sur "Listen for test event" dans n8n.
URL_TEST = "http://localhost:5678/webhook-test/odoo-chat"
# Temps d'attente maximal (en secondes). Llama sans carte graphique peut être lent.
TIMEOUT = 180

# Questions d'exemple affichées sous forme de boutons dans la barre latérale.
EXEMPLES = [
    "Quel est le chiffre d'affaires confirmé ?",
    "Combien de devis sont en attente ?",
    "Combien de commandes confirmées ce mois-ci ?",
    "Qui sont nos 5 meilleurs clients ?",
    "Quels sont les produits les plus vendus ?",
    "Bonjour !",
]

# Titre de l'onglet du navigateur et icône (doit être appelé en premier parmi les commandes st.*).
st.set_page_config(page_title="OdooBot Ventes", page_icon="💬")

# ---------------------------------------------------------------------------
# 3. MÉMOIRE DE SESSION
# ---------------------------------------------------------------------------
# Streamlit relance tout le script à chaque action de l'utilisateur.
# st.session_state conserve des valeurs entre deux exécutions.
if "session_id" not in st.session_state:
    # Identifiant unique de la conversation, envoyé à n8n avec chaque question.
    st.session_state.session_id = str(uuid.uuid4())
    # Historique des messages affichés : liste de dictionnaires {"role", "content", "duree"}.
    st.session_state.messages = []


# ---------------------------------------------------------------------------
# 4. FONCTION D'APPEL À n8n
# ---------------------------------------------------------------------------
def poser_question(question: str, url: str, precedente: str = "") -> str:
    """Envoie la question au webhook n8n et renvoie le texte à afficher.

    Cette fonction ne plante jamais : en cas de problème, elle renvoie un
    message d'erreur lisible qui explique quoi vérifier.
    """
    try:
        # Envoi de la requête POST avec un corps JSON.
        r = requests.post(
            url,
            json={
                "question": question,        # question posée par l'utilisateur
                "precedente": precedente,    # question d'avant : permet de comprendre « lesquels ? »
                "session_id": st.session_state.session_id,  # identifiant de la conversation
            },
            timeout=TIMEOUT,
        )

        # Code 404 : le webhook n'existe pas (workflow non publié, ou mode test non démarré).
        if r.status_code == 404:
            return (
                "⚠️ Webhook introuvable (erreur 404). Vérifiez que le workflow est "
                "**publié** (mode production) ou, en mode test, que vous avez cliqué "
                "sur *Listen for test event* dans n8n."
            )
        # Autres codes d'erreur (500...) : un nœud n8n a échoué.
        if r.status_code >= 400:
            return (
                f"⚠️ n8n a signalé une erreur (code {r.status_code}). Ouvrez l'onglet "
                "*Executions* de n8n pour voir quel nœud a échoué."
            )

        # Cas normal : n8n renvoie du JSON de la forme {"reponse": "..."}.
        return r.json().get("reponse") or "Réponse vide."

    except requests.exceptions.ConnectionError:
        # n8n est injoignable : Docker ou le conteneur est arrêté.
        return (
            "⚠️ Impossible de joindre n8n. Vérifiez que Docker et le conteneur n8n "
            "sont démarrés (`docker compose start`)."
        )
    except requests.exceptions.Timeout:
        # Aucune réponse dans le délai : Ollama est arrêté ou surchargé.
        return (
            f"⚠️ Pas de réponse après {TIMEOUT} s. Vérifiez qu'Ollama est lancé "
            "(`ollama ps`) et réessayez."
        )
    except ValueError:
        # r.json() a échoué : la réponse n'est pas du JSON.
        return "⚠️ La réponse de n8n n'est pas au format attendu (JSON avec le champ « reponse »)."


# ---------------------------------------------------------------------------
# 5. BARRE LATÉRALE (menu de gauche)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("OdooBot Ventes")
    st.caption("Assistant IA local : Llama (Ollama) + n8n + Odoo.")

    # Interrupteur pour basculer entre l'URL de production et l'URL de test.
    mode_test = st.toggle("Mode test (webhook-test)", value=False)

    # Un bouton par question d'exemple. Un clic mémorise la question dans
    # "en_attente" ; elle sera traitée plus bas comme si on l'avait tapée.
    st.markdown("**Exemples de questions**")
    for exemple in EXEMPLES:
        if st.button(exemple, use_container_width=True):
            st.session_state.en_attente = exemple

    st.divider()

    # Bouton pour repartir de zéro : nouvel identifiant, historique vidé.
    if st.button("🗑️ Nouvelle conversation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()  # relance le script pour rafraîchir l'affichage

# ---------------------------------------------------------------------------
# 6. ZONE DE CHAT (partie centrale)
# ---------------------------------------------------------------------------
st.title("💬 OdooBot Ventes")
st.caption("Posez vos questions sur les ventes : chiffre d'affaires, devis, commandes, clients, produits.")

# Réaffichage de tout l'historique (nécessaire car le script est relancé à chaque message).
for m in st.session_state.messages:
    with st.chat_message(m["role"]):          # bulle "user" ou "assistant"
        st.markdown(m["content"])
        if m.get("duree"):                    # temps de réponse, seulement pour l'assistant
            st.caption(f"⏱️ {m['duree']:.1f} s")

# Champ de saisie en bas de page. La question vient soit de ce champ,
# soit d'un bouton d'exemple (.pop récupère puis supprime la valeur en attente).
saisie = st.chat_input("Ex : Quel est le chiffre d'affaires confirmé ?")
question = saisie or st.session_state.pop("en_attente", None)

# ---------------------------------------------------------------------------
# 7. TRAITEMENT D'UNE NOUVELLE QUESTION
# ---------------------------------------------------------------------------
if question:
    # On retrouve la dernière question de l'utilisateur AVANT d'ajouter la nouvelle.
    # n8n s'en sert pour comprendre une suite courte comme « lesquels ? ».
    precedente = next(
        (m["content"] for m in reversed(st.session_state.messages) if m["role"] == "user"),
        "",
    )

    # Ajout de la question à l'historique et affichage immédiat.
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Appel de n8n, avec un indicateur d'attente et un chronomètre.
    with st.chat_message("assistant"):
        with st.spinner("Interrogation d'Odoo..."):
            debut = time.time()
            reponse = poser_question(question, URL_TEST if mode_test else URL_PROD, precedente)
            duree = time.time() - debut
        st.markdown(reponse)
        st.caption(f"⏱️ {duree:.1f} s")

    # Mémorisation de la réponse pour le réaffichage au prochain tour.
    st.session_state.messages.append({"role": "assistant", "content": reponse, "duree": duree})
