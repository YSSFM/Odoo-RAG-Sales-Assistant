# Odoo RAG Sales Assistant (OdooBot Ventes)

### Un assistant RAG local pour interroger Odoo en langage naturel

**Poser une question en français sur les ventes d'Odoo et obtenir une réponse calculée sur les vraies données, avec une IA qui tourne entièrement sur votre PC.**

Projet du module **Agentic AI** · ESTM Meknès (Université Moulay Ismaïl) · Bachelor IASciD · Semestre 5 · 2026/2027
Auteurs : **Moussa Youssouf** et **Abdourahaman Mahamat Ali**

`RAG` · `n8n` · `Odoo` · `Ollama` · `Llama 3.2` · `Streamlit` · `Docker`

---

## 1. Présentation

Dans Odoo, obtenir un chiffre (chiffre d'affaires, devis en attente, meilleurs clients) demande de naviguer entre menus, filtres et rapports. OdooBot Ventes permet de poser la question comme à un collègue :

> « Combien de devis sont en attente ? »
> « Qui sont nos 5 meilleurs clients ? »

L'application interroge le module **Ventes** d'Odoo en lecture seule, calcule les chiffres avec du code, puis fait rédiger la réponse par **Llama 3.2** (via Ollama), le tout orchestré par **n8n** et affiché dans une interface **Streamlit**.

## 2. Pourquoi c'est un système RAG

**RAG** (*Retrieval-Augmented Generation*, génération augmentée par la récupération) consiste à **récupérer des informations dans une source externe, puis les fournir au modèle de langage pour qu'il génère une réponse fondée sur elles**, au lieu de répondre de mémoire. Notre projet suit exactement ce principe :

| Principe du RAG | Dans OdooBot Ventes |
|---|---|
| **Retrieval** (récupération) | Les nœuds **Odoo** de n8n lisent les commandes, clients et lignes de commande par l'API d'Odoo. Un nœud **Code** calcule les agrégats (sommes, tri, top 5). |
| **Augmentation** | Le résultat est injecté dans le prompt du modèle sous forme d'une phrase exacte et de données chiffrées (nœuds **Phrase exacte** puis **Reformulation**). |
| **Generation** (génération) | **Llama 3.2**, en local via Ollama, reformule la réponse en français naturel, sans rien ajouter. |

**Précision importante :** il s'agit d'un **RAG sur données structurées**. La récupération se fait par **appel d'API ciblé selon l'intention de la question** (routeur à règles), et non par recherche de similarité dans une **base vectorielle** comme dans un RAG documentaire classique. Ce choix est adapté à des données de gestion, où l'on veut des chiffres exacts plutôt que des passages de texte « proches ».

**Ancrage et garde-fous :**
- Le modèle ne calcule jamais : les nombres viennent d'Odoo et du code.
- Le nœud **Controle des nombres** compare les nombres avant et après reformulation. Si Llama en modifie un, la phrase exacte est conservée.
- Le workflow est en **lecture seule** : les demandes de modification ou de suppression sont refusées.

**Extension possible :** un RAG documentaire (embeddings `nomic-embed-text` d'Ollama et base vectorielle) pour répondre aux questions fonctionnelles sur la documentation d'Odoo.

## 3. Architecture

```mermaid
flowchart LR
  U["Utilisateur"] --> S["Streamlit"]
  S -->|"POST question"| W["Webhook n8n"]
  W --> R["Routeur (règles)"]
  R --> A{"Aiguilleur"}
  A -->|"ca, devis, commandes, clients, produits"| O["RETRIEVAL : nœud Odoo (API)"]
  O --> C["Code : calculs"]
  C --> P["Phrase exacte : contexte"]
  P --> L["GENERATION : Llama 3.2 (Ollama)"]
  L --> V["Contrôle des nombres"]
  V --> Z["Respond to Webhook"]
  A -->|"autre"| G["Chat General (Llama)"]
  G --> Z
  Z --> S
```

| Brique | Rôle | Où ça tourne |
|---|---|---|
| **Streamlit** | Interface de chat | PC (Python) |
| **n8n** | Orchestration du workflow | Docker, `localhost:5678` |
| **Odoo Online** | Source des données (lecture seule, API externe) | Cloud Odoo |
| **Ollama + Llama 3.2** | Reformulation en langage naturel | PC, `localhost:11434` |

Seul l'appel à Odoo sort du PC. Le modèle de langage est entièrement local.

### Étapes du workflow n8n

1. **Webhook** : reçoit la question, la question précédente et l'identifiant de session.
2. **Routeur** (Code) : détermine l'intention par mots-clés (`ca`, `devis_en_attente`, `commandes`, `top_clients`, `top_produits`, `autre`), la période (« ce mois-ci ») et les questions de suite (« lesquels ? »).
3. **Aiguilleur** (Switch) : envoie vers la branche correspondante.
4. **Nœuds Odoo** : lisent les données réelles.
5. **Nœuds Code** : calculent les chiffres.
6. **Phrase exacte** (Code) : construit la phrase de réponse avec les vrais chiffres.
7. **Reformulation** (Llama) : la rend plus naturelle.
8. **Controle des nombres** (Code) : vérifie que les nombres sont intacts.
9. **Chat General** (Llama) : répond aux salutations et au hors sujet, sans chiffre.
10. **Respond to Webhook** : renvoie `{ "reponse": "..." }` à Streamlit.

## 4. Questions prises en charge

| Intention | Exemples |
|---|---|
| `ca` | Quel est le chiffre d'affaires confirmé ? |
| `devis_en_attente` | Combien de devis sont en attente ? |
| `commandes` | Combien de commandes confirmées ce mois-ci ? Lesquelles ? |
| `top_clients` | Qui sont nos 5 meilleurs clients ? |
| `top_produits` | Quels sont les produits les plus vendus ? |
| `autre` | Salutations, hors sujet, demandes de modification (refusées) |

## 5. Prérequis

- Windows 10 22H2 ou Windows 11, 8 Go de RAM minimum (16 Go recommandés)
- [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) (moteur WSL 2)
- [Ollama pour Windows](https://ollama.com/download)
- Python 3.10 ou plus
- Un compte [Odoo Online](https://www.odoo.com) (essai gratuit) avec accès à l'**API externe**

> **Attention :** l'accès à l'API externe d'Odoo Online dépend du forfait (il n'est pas inclus dans les formules One App Free et Standard). L'essai gratuit nous l'a donné. Sans cela, utilisez Odoo Community en Docker.

## 6. Installation

Cloner le dépôt puis se placer dans le dossier :

```powershell
git clone https://github.com/VOTRE_NOM/Odoo-RAG-Sales-Assistant.git
cd Odoo-RAG-Sales-Assistant
```

### 6.1 Odoo
1. Créer une base d'essai avec l'application **Ventes** (données de démonstration si proposées).
2. Générer une **clé API** : avatar, *Mes préférences*, *Sécurité du compte*, *Nouvelle clé API*.
3. Si la base est vide, créer des données de test :
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\creer_donnees.ps1
   ```

### 6.2 Ollama
```powershell
ollama pull llama3.2
```
Pour que n8n (dans Docker) joigne Ollama, activer *Expose Ollama to the network* dans les paramètres d'Ollama (ou définir `OLLAMA_HOST=0.0.0.0:11434`).

### 6.3 n8n
```powershell
docker compose up -d
```
Ouvrir `http://localhost:5678` et créer le compte propriétaire.

### 6.4 Identifiants n8n
Dans *Credentials*, créer :
- **Odoo (API Key)** : URL `https://VOTRE_BASE.odoo.com`, nom de la base, e-mail, clé API. Le nommer **Odoo Ventes**.
- **Ollama** : Base URL `http://host.docker.internal:11434`. Le nommer **Ollama local**.

### 6.5 Importer le workflow
1. *Create Workflow*, menu **...**, **Import from File**, choisir `workflows/OdooBot_Ventes_workflow.json`.
2. Ouvrir chaque nœud **Odoo** et choisir **Odoo Ventes** ; ouvrir les deux nœuds **Ollama Chat Model** et choisir **Ollama local**.
3. Enregistrer puis cliquer sur **Publish** (l'URL de production `/webhook/odoo-chat` n'est active que si le workflow est publié).

### 6.6 Interface
```powershell
pip install -r requirements.txt
streamlit run app.py
```
L'interface s'ouvre sur `http://localhost:8501`.

## 7. Structure du dépôt

```
Odoo-RAG-Sales-Assistant/
├── README.md                                   # Présentation du projet 
├── LICENSE                                     # Licence MIT
├── .gitignore                                  # Fichiers exclus du dépôt (clés, environnements, caches)
├── .env.example                                # Gabarit de configuration locale (à copier en .env)
├── requirements.txt                            # Dépendances Python (Streamlit, requests)
├── compose.yaml                                # Déploiement de n8n avec Docker Compose
├── app.py                                      # Interface de chat Streamlit 
├── Cahier des charges - OdooBot Ventes.pdf     # Cahier des charges du projet
├── n8n/                                        # Ressources liées à n8n
├── workflows/                                  # Workflows n8n exportés (JSON), à importer
├── scripts/                                    # Scripts utilitaires (données de démonstration Odoo)
├── docs/                                       # Documentation complémentaire (évaluation, etc.)
└── screenshots/                                # Captures d'écran de l'interface et du workflow
```

| Élément | Rôle |
|---|---|
| `app.py` | Interface Streamlit : envoie la question au webhook n8n et affiche la réponse |
| `compose.yaml` | Lance n8n dans Docker (Odoo est utilisé en ligne, Ollama tourne sur le PC) |
| `workflows/` | Workflow n8n **OdooBot Ventes** au format JSON : webhook, routeur, branches Odoo, calculs, reformulation Llama, contrôle des nombres |
| `n8n/` | Ressources n8n du projet |
| `scripts/` | Script de création de données de démonstration dans Odoo (`creer_donnees.ps1`) |
| `docs/` | Documentation, dont le tableau d'évaluation des 20 questions |
| `screenshots/` | Captures d'écran de l'interface et du workflow |
| `.env.example` | Gabarit des paramètres locaux : copier en `.env`, **ne jamais publier le vrai fichier** |
| `Cahier des charges - OdooBot Ventes.pdf` | Cahier des charges : objectifs, périmètre, répartition des tâches, planning |

📄 [Cahier des charges](Cahier%20des%20charges%20-%20OdooBot%20Ventes.pdf)

### Captures d'écran

Les captures de l'interface Streamlit et du workflow n8n se trouvent dans le dossier [`screenshots/`](screenshots/).

## 8. Évaluation

Un jeu de 20 questions (5 intentions, formulations variées, hors sujet et demandes de modification) est décrit dans [`docs/evaluation.md`](docs/evaluation.md) : intention attendue, intention obtenue, exactitude du chiffre, temps de réponse.

## 9. Choix de conception et limites

- Un **classifieur IA** (nœud Text Classifier avec Llama 3B) a été testé : il échouait systématiquement à produire le format attendu. Il a été remplacé par un **routeur à règles**, plus rapide et reproductible.
- Le routage par mots-clés ne comprend pas toutes les formulations : une question inattendue part vers la conversation générale.
- Sans carte graphique, une réponse prend plusieurs secondes.
- Lecture seule et module Ventes uniquement.

**Perspectives :** modèle plus grand pour un routage par IA, mémoire de conversation, autres modules Odoo, RAG documentaire sur la documentation d'Odoo.

## 10. Sécurité

- **Ne jamais publier de clé API ou de mot de passe.** Le fichier `.env` est exclu du dépôt par `.gitignore` ; seul le gabarit `.env.example` est publié. Les identifiants sont saisis dans n8n et ne figurent pas dans le workflow exporté.
- Supprimer la clé API dans Odoo après réalisation.
- Ollama exposé au réseau répond sans authentification : désactiver l'option sur un réseau public.

## 11. Licence

MIT, voir [LICENSE](LICENSE).
