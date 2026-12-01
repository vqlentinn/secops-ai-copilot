# SecOps AI Copilot

PoC **AI Copilot DevSecOps** : triage automatisé de findings SAST / SCA / secrets, enrichissement RAG (CVE, OWASP, politiques) et remédiation actionnable.

> **Disclaimer** — projet d'apprentissage et de démonstration. Ne pas déployer en production sans audit sécurité et durcissement opérationnel.

## Status

Proof of concept built solo. Ingestion, the LangGraph pipeline, the API, the dashboard and the evaluation harness run end to end on 36 golden cases. The committed `eval_results/baseline.json` was produced in mock-LLM mode: it checks the pipeline, not model quality. Next step: the same evaluation with a real model through Ollama.

## Ce que fait le copilot

1. **Ingère** Semgrep, Trivy, Gitleaks (`POST /api/v1/findings/ingest`)
2. **Orchestre** un graphe LangGraph (classify → retrieve → rerank → analyze → critic → remediate → validate)
3. **Enrichit** via Qdrant + bge-m3 (+ reranker optionnel)
4. **Produit** verdict, analyse, remédiation, brouillon ticket Jira
5. **Expose** API REST, dashboard web, métriques Prometheus, traces Langfuse (optionnel)

Architecture détaillée : [ARCHITECTURE.md](./ARCHITECTURE.md) · Sécurité : [SECURITY.md](./SECURITY.md)

## Démarrage rapide

```bash
make install
cp .env.example .env          # mode démo (mock LLM + RAG mémoire)
make dev                      # → http://localhost:8000/docs
make demo                     # ingest + triage sample
```

**Dashboard** : http://localhost:8000/dashboard

Guide complet (Ollama, Qdrant, dépannage) : **[docs/GETTING_STARTED.md](./docs/GETTING_STARTED.md)**

## Profils de configuration

| Profil | Fichier | LLM | RAG |
|--------|---------|-----|-----|
| Démo rapide | `.env.example` | mock | mémoire |
| RAG réel | `.env.real.example` | mock | Qdrant + bge-m3 |
| Local complet | `.env.ollama.example` | Ollama | Qdrant + bge-m3 |

```bash
# Mac M1 — stack locale recommandée
ollama pull mistral
cp .env.ollama.example .env
make dev-real
```

## Commandes utiles

| Commande | Description |
|----------|-------------|
| `make dev` | API en mode mock |
| `make dev-real` | Qdrant + seed + API RAG réel |
| `make check` | Vérif config + services |
| `make smoke` | Smoke E2E (API doit tourner) |
| `make test` | Tests unitaires |
| `make eval` | Évaluation golden dataset |
| `make print-triage ID=...` | Export Markdown d'un triage |

## API

| Endpoint | Description |
|----------|-------------|
| `GET /health` | Liveness |
| `GET /ready` | Readiness (Qdrant, Ollama si configurés) |
| `GET /metrics` | Prometheus |
| `POST /api/v1/findings/ingest` | Ingest + triage optionnel |
| `GET /api/v1/triage/{id}` | Dernier triage d'un finding |
| `GET /dashboard` | UI de visualisation |

Header optionnel : `X-API-Key` (défaut dev : `dev-key-change-me`)

## Stack

| Composant | Technologie |
|-----------|-------------|
| API | FastAPI |
| Agents | LangGraph |
| LLM | LiteLLM → Claude / Mistral / **Ollama** |
| RAG | Qdrant + bge-m3 + bge-reranker |
| Persistance | SQLite |
| Observabilité | Langfuse, Prometheus |

## Structure du repo

```
src/api/        HTTP + dashboard
src/agent/      LangGraph + prompts
src/retrieval/  RAG (Qdrant, embeddings)
src/llm/        LiteLLM, normalisation JSON
docs/           guides utilisateur
tests/          unit, integration, eval
data/           fixtures, samples, DB locale
```

## Documentation

- [Guide de démarrage](./docs/GETTING_STARTED.md)
- [Roadmap](./docs/ROADMAP.md)
- [Contribuer](./CONTRIBUTING.md)

## Évaluation

```bash
make eval
make eval-baseline   # met à jour la baseline
```

## Licence

MIT
