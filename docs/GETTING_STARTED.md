# Guide de démarrage

## Prérequis

- Python 3.11+
- [uv](https://github.com/astral-sh/uv)
- Docker (pour Qdrant)
- Optionnel : [Ollama](https://ollama.com) pour LLM local

## Installation

```bash
git clone <repo-url> secops-ai-copilot && cd secops-ai-copilot
make install
```

## Profils de configuration

| Profil | Fichier | Usage |
|--------|---------|--------|
| **Démo rapide** | `.env.example` → `.env` | Mock LLM + RAG mémoire, pas de Docker |
| **RAG réel** | `.env.real.example` → `.env` | bge-m3 + Qdrant |
| **Local complet** | `.env.ollama.example` → `.env` | Ollama + Qdrant (recommandé sur Mac) |

```bash
cp .env.ollama.example .env   # ou .env.example pour le plus léger
```

## Démarrage par profil

### A — Démo minimale (2 min)

```bash
cp .env.example .env
make dev
open http://localhost:8000/docs
```

### B — RAG réel (Qdrant)

```bash
cp .env.real.example .env
make dev-real
```

### C — Ollama + Qdrant (recommandé)

```bash
ollama pull mistral
cp .env.ollama.example .env
make dev-real
```

## Premier test

```bash
# Terminal 2 — ingest + triage (2-5 min avec Ollama)
make demo

# Ou smoke automatisé (API déjà lancée)
make smoke

# Dashboard
open http://localhost:8000/dashboard
```

## Vérifications

```bash
make check          # services + config
./scripts/smoke.sh  # API doit tourner
make test           # tests unitaires
```

## Dépannage

| Problème | Solution |
|----------|----------|
| Port 8000 occupé | `lsof -i :8000` puis tuer le process ou changer `API_PORT` |
| Qdrant down | `docker compose up -d qdrant` |
| Ollama 500 | `ollama list`, vérifier `OLLAMA_BASE_URL` |
| Dashboard vide | `Cmd+Shift+R`, champ API key vide en dev |
| Triage lent | Normal avec Ollama (~2-5 min/finding) ; `RERANKER_ENABLED=false` pour gagner RAM |

## CI : Semgrep → ingest

En local après un scan :

```bash
semgrep scan --config p/python --json -o /tmp/semgrep.json src
make ingest-file FILE=/tmp/semgrep.json TRIAGE=1
```

Sur GitHub : workflow **Semgrep → Copilot ingest** (manuel ou lundi 06h UTC).

Voir [ARCHITECTURE.md](../ARCHITECTURE.md) pour le détail technique.
