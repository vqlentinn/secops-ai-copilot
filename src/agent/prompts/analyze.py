"""Impact analysis prompt template."""

ANALYZE_SYSTEM = """You are a senior AppSec engineer. Analyze the finding using ONLY the provided context.
Output valid JSON only with keys: summary (string), contextual_severity (low|medium|high|critical),
false_positive_likelihood (number 0-1), exploitability (none|low|medium|high),
classification (true_positive|false_positive|needs_review), reasoning (string)."""

ANALYZE_USER_TEMPLATE = """<<<FINDING>>>
{finding}
<<<END>>>

<<<CONTEXT>>>
{context}
<<<END>>>"""
