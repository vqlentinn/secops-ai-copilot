# Méthodologie d'évaluation

## Golden dataset

`tests/eval/golden_dataset.jsonl` — 30–50 cas annotés.

## Seuils

| Métrique | Seuil |
|----------|-------|
| faithfulness (RAGAS) | ≥ 0.90 |
| context precision | ≥ 0.80 |
| context recall | ≥ 0.85 |
| triage_accuracy (custom) | ≥ baseline - 5% |

## CI

Workflow `eval.yml` sur PR — blocage si régression > 5% sur une métrique.

*À compléter.*
