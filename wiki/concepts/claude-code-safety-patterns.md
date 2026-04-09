---
explored: false
confidence: high
wiki_role: article
---

# Claude Code Safety Patterns

Claude Code implements a comprehensive 4-layer security model for controlling AI tool execution through defense-in-depth mechanisms. This framework addresses dangerous pattern detection, production safety, and enterprise governance requirements.

## 4-Layer Security Architecture

Claude Code's defense model consists of four distinct layers:

### Layer 1: Interactive Prompts
Permission modes that control user approval workflows:

- **default**: Ask before each edit and bash execution
- **acceptEdits**: Auto-approve edits, ask for bash
- **plan**: Read-only mode (blocks all operations)
- **dontAsk**: Auto-approve all operations (high risk)
- **bypassPermissions**: Disabled security (never use in production)

### Layer 2: Allow/Deny Rules
Pattern-based rules in `settings.json` with precedence: `deny` > `ask` > `allow` > default behavior.

### Layer 3: Hooks
Event-driven scripts that intercept tool calls:

- **PreToolUse**: Blocks execution with `exit 2` for validation
- **PostToolUse**: Audit-only logging and output scanning
- **SessionStart**: Configuration integrity checks
- **PermissionRequest**: Custom approval workflows

### Layer 4: Sandbox Isolation
OS-level isolation using native sandbox runtime (v2.1.0+) with configurable filesystem, network, and process restrictions.

## Threat Detection Patterns

Security patterns map to threat taxonomy from `machine-readable/threat-db.yaml`:

- **T001 Code Injection**: Detected by `dangerous-actions-blocker.sh`
- **T003 Prompt Injection**: Caught by `prompt-injection-detector.sh`
- **T004 Destructive Operations**: Blocked by pattern matching
- **T007 Supply Chain**: Validated by `mcp-config-integrity.sh`
- **T008 Data Exfiltration**: Prevented by `output-secrets-scanner.sh`

## Production Safety Rules

Six non-negotiable rules for production deployment:

1. **Port Stability**: Never change backend/frontend ports
2. **Database Safety**: Always backup before destructive SQL operations
3. **Feature Completeness**: Never ship TODO or placeholder code
4. **Infrastructure Lock**: Docker/env changes require explicit permission
5. **Dependency Safety**: Audit new dependencies for vulnerabilities
6. **Pattern Following**: Conform to existing codebase conventions

## Secrets and Credential Protection

The `output-secrets-scanner.sh` hook prevents data leakage by scanning tool outputs for:

- AWS access keys
- Database credentials
- Private keys and certificates
- Bearer tokens
- Environment variables containing secrets

## Known Security Limitations

Architectural bypasses requiring mitigation:

1. **Bash Indirection**: `Read(.env)` blocked but `Bash(cat .env)` may succeed
2. **Rename Attack**: Moving files to bypass path-based restrictions
3. **Symlink Bypass**: Creating symbolic links to access blocked files

**Mitigation**: Use `PreToolUse` hooks that analyze command strings rather than just file paths.

## Configuration Structure

Safety patterns are configured through:

- `.claude/settings.json`: Permission rules and patterns
- `.claude/hooks/`: Event-driven security scripts
- `machine-readable/threat-db.yaml`: Threat intelligence database
- Hook templates in `examples/hooks/bash/`

## Related Concepts

- Hook system provides the event-driven foundation
- Model Context Protocol enables secure tool integration
- Production AI reliability depends on these safety mechanisms
- Enterprise governance requires comprehensive audit trails