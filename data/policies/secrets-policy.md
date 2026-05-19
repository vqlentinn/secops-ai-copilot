# Internal Policy: Secrets Management

- No API keys or passwords in source code.
- Use environment variables or HashiCorp Vault.
- Gitleaks must pass on every PR.
- Rotate credentials within 24h if exposed.
