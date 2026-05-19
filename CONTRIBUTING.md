# Contribuer

## Setup dev

```bash
make install
cp .env.example .env
make dev
make test
make lint
```

## Standards

- **Python 3.11+**, typage strict (`mypy` sur `src/`)
- **Ruff** pour lint + format
- Tests unitaires pour toute logique métier nouvelle
- Pas de secrets dans le repo (`.env` est gitignored)

## Workflow Git

1. Branche depuis `main` : `feat/...` ou `fix/...`
2. `make lint test` avant PR
3. Mettre à jour `docs/` si comportement utilisateur change

## Structure

```
src/api/       → HTTP, dashboard
src/agent/     → LangGraph + prompts
src/retrieval/ → RAG
src/llm/       → LiteLLM, Ollama, normalisation JSON
src/schemas/   → Contrats Pydantic
tests/         → unit + integration
docs/          → guides utilisateur
```

## Ajouter un parser scanner

1. Implémenter `parse_*_json` dans `src/parsers/`
2. Enregistrer dans `src/api/routes/findings.py`
3. Ajouter fixture dans `data/sample_findings/`
4. Tests dans `tests/unit/test_parsers.py`
