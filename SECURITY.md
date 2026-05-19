# Security — Threat model & OWASP LLM

> PoC d'apprentissage — ce document décrit l'intention de mitigation, pas une certification.

## Threat model (résumé)

| Menace | Impact | Mitigation prévue |
|--------|--------|-------------------|
| Prompt injection via finding | Détournement agent | Rebuff + heuristiques + délimiteurs |
| Fuite PII dans logs/réponses | Conformité | Presidio input/output |
| Hallucination remédiation | Patch incorrect | RAG forcé + citations + self-critic |
| Coût LLM illimité | DoS financier | Rate limit + cost cap |
| Empoisonnement RAG | Mauvais conseils | Sources signées, pas d'upload arbitraire (PoC) |
| Fuite clés API | Compromission | Env vars, Gitleaks CI |

## Mapping OWASP LLM Top 10

| ID | Risque | Statut PoC | Implémentation |
|----|--------|------------|----------------|
| LLM01 | Prompt injection | 🟡 Planifié | `src/guardrails/`, middleware |
| LLM02 | Sensitive disclosure | 🟡 Planifié | Presidio |
| LLM03 | Supply chain | 🟡 Planifié | SBOM CycloneDX CI |
| LLM04 | Model DoS | 🟡 Planifié | Rate limit, cost cap |
| LLM05 | Improper output | 🟡 Planifié | Pydantic strict, pas d'exec |
| LLM06 | Excessive agency | 🟢 OK | Pas de tools externes au graph |
| LLM07 | System prompt leak | 🟢 OK | Pas de secrets dans prompts |
| LLM08 | Vector weakness | 🟡 Planifié | Ingestion contrôlée |
| LLM09 | Misinformation | 🟡 Planifié | RAG + citation check |
| LLM10 | Unbounded consumption | 🟡 Planifié | Rate limit + `llm_cost_cap_usd` |

Détail : [docs/owasp_llm_mapping.md](./docs/owasp_llm_mapping.md).

## Auth

- Header `X-API-Key` (voir `.env.example`)
- En dev : clé optionnelle si `APP_ENV=development`

## Signalement

Pour ce PoC : ouvrir une issue GitHub avec le label `security`.
