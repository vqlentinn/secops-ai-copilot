"""Track LLM token usage and cost against a cap."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.core.config import Settings


@dataclass
class CostTracker:
    """Accumulates cost for a single request/graph run."""

    settings: Settings
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    _model_costs: dict[str, float] = field(
        default_factory=lambda: {
            "mock": 0.0,
            "anthropic/claude-3-5-sonnet-20241022": 3.0 / 1_000_000,
            "mistral/mistral-small-latest": 0.2 / 1_000_000,
        }
    )

    def record(self, model: str, tokens_in: int, tokens_out: int) -> None:
        self.tokens_in += tokens_in
        self.tokens_out += tokens_out
        rate = self._model_costs.get(model, 1.0 / 1_000_000)
        self.cost_usd += (tokens_in + tokens_out) * rate

    def check_cap(self) -> None:
        if self.cost_usd > self.settings.llm_cost_cap_usd:
            from src.core.exceptions import LLMError

            raise LLMError(
                f"LLM cost cap exceeded: ${self.cost_usd:.4f} > ${self.settings.llm_cost_cap_usd}"
            )
