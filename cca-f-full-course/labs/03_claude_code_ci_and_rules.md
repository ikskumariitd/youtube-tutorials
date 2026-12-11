# Lab 3: Production Claude Code Configuration, Scoped Skills & Headless CI/CD

Copy-pasteable templates demonstrating **Domain 3 (`Tasks 3.1 – 3.5`)**:
1. Team-shared `./CLAUDE.md` with `@import` modularity
2. Path-scoped `.claude/rules/payments-api.md` (zero global context bloat!)
3. Isolated read-only `.claude/skills/security-audit/SKILL.md` (`context: fork`)
4. Non-interactive GitHub Actions PR review workflow (`claude -p --output-format json --json-schema`)

---

## 1. Team-Shared `./CLAUDE.md` (Commit to Git!)

```markdown
# Project Engineering Standards (Shared Team Memory)

## Build & Verification Commands
- Unit tests: `pytest tests/unit -q`
- Type check: `mypy src/`
- Lint: `ruff check src/ tests/`

## Non-Negotiable Architecture Rules
- All external HTTP calls MUST enforce explicit timeouts and structured `isError` wrappers.
- Financial mutations (`refund`, `payout`) MUST pass deterministic `PreToolUse` / service-layer gates.
- Never hardcode secrets or tokens in source files or `.mcp.json` — use `${ENV_VAR}` references.

## Detailed References
@docs/architecture-invariants.md
@docs/api-error-codes.md
```

> **Exam Rule (`Task 3.1`):** Universal team rules belong in `./CLAUDE.md` (committed to Git). Personal preferences belong in `~/.claude/CLAUDE.md` (never shared).

---

## 2. Path-Scoped Rule: `.claude/rules/payments-api.md`

```markdown
---
paths:
  - "src/payments/**/*.py"
  - "tests/payments/**/*.py"
---

# Payments Service Rules (Loaded ONLY When Touching `payments/`)

- Every refund endpoint MUST require an `idempotency_key` UUID header.
- Amounts MUST use `decimal.Decimal` (never binary `float` for currency arithmetic).
- Refunds exceeding `$500.00` MUST return `EscalationRequired` and write an audit log entry.
- Run `pytest tests/payments -v` before declaring any payment change complete.
```

> **Exam Rule (`Task 3.1`):** Use YAML frontmatter `paths:` inside `.claude/rules/*.md` so specialized domain instructions load conditionally only when matching files are touched — preventing root `CLAUDE.md` bloat!

---

## 3. Isolated Skill: `.claude/skills/security-audit/SKILL.md`

```markdown
---
name: security-audit
description: Read-only security & secrets scan across changed modules without polluting the main session.
context: fork
allowed-tools:
  - Read
  - Grep
  - Glob
argument-hint: "<target-directory>"
---

# Security Audit Workflow ($ARGUMENTS)

1. Use `Glob` to enumerate source files under `$ARGUMENTS`.
2. Use `Grep` to check for hardcoded credentials, SQL string interpolation, unvalidated shell calls, and missing auth decorators.
3. Read only matching slices using `Read` with `offset` and `limit`.
4. Return a crisp Markdown table of `CRITICAL` and `HIGH` findings ONLY (`file:line`, `category`, `minimal_fix`).
5. **Exclusions (DO NOT FLAG):** formatting, docstrings, test fixtures under `tests/fixtures/`, or linter-enforced style nits.
```

> **Exam Rule (`Task 3.2`):** `context: fork` runs verbose file exploration in an isolated subagent context so only the concise summary returns to your main session. `allowed-tools` enforces read-only safety mechanically!

---

## 4. Headless Independent CI Review: `.github/workflows/claude-pr-review.yml`

```yaml
name: Independent Claude Code PR Review

on:
  pull_request:
    types: [opened, synchronize]

permissions:
  contents: read
  pull-requests: write

jobs:
  claude-review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Generate PR Diff
        run: git diff origin/${{ github.base_ref }}...HEAD > pr.diff

      - name: Run Fresh Independent Claude Review (Headless JSON Schema)
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          SCHEMA='{"type":"object","properties":{"summary":{"type":"string"},"blocking":{"type":"boolean"},"findings":{"type":"array","items":{"type":"object","properties":{"file":{"type":"string"},"line":{"type":"integer"},"severity":{"type":"string","enum":["CRITICAL","HIGH","MEDIUM","LOW"]},"category":{"type":"string"},"message":{"type":"string"},"suggested_fix":{"type":"string"}},"required":["file","line","severity","category","message","suggested_fix"],"additionalProperties":false}}},"required":["summary","blocking","findings"],"additionalProperties":false}'

          claude -p "Review pr.diff as an independent senior security and reliability architect. Flag ONLY concrete correctness bugs, security flaws, race conditions, or contract breaks. EXCLUDE formatting, naming preferences, and lint issues. Set blocking=true ONLY if any CRITICAL or HIGH finding exists." \
            --output-format json \
            --json-schema "$SCHEMA" \
            --allowedTools "Read,Grep,Glob" \
            > review_output.json

      - name: Fail CI Deterministically on Blocking Findings
        run: |
          python3 -c "
          import json, sys
          data = json.load(open('review_output.json'))
          result = data.get('structured_output', data)
          print(json.dumps(result, indent=2))
          if result.get('blocking'):
              print('::error::Blocking CRITICAL/HIGH findings detected by Claude PR Review.')
              sys.exit(1)
          "
```

> **Exam Rules (`Tasks 3.4, 4.1, 4.5, 4.6`):**
> - Always use `claude -p` + `--output-format json` + `--json-schema` for deterministic CI parsing.
> - Always run a **fresh independent session** (never self-review inside the coding session).
> - Use **synchronous** CI execution (never Message Batches API) for blocking PR checks.
