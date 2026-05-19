# Architecture — SecOps AI Copilot

## Vue d'ensemble

```mermaid
flowchart TB
    subgraph CI[CI Pipeline]
        S[Semgrep]
        T[Trivy]
        G[Gitleaks]
    end

    CI -->|JSON| API[FastAPI Gateway]
    API --> GR[Guardrails: PII + injection]
    GR --> LG[LangGraph Agent]

    subgraph LG[LangGraph Triage]
        C[classify]
        R[retrieve parallel]
        RR[rerank]
        A[analyze]
        SC[self_critic]
        GR2[generate_remediation]
        V[validate_output]
        C --> R --> RR --> A --> SC
        SC -->|score < 0.85| A
        SC --> GR2 --> V
    end

    LG --> KB[(Qdrant: CVE / OWASP / policies)]
    LG --> DB[(SQLite findings + history)]
    LG --> LF[Langfuse traces]
    API --> PM[Prometheus /metrics]
```

## Modules

| Module | Responsabilité |
|--------|----------------|
| `src/api` | REST, auth, rate limit, middleware guardrails |
| `src/parsers` | Normalisation findings scanners |
| `src/schemas` | Contrats Pydantic partagés |
| `src/agent` | State machine LangGraph |
| `src/retrieval` | Embeddings, Qdrant, reranker, chunking |
| `src/ingestion` | Peuplement bases CVE/OWASP/policies |
| `src/llm` | LiteLLM router, cost tracking |
| `src/guardrails` | Presidio, injection (à venir) |
| `src/observability` | Langfuse, Prometheus |
| `src/eval` | RAGAS + métriques custom |
| `src/storage` | Persistance findings/triage |

## État LangGraph (`AgentState`)

Versionné (`STATE_VERSION`). Champs clés :

- Entrée : `finding`, `tenant_id`
- RAG : `retrieved_chunks`, `reranked_chunks`
- LLM : `category`, `analysis`, `triage_result`
- Contrôle : `critic_retries`, `validation_retries`, `errors`
- Trace : `trace_id`

Checkpointer SQLite : `./data/langgraph_checkpoints.db` (séparé de la DB app).

## Collections Qdrant

| Collection | Contenu |
|------------|---------|
| `cve_kb` | CVE NVD (sample 50 en dev) |
| `owasp_kb` | Top 10, ASVS, cheat sheets |
| `internal_policies` | Politiques tenant-scoped |

Chunking parent-child : 500 tokens (enfant), 2000 (parent). Phase 1 : dense embeddings uniquement.

## Profils Docker

- **minimal** : `qdrant` seul
- **full** : `qdrant` + `postgres` + `langfuse`

## Décisions techniques

- **LiteLLM** : routing multi-provider + fallback Ollama
- **Pydantic v2** : validation stricte entrées/sorties agent
- **structlog** : logs JSON en prod, console en dev
- **uv** : gestion deps rapide

## Prochaines étapes

1. Implémenter nodes `classify` puis `retrieve`/`rerank`
2. Wrapper Qdrant + fixtures CVE offline
3. Endpoints `POST /api/v1/findings/ingest` et triage
