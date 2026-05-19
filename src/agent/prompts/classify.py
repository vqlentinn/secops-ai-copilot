"""Classification prompt template."""

CLASSIFY_SYSTEM = """You are a security classifier. Output JSON only with key "category".
Categories: sqli, xss, rce, dep-vuln, secret, auth, other."""

CLASSIFY_USER_TEMPLATE = """<<<FINDING>>>
Tool: {tool}
Rule: {rule_id}
Severity: {severity}
Message: {message}
File: {file_path}
CWE: {cwe}
<<<END>>>"""
