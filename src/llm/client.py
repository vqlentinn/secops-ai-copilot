"""LLM client with mock mode and LiteLLM fallback."""

from __future__ import annotations

import json
import re
from typing import Any

from src.core.config import Settings
from src.core.exceptions import LLMError
from src.llm.cost_tracker import CostTracker
from src.schemas.finding import Finding


class LLMClient:
    """Unified async LLM interface."""

    def __init__(self, settings: Settings, tracker: CostTracker | None = None) -> None:
        self.settings = settings
        self.tracker = tracker or CostTracker(settings=settings)
        self._use_mock = self._should_use_mock()

    def _has_api_keys(self) -> bool:
        return bool(
            self.settings.anthropic_api_key
            and self.settings.anthropic_api_key.get_secret_value()
        )

    def _uses_ollama(self) -> bool:
        models = (
            self.settings.litellm_model_primary,
            self.settings.litellm_model_classify,
            self.settings.litellm_model_fallback,
        )
        return any(m.startswith("ollama/") for m in models)

    def _should_use_mock(self) -> bool:
        if self.settings.llm_mock_mode:
            return True
        if self._has_api_keys():
            return False
        if self._uses_ollama():
            return False
        return True

    async def complete_json(
        self,
        *,
        model: str,
        system: str,
        user: str,
        finding: Finding | None = None,
        mock_key: str = "generic",
    ) -> dict[str, Any]:
        """Return parsed JSON from LLM response."""
        if self._use_mock:
            return self._mock_response(mock_key, finding, user)

        try:
            import litellm
            import os

            if model.startswith("ollama/"):
                os.environ.setdefault("OLLAMA_API_BASE", self.settings.ollama_base_url)

            response = await litellm.acompletion(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                max_tokens=self.settings.llm_max_tokens,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            usage = response.usage
            self.tracker.record(
                model,
                getattr(usage, "prompt_tokens", 0) or 0,
                getattr(usage, "completion_tokens", 0) or 0,
            )
            self.tracker.check_cap()
            return json.loads(content)
        except Exception as exc:
            raise LLMError(f"LLM call failed: {exc}") from exc

    def _mock_response(
        self,
        mock_key: str,
        finding: Finding | None,
        user: str,
    ) -> dict[str, Any]:
        self.tracker.record("mock", len(user) // 4, 128)
        text = ""
        if finding:
            text = f"{finding.rule_id} {finding.message} {finding.file_path}".lower()
        else:
            text = user.lower()

        if mock_key == "classify":
            return {"category": _infer_category(text, finding)}
        if mock_key == "analyze":
            return _mock_analyze(text, finding)
        if mock_key == "critic":
            return {"score": 0.92, "feedback": "Analysis aligns with retrieved context."}
        if mock_key == "remediation":
            return _mock_remediation(finding)
        return {"result": "ok"}

    async def complete_text(self, model: str, system: str, user: str) -> str:
        data = await self.complete_json(model=model, system=system, user=user, mock_key="generic")
        return json.dumps(data)


def _infer_category(text: str, finding: Finding | None) -> str:
    if finding and finding.tool == "gitleaks":
        return "secret"
    if finding and finding.tool == "trivy":
        return "dep-vuln"
    if "sqli" in text or "sql injection" in text or "cwe-89" in text:
        return "sqli"
    if "xss" in text or "cwe-79" in text:
        return "xss"
    if "hardcoded" in text or "secret" in text or "cwe-798" in text:
        return "secret"
    if "rce" in text or "command injection" in text:
        return "rce"
    return "other"


def _mock_analyze(text: str, finding: Finding | None) -> dict[str, Any]:
    severity = finding.severity if finding else "medium"
    fp = 0.15
    if "test" in text or "example" in text:
        fp = 0.65
    exploit = "medium"
    if "sqli" in text or "secret" in text:
        exploit = "high"
    if fp > 0.5:
        exploit = "low"
    classification = "false_positive" if fp > 0.5 else "true_positive"
    return {
        "summary": f"Contextual analysis for {finding.rule_id if finding else 'finding'}.",
        "contextual_severity": severity,
        "false_positive_likelihood": fp,
        "exploitability": exploit,
        "classification": classification,
        "reasoning": "Mock analysis based on rule metadata and severity heuristics.",
    }


def _mock_remediation(finding: Finding | None) -> dict[str, Any]:
    rule = finding.rule_id if finding else "unknown"
    return {
        "remediation_summary": f"Remediate {rule} following secure coding standards.",
        "steps": [
            "Validate the finding in the affected file.",
            "Apply the recommended secure pattern.",
            "Add regression tests.",
            "Re-run Semgrep/Trivy in CI.",
        ],
        "code_patch_suggestion": "# Use parameterized queries / validated inputs",
        "references": ["https://owasp.org/www-project-top-ten/"],
        "ticket_title": f"[Security] Fix {rule}",
        "ticket_description": f"Address security finding: {finding.message if finding else rule}",
        "acceptance_criteria": ["Finding no longer reported by scanner", "Code reviewed"],
        "labels": ["security", "secops-copilot"],
    }


def extract_json_block(text: str) -> dict[str, Any]:
    """Extract JSON from LLM text if not pure JSON."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group())
    return json.loads(text)
