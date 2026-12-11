# CCA-F Lab 03 — Path-Specific Rules, Forked Skills & Headless CI/CD (Domain 3)

## 1. Path-Specific Rule (`.claude/rules/testing.md` — Task 3.4)
```markdown
---
paths:
  - "**/*.test.ts"
  - "tests/**"
---
# TypeScript Testing Standards
- Always mock external HTTP clients using `msw`; never hit live staging endpoints.
- Assert exact error codes rather than substring-matching error messages.
```

## 2. Isolated Forked Skill (`.claude/skills/audit-deps/SKILL.md` — Task 3.3)
```markdown
---
name: audit-deps
description: Audit package manifests for vulnerable or pinned dependencies without polluting the main conversation.
context: fork
allowed-tools:
  - Read
  - Grep
  - Glob
---
Inspect all `package.json` and lockfiles and return ONLY a concise markdown table of high/critical findings.
```

## 3. Headless Independent PR Review in GitHub Actions (Task 3.6)
```bash
claude -p "Review the pull request diff against .claude/rules/security.md" \
  --output-format json \
  --json-schema ./ci/pr-review-schema.json \
  --allowedTools Read,Grep,Glob
```
> Always spawn a **fresh reviewer session** separate from the session that wrote the code to prevent confirmation bias.
