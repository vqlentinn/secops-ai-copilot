# Roadmap

## Fait (v0.1)

- [x] API ingest/triage (Semgrep, Trivy, Gitleaks)
- [x] LangGraph : classify → retrieve → rerank → analyze → critic → remediate → validate
- [x] RAG Qdrant + fixtures CVE/OWASP/policies
- [x] Modes mock / réel / Ollama
- [x] Dashboard web + export Markdown
- [x] Eval golden dataset + CI GitHub Actions
- [x] Observabilité Prometheus + Langfuse (optionnel)

## Prochaines étapes (priorité)

### P1 — Crédibilité produit

- [ ] Ingestion CVE via API NVD (remplacer fixtures)
- [ ] Job CI exemple : Semgrep → POST ingest automatique
- [ ] Réduire appels LLM (batch ou fusion de nœuds) pour latence

### P2 — Qualité

- [ ] Gate `make eval` en CI (seuil configurable)
- [ ] Tests intégration Ollama optionnels
- [ ] Aligner version Qdrant server/client (upgrade image)

### P3 — Prod-ready

- [ ] Auth production (API keys par tenant)
- [ ] Postgres + migrations
- [ ] Déploiement Helm / Docker compose prod
- [ ] Webhook Jira / Slack

## Non prévu (hors scope PoC)

- Remplacer Semgrep/Trivy (ce sont les sources, pas le copilot)
- Scan du code source directement (le CI envoie les rapports)
