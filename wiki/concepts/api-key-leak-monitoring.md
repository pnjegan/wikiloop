# API Key Leak Monitoring

API key leak monitoring refers to the practice of tracking public code repositories in real-time to detect accidentally exposed API keys, credentials, and other sensitive authentication tokens.

## Overview

Developers frequently commit code to public repositories without realizing they've included sensitive credentials. API key leak monitoring services scan these repositories continuously to identify exposed keys before they can be exploited by malicious actors.

## How It Works

Monitoring services like [apiradar.live](https://apiradar.live) operate by:

1. **Real-time GitHub monitoring** — Scanning public commits as they happen
2. **Pattern matching** — Using regular expressions and heuristics to identify credential formats
3. **Service detection** — Recognizing keys from specific platforms (OpenAI, Claude/Anthropic, Gemini/Google, AWS, etc.)
4. **Public exposure** — Making discovered keys visible to encourage revocation

## Common Leaked Credentials

- **LLM API keys** — OpenAI, Anthropic (Claude), Google (Gemini)
- **Cloud provider keys** — AWS, Azure, GCP
- **Payment processor tokens** — Stripe, PayPal
- **Database credentials** — Connection strings, passwords
- **OAuth tokens** — GitHub, Twitter, etc.

## Security Implications

### For Key Owners
- **Financial risk** — Leaked API keys can incur unexpected charges
- **Data exposure** — Compromised credentials may grant access to sensitive data
- **Service abuse** — Keys can be used for spam, fraud, or other malicious purposes

### For Service Providers
- **Reputation damage** — Large-scale key leaks reflect poorly on security practices
- **Support burden** — Increased ticket volume for key revocations
- **Cost absorption** — Some providers eat fraudulent usage costs

## Prevention Strategies

1. **Environment variables** — Store credentials outside of code
2. **Git hooks** — Use pre-commit hooks to detect secrets before pushing
3. **Secret scanning tools** — Employ tools like git-secrets, truffleHog, or GitHub's built-in scanning
4. **Access patterns** — Use short-lived tokens and narrow scopes
5. **`.gitignore` discipline** — Properly exclude configuration files

## Detection Tools

- **apiradar.live** — Public real-time leak tracker
- **GitHub Secret Scanning** — Built-in detection with partner notification
- **GitGuardian** — Commercial secret detection platform
- **TruffleHog** — Open-source secret scanner
- **Gitleaks** — Fast, lightweight secret detection

## Response Protocol

When a key is discovered:

1. **Immediate revocation** — Assume the key is compromised
2. **Audit usage logs** — Check for unauthorized access
3. **Generate new credentials** — Create replacement keys
4. **Update deployment** — Rotate keys across all environments
5. **Review commit history** — Ensure no other secrets were exposed

## Related Concepts

- [[secret-management]] — Proper credential storage and rotation
- [[security-automation]] — Automated detection and response
- [[devsecops]] — Security integrated into development workflows
- [[github-security]] — Platform-specific protection mechanisms
- [[credential-stuffing]] — Related attack vector using leaked credentials

## References

- apiradar.live — Real-time API key leak tracker
- GitHub Secret Scanning documentation
- OWASP Secret Management Cheat Sheet