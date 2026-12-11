# All 6 Official CCA-F Production Scenarios — Complete Architectural Blueprints

The CCA-F exam draws every question from **6 published production engineering scenarios**. Mastering how all 5 domains interlock inside each scenario turns tricky multi-paragraph exam stems into instant pattern recognition.

---

## Scenario #1: Customer Support Resolution Agent
**Goal:** Automate order inquiries, identity checks, warranty lookups, refunds, and escalations without policy violations or customer friction.

### Production Architecture
1. **Loop & Tools (`D1.1`, `D2.1`, `D2.3`):** `stop_reason`-driven loop with `4–5` crisp, non-overlapping tools (`verify_customer_identity`, `get_order_details`, `process_refund`, `escalate_to_human`).
2. **Deterministic Policy Firewall (`D1.4`):**
   - `PreToolUse` checks **trusted server `session_state["identity_verified"]`** before allowing `process_refund` or PII reads (never trust model-supplied `verified=True`).
   - `PreToolUse` hard-blocks `process_refund` when `amount_usd > 500.0` and returns an actionable denial steering Claude to `escalate_to_human`.
   - `PostToolUse` trims 40-field raw CRM blobs to 4–6 fields while passing `is_error=True` untouched.
3. **Structured Error Taxonomy (`D2.2`):** Distinguish `transient` (`503` payment gateway retry) vs. `business` (outside 30-day return window — do not retry) vs. `validation` (malformed `ORD-` ID).
4. **Compaction Survival (`D5.2`):** Pin `customer_id`, `order_id`, `amount_usd`, and `verification_status` inside a verbatim **Persistent Case-Fact Block** so long support threads never lose exact figures.
5. **Escalation Handoff (`D1.4`):** Emit structured summary (`verified_facts`, `attempted_actions`, `policy_trigger`, `recommended_action`) so human agents resume seamlessly.

**Top Exam Traps:** Relying on system prompt text for the `$500` refund cap; passing raw 40-field CRM JSON into context; summarizing exact dollar amounts during compaction.

---

## Scenario #2: Code Generation & Claude Code Team Rollout
**Goal:** Standardize a multi-repo engineering org using Claude Code with consistent conventions, safe skills, and zero-bloat context.

### Production Architecture
1. **Config Hierarchy (`D3.1`):**
   - `./CLAUDE.md` (committed to Git) for universal team build/test commands & architecture invariants.
   - `.claude/rules/*.md` with YAML `paths:` globs (e.g., `paths: ["services/payments/**/*.py"]`) so framework/domain rules load ONLY when relevant files are edited.
   - `~/.claude/CLAUDE.md` strictly for individual developer ergonomics (never team standards).
2. **Scoped Skills (`D3.2`):** `.claude/skills/security-audit/SKILL.md` with `context: fork` + `allowed-tools: [Read, Grep, Glob]` so verbose multi-file scans never pollute the main coding window.
3. **Workflow Discipline (`D3.3`):** Use **Plan Mode** (`Shift+Tab`) for cross-file refactors before editing; use `Glob → Grep → Read(offset, limit)` instead of reading giant files whole; verify every edit against automated tests.
4. **Session Hygiene (`D1.6`):** Use `--fork-session` to test competing designs; when using `--resume`, explicitly name modified files so Claude re-reads fresh disk state.

**Top Exam Traps:** Putting team standards in `~/.claude/CLAUDE.md`; stuffing 15,000 tokens of path-specific rules into root `CLAUDE.md`; running verbose audits without `context: fork`.

---

## Scenario #3: Multi-Agent Research & Synthesis System
**Goal:** Produce cited executive research briefs across financial filings, legal docs, and market feeds with high speed and zero hallucinated statistics.

### Production Architecture
1. **Hub-and-Spoke Topology (`D1.2`):** Central `Coordinator` decomposes the research question and dispatches scoped specialists (`FilingsAgent`, `LegalAgent`, `MarketAgent`), each with `4–5` dedicated tools.
2. **Blank-Context Explicit Handoffs (`D1.3`):** Because subagents start **100% blank**, every `Task` call serializes exact scope (`region`, `date_range`, `entities`), objectives, and required JSON provenance schema.
3. **Single-Turn Parallel Fan-Out (`D1.3`):** Coordinator emits all 3 `Task` calls in a **single assistant turn** (`asyncio.gather`) to slash latency by ~65%.
4. **Provenance & Conflict Preservation (`D5.4`):** Every claim carries `{claim, source_url, published_date, verbatim_quote}`. Contradictory authoritative sources are rendered **side-by-side with dates**, never averaged or silently resolved.
5. **Graceful Partial Degradation (`D5.3`):** If `MarketAgent` hits `504 Timeout`, Coordinator still synthesizes `FilingsAgent` + `LegalAgent` and attaches an explicit `coverage_gaps[]` manifest — never crashes the whole run and never fabricates missing market data.

**Top Exam Traps:** Assuming subagents inherit parent chat history; chaining agents sequentially in free-form prose; silently dropping or fabricating data when one source times out.

---

## Scenario #4: Developer Productivity & MCP Tooling Platform
**Goal:** Connect engineering assistants to Jira, GitHub, Postgres, and internal docs via MCP with secure credentials and reliable tool routing.

### Production Architecture
1. **Secure Shared Config (`D2.4`):** Commit project `.mcp.json` using `${JIRA_TOKEN}` / `${GITHUB_TOKEN}` env var interpolation — zero plaintext secrets in Git. Personal servers stay in `~/.claude.json`.
2. **Resources vs. Tools (`D2.4`):** Expose static schemas, API specs, and service catalogs as **MCP Resources** (cheap read-only URIs) and reserve **MCP Tools** for parameterized queries & mutations.
3. **Tool Disambiguation (`D2.1`):** Consolidate overlapping wrappers (`search_tickets`, `find_issues`, `query_jira` → single `search_jira_issues` with crisp parameters & negative guidance).
4. **Structured `isError` & Empty Distinction (`D2.2`):** Distinguish empty search results (`[]`, `isError: false`) from auth/timeout failures (`isError: true`, `category: "permission" | "transient"`).
5. **Prompt Caching (`D5.1`):** Keep static `system` + MCP tool definitions at the front with `cache_control: {"type": "ephemeral"}`; keep per-request timestamps/user IDs strictly in the trailing user message.

**Top Exam Traps:** Hardcoding API tokens in `.mcp.json`; dumping 45 MCP tools onto every agent; returning `[]` without `isError: true` on DB connection failures; placing timestamps on Line 1 of the system prompt.

---

## Scenario #5: Automated CI/CD Code Review Pipeline
**Goal:** Run reliable, low-noise, deterministic Claude PR reviews inside GitHub Actions with machine-readable gating.

### Production Architecture
1. **Headless Structured Execution (`D3.4`):** Invoke `claude -p "<rubric>" --output-format json --json-schema '<schema>'` so CI parses findings reliably and exits non-zero only on `CRITICAL`/`HIGH` issues.
2. **Independent Fresh Reviewer (`D3.4`, `D4.6`):** The review job MUST run in a **fresh isolated session** completely separate from any coding agent that authored the PR, preventing confirmation bias.
3. **Noise-Eliminating Rubrics (`D4.1`, `D4.2`):** Define explicit severity tiers, explicit **do-not-flag exclusions** (formatting, import order, lint-covered style), and 2–3 few-shot examples of true bugs vs. false positives.
4. **Large PR Architecture (`D1.5`):** Run parallel per-file diff checks followed by a lightweight cross-file architecture/contract pass so large PRs don't suffer lost-in-the-middle blindness.
5. **Re-Review Hygiene (`D3.5`):** Pass prior unresolved review comments into follow-up commits so Claude verifies fixes instead of spamming duplicate alerts.
6. **Batch vs. Sync (`D4.5`):** Use **synchronous** `claude -p` for blocking PR checks (`<2 min`), NOT Message Batches API (`24h SLA`).

**Top Exam Traps:** Using Message Batches API for blocking PR checks; asking the same coding session to self-review; writing vague `"find all issues"` prompts without exclusions.

---

## Scenario #6: High-Volume Structured Document Extraction Pipeline
**Goal:** Extract structured JSON from tens of thousands of invoices, contracts, and forms overnight with high precision, low cost, and auditable quality.

### Production Architecture
1. **Cost-Optimal Batch Processing (`D4.5`):** Submit nightly/backfill jobs via the **Message Batches API** (`50%` cost discount, `custom_id` correlation, up to 24h SLA).
2. **Schema-First Constrained Decoding (`D4.3`):** Use `strict: true` (or `tool_choice: {"type": "tool", "name": "..."}`) with **nullable fields** (`["string", "null"]`), `"other"` + `"other_detail"` enum escape hatches, and mandatory `"source_quote"` evidence fields.
3. **Deterministic Validation + Targeted Retry (`D4.4`):** Run code-level math checks (`sum(items) == subtotal`, `subtotal + tax == total`) and retry up to `2×` with the exact discrepancy. **Short-circuit immediately** (zero retries!) when the source document lacks the requested section (`missing_source`).
4. **Confidence-Stratified Human Review (`D5.5`):** Track accuracy **per document type & field**, NOT just aggregate accuracy (`97%` overall can mask `40%` accuracy on handwritten customs forms). Route low-confidence items to humans + randomly sample `2–5%` of high-confidence items to catch drift.

**Top Exam Traps:** Assuming `strict: true` prevents semantic hallucination; retrying infinitely on missing source text; trusting 97% aggregate accuracy without per-category stratification; using synchronous calls for 50,000 nightly offline PDFs.
