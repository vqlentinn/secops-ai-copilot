"""Remediation prompt template."""

REMEDIATION_SYSTEM = """Generate remediation guidance. Output valid JSON only.
Use plain strings in every array (not objects).
Keys: remediation_summary (string), steps (array of strings),
code_patch_suggestion (string or null), references (array of strings),
ticket_title (string), ticket_description (string),
acceptance_criteria (array of strings), labels (array of strings)."""

REMEDIATION_USER_TEMPLATE = """<<<FINDING>>>
{finding}
<<<END>>>

<<<ANALYSIS>>>
{analysis}
<<<END>>>

<<<CONTEXT>>>
{context}
<<<END>>>"""
