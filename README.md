# Stage Declaration App — Devoir 8 : Dockerisation & Tests Automatisés

Application complète de déclaration et suivi de stages, intégrant un chatbot RAG (Retrieval Augmented Generation) basé sur Redis Stack, FastAPI et un LLM multi-provider.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Compose                        │
│                                                         │
│  ┌───────────┐  ┌────────────┐  ┌──────────────────┐   │
│  │ Frontend  │  │  Backend   │  │   RAG API        │   │
│  │ React+Vite│  │  Node.js   │  │   FastAPI        │   │
│  │  :3000    │  │   :4000    │  │    :8000         │   │
│  └─────┬─────┘  └─────┬──────┘  └────────┬─────────┘   │
│        │              │                   │             │
│        │         ┌────▼──────┐   ┌────────▼──────────┐  │
│        │         │   MySQL   │   │  Redis Stack      │  │
│        │         │   :3306   │   │  :6379 | :8001    │  │
│        │         └───────────┘   └───────────────────┘  │
│        │                                  ↕             │
│        └──── API REST stages ────── LLM (Groq/OpenAI)   │
└─────────────────────────────────────────────────────────┘
```

## Services

| Service | Image | Port | Rôle |
|---------|-------|------|------|
| `frontend` | Node 20 + Nginx | 3000 | Interface React (Vite) |
| `backend` | Node 20 | 4000 | API REST stages (MySQL) |
| `api` | Python 3.11 | 8000 | Chatbot RAG (FastAPI + Redis) |
| `mysql` | MySQL 8.0 | 3306 | Base relationnelle stages |
| `redis` | Redis Stack 7.2 | 6379 / 8001 | Base vectorielle + RedisInsight |

## Démarrage rapide

### 1. Prérequis
- Docker ≥ 24 et Docker Compose v2
- (Optionnel) Clé API LLM pour les vraies réponses

### 2. Configuration
```bash
cp .env.example .env
# Éditez .env et ajoutez votre clé LLM (au moins une) :
# GROQ_API_KEY=gsk_...  ← gratuit sur console.groq.com
```

### 3. Lancement
```bash
docker compose up -d
```

Accès :
- **Frontend** : http://localhost:3000
- **API RAG** : http://localhost:8000/docs
- **Backend** : http://localhost:4000/health
- **RedisInsight** : http://localhost:8001

### 4. Arrêt
```bash
docker compose down
```

## Tests automatisés (Devoir 8)

### Lancement rapide
```bash
./run_tests.sh
```

Ce script :
1. **Build** toutes les images Docker de test
2. **Démarre** Redis, MySQL, Backend et l'API RAG
3. **Attend** que les healthchecks soient verts
4. **Lance** la suite pytest complète
5. **Génère** les rapports dans `./reports/`
6. **Nettoie** les conteneurs

### Suite de tests

| Fichier | Tests | Description |
|---------|-------|-------------|
| `tests/test_health.py` | 4 | Santé des services (RAG API, Backend) |
| `tests/test_ingest.py` | 5 | Ingestion de documents dans Redis |
| `tests/test_retrieval.py` | 5 | Recherche sémantique |
| `tests/test_chat.py` | 7 | Pipeline RAG complet + intégration backend |

### Rapports
- `reports/test-output.log` — Sortie pytest complète
- `reports/test-results.xml` — Rapport JUnit (compatible CI/CD)

### Docker Compose de test
```bash
# Lancer manuellement
docker compose -f docker-compose.test.yml up --abort-on-container-exit

# Garder les services actifs après les tests
./run_tests.sh --keep
```

## Variables d'environnement

| Variable | Défaut | Description |
|----------|--------|-------------|
| `GROQ_API_KEY` | — | Clé Groq (gratuit, recommandé) |
| `OPENAI_API_KEY` | — | Clé OpenAI (payant) |
| `ANTHROPIC_API_KEY` | — | Clé Anthropic |
| `LLM_MODEL` | `gpt-3.5-turbo` | Modèle OpenAI |
| `GROQ_MODEL` | `llama3-8b-8192` | Modèle Groq |
| `DB_USER` | `stage_user` | Utilisateur MySQL |
| `DB_PASSWORD` | `stage_pass` | Mot de passe MySQL |

## Structure du projet

```
.
├── api/                    # API FastAPI RAG (Python)
│   ├── Dockerfile
│   ├── main.py
│   ├── routes.py
│   ├── requirements.txt
│   ├── rag/
│   │   ├── ingest.py       # Chunking + Redis indexing
│   │   ├── retrieval.py    # Recherche sémantique cosinus
│   │   └── generation.py   # Groq / OpenAI / Anthropic / démo
│   └── documents/          # Documents stages pré-indexés
├── backend/                # API Node.js (stages + MySQL)
│   ├── Dockerfile
│   ├── server.js
│   └── src/
│       ├── routes/
│       ├── controllers/
│       ├── models/
│       └── config/
├── frontend/               # React + Vite + Tailwind
│   ├── Dockerfile
│   ├── nginx.conf
│   └── src/
│       ├── pages/          # Home, StudentDeclare, AssistantIA, AdminStages...
│       ├── components/
│       └── services/api.js
├── tests/                  # Suite pytest (Devoir 8)
│   ├── conftest.py
│   ├── test_health.py
│   ├── test_ingest.py
│   ├── test_retrieval.py
│   ├── test_chat.py
│   └── data/test_documents.txt
├── mysql-init/             # Scripts SQL d'initialisation
│   └── 01_schema.sql
├── reports/                # Rapports de tests (généré)
├── docker-compose.yml      # Production
├── docker-compose.test.yml # Tests automatisés
├── run_tests.sh            # Script de test tout-en-un
├── .env.example
└── README.md
```

## Mode sans clé API LLM

Sans clé LLM, l'application fonctionne en **mode démo** :
- L'ingestion et la recherche sémantique fonctionnent normalement
- Le chatbot retourne les passages documentaires pertinents sans synthèse LLM
- Tous les tests passent (sauf les assertions sur la qualité des réponses générées)

Pour des réponses réelles : obtenez une clé **Groq gratuite** sur [console.groq.com](https://console.groq.com).
