# OWASP LLM Top 10 — mapping mitigations

| ID | Mitigation | Fichier / test |
|----|------------|----------------|
| LLM01 | Rebuff + classifier + delimiters | `src/guardrails/injection.py`, `tests/adversarial/` |
| LLM02 | Presidio in/out | `src/guardrails/pii.py` |
| LLM03 | CycloneDX SBOM CI | `.github/workflows/ci.yml` |
| LLM05 | `TriageResult` Pydantic strict | `src/agent/nodes/validate_output.py` |
| LLM09 | Citations obligatoires | `src/eval/metrics/citation_check.py` |
| LLM10 | slowapi + cost cap | `src/api/middleware/`, `src/llm/cost_tracker.py` |

*À compléter au fil de l'implémentation.*
