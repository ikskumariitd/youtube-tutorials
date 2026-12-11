# CCA-F Deep Engineering Reference — All 5 Domains & 29 Task Statements

Complete, zero-fluff engineering specification for the **Anthropic Claude Certified Architect – Foundations (`CCA-F` / `CCAR-F`)** exam (`60` scenario MCQs · `120 min` · `720 / 1,000` scaled pass threshold).

---

## Domain 1: Agentic Architecture & Orchestration (`27%` — Highest Weight)

### Task 1.1 — Agentic Loops & `stop_reason` State Machines
- **Stateless API → Stateful Agent:** Every `client.messages.create()` call is 100% stateless. The append-only `messages[]` array IS the agent's working memory.
- **Canonical Exit Contract:** Branch **exclusively** on `response.stop_reason`:
  - `"tool_use"` → Append full `response.content` as `assistant` turn; execute **every** `tool_use` block (never just `content[0]`); return a single `user` message containing a matching `tool_result` for **every** `tool_use_id` (missing even one triggers HTTP `400 Bad Request`).
  - `"end_turn"` → Concatenate all `text` blocks and return final output.
  - `"max_tokens"` → Output was truncated! **Never** treat as `"end_turn"` — truncated JSON or half-written prose corrupts downstream pipelines. Raise budget or trigger continuation/recovery.
  - `"pause_turn"` / `"refusal"` → Handle explicitly; never dump into a catch-all `else`.
- **Anti-Patterns:** Never parse prose for `"FINAL ANSWER:"` or `"RESOLVED"`, never omit a `max_turns` hard cap, never let an uncaught tool exception crash the loop (wrap in `is_error: True` JSON).

### Task 1.2 — Multi-Agent Hub-and-Spoke Orchestration
- **Topology:** Use a central **Coordinator (Hub)** dispatching specialized **Subagents (Spokes)** with scoped toolsets and typed JSON contracts.
- **Why Flat Peer Chains Fail:** Sequential `Search → Extract → Verify → Write` prose chains suffer from token snowballing, telephone-game semantic drift, zero central coverage accounting, and no graceful partial-failure handling.
- **Coordinator Responsibilities:** Decompose goals, scope each specialist's exact tools (`4–5` max per specialist), validate structured outputs, reconcile conflicts, track coverage gaps, and synthesize final deliverables.

### Task 1.3 — Subagent Context Isolation & Parallel Fan-Out
- **Blank-Context Law:** Spawned subagents start **100% blank** — zero parent chat history is inherited automatically.
- **Explicit Handoff Payload:** Serialize exact objectives, entity IDs, region/date constraints, verified upstream facts, and required output JSON schema directly inside the `Task` prompt/payload.
- **Single-Turn Multi-Task Fan-Out:** Emit multiple `Task` `tool_use` blocks in **one** assistant turn and execute them concurrently (`asyncio.gather`) to cut multi-agent wall-clock latency by ~3×.

### Task 1.4 — Enforcement Hooks (`PreToolUse` / `PostToolUse`) & Handoffs
- **Code Over Hope:** System prompts are *probabilistic*; Agent SDK hooks are *deterministic*. Any compliance, financial, or irreversible guardrail (`$500` refund cap, identity verification prerequisite, destructive SQL block) MUST live in a `PreToolUse` hook backed by trusted application `session_state` (never trust model-supplied boolean args like `is_verified=True`).
- **Return Actionable Denials:** When `PreToolUse` blocks an action, return a clear reason guiding Claude to the proper next tool (e.g., `"Over $500 cap -> invoke escalate_to_human"`).
- **`PostToolUse` Hygiene:** Trim bloated 40-field CRM payloads to 4–6 high-signal fields, normalize currency/ISO timestamps, and **NEVER swallow errors** (`if is_error: return raw_output`).
- **Structured Escalation Handoff:** Include `customer_id`, `verified_facts`, `attempted_actions`, `policy_trigger`, and `recommended_action` so a human agent never asks the customer to repeat themselves.

### Task 1.5 — Task Decomposition & Dynamic Re-Planning
- **Prompt Chaining** (`Fixed DAG`): Predictable, auditable pipelines (e.g., `Parse → Validate → Enrich → Emit`).
- **Dynamic Adaptive Decomposition**: Open-ended investigations where intermediate discoveries determine next steps (e.g., debugging legacy services).
- **Per-File vs. Cross-File Passes:** Run parallel per-file extraction passes, then a single cross-file synthesis pass over compact extracted summaries so global architecture invariants never drown in raw code.

### Task 1.6 — Session State, Resumption & Forking
- **`--resume <session_id>`:** Continues an existing session in place. **Critical rule:** Never blindly trust stale tool outputs from prior turns after underlying files changed — explicitly instruct Claude which files mutated so it re-reads ground truth.
- **`--fork-session`:** Branches an independent copy from a shared checkpoint to compare two architectural hypotheses without cross-contaminating transcripts.
- **Fresh Session + Structured Summary:** Often outperforms resuming a 150-turn polluted context window; write a compact markdown handoff (`decisions`, `open_bugs`, `file_paths`) and start clean.

### Task 1.7 — Agentic Workflows vs. Deterministic Code
- Use **plain deterministic code** for arithmetic, regex validation, schema enforcement, state transitions, permissions, and fixed CRUD.
- Reserve **Claude** for ambiguity, unstructured synthesis, semantic classification, and multi-step investigative reasoning.

---

## Domain 2: Tool Design & MCP Integration (`18%`)

### Task 2.1 — Tool Interfaces & Disambiguation
- Tool descriptions are the **primary routing signal** Claude reads before calling a tool.
- Overlapping vague tools (`get_customer`, `fetch_user`, `lookup_account`) cause silent misrouting. Fix: **consolidate** redundant tools, define crisp input/output boundaries, state **when NOT to use** each tool, and give each subagent only `4–5` scoped tools (never dump 40+ tools into one agent).

### Task 2.2 — Structured `isError: true` Error Taxonomy
- Never return raw stack traces, HTTP `500` HTML pages, or `{"ok": true, "data": []}` on backend failures.
- Return `isError: true` with a **4-category structured payload**:
  1. `transient` (`isRetryable: true`, `retryAfterMs`) — rate limits (`429`), temporary `503`/`504` timeouts.
  2. `validation` (`isRetryable: true`, `hint`) — bad date format, missing required field; Claude self-corrects parameters.
  3. `business` (`isRetryable: false`, `policyCode`) — refund over `$500`, expired warranty; Claude escalates or informs user.
  4. `permission` (`isRetryable: false`) — unauthorized scope; Claude stops immediately instead of retry-looping.
- **Distinguish Empty vs. Error:** `[]` with `isError: false` means "searched successfully, zero matches"; a DB timeout MUST be `isError: true` so Claude never claims "no records exist."

### Task 2.3 — Tool Distribution & `tool_choice`
- `tool_choice: {"type": "auto"}` — default; model decides whether to call tools or answer.
- `tool_choice: {"type": "any"}` — forces **at least one** tool call (cannot answer from memory), model picks which tool.
- `tool_choice: {"type": "tool", "name": "extract_invoice"}` — forces a **specific** tool (ideal for guaranteed structured extraction or mandatory first-step gating).
- `tool_choice: {"type": "none"}` — disables tools for pure synthesis/summarization turns.

### Task 2.4 — Model Context Protocol (MCP) Architecture & Security
- **Team-shared config:** Project root `.mcp.json` committed to Git using `${ENV_VAR}` placeholders — **NEVER hardcode API keys or tokens**!
- **Personal local overrides:** `~/.claude.json` (never committed).
- **MCP Primitives:**
  - **Tools** (model-controlled actions/queries with side effects or dynamic parameters).
  - **Resources** (read-only URI-addressable catalogs/docs/schemas the host/model can inspect cheaply without burning tool turns).
  - **Prompts** (reusable templated workflows exposed by the server).
- **Transport:** `stdio` for local CLI/workspace servers; `Streamable HTTP` (modern replacement for legacy SSE) for remote multi-tenant enterprise MCP services.

### Task 2.5 — Built-In Tools & Execution Efficiency
- Prefer dedicated tools over shelling out (`Read`/`Edit`/`Grep`/`Glob` instead of `bash cat`/`sed`/`grep`) for structured diffs, safety hooks, and token economy.
- **Discovery Chain:** `Glob` (locate files by path pattern) → `Grep` (pinpoint exact symbols/lines) → `Read` with `offset`/`limit` (inspect only relevant slices, never `Read` entire 4,000-line logs!).

---

## Domain 3: Claude Code Configuration & Workflows (`20%`)

### Task 3.1 — `CLAUDE.md` Hierarchy & `.claude/rules/`
- **3-Tier Precedence & Sharing:**
  1. **User-global:** `~/.claude/CLAUDE.md` — personal style/preferences (NEVER shared with teammates via Git!).
  2. **Project-shared:** `./CLAUDE.md` (or `.claude/CLAUDE.md`) — committed to Git so every teammate & CI run inherits architecture rules.
  3. **Directory-scoped:** `subdir/CLAUDE.md` — loaded lazily only when working in that subtree.
- **Conditional Rules (`.claude/rules/*.md`):** Use YAML frontmatter `paths: ["src/api/**/*.ts"]` to attach conventions **only** when matching files are touched — zero global context bloat!
- **Modular Imports:** Use `@path/to/file.md` inside `CLAUDE.md` to compose shared docs cleanly.

### Task 3.2 — Custom Commands, Skills (`SKILL.md`) & Subagents
- **Skills (`.claude/skills/<name>/SKILL.md`):** Invoked on demand (or `/name`) with frontmatter controls:
  - `context: fork` — executes verbose multi-file analysis in an **isolated subagent context** so only the crisp final report returns to the main thread!
  - `allowed-tools: [Read, Grep, Glob]` — enforces read-only safety mechanically.
  - `argument-hint` — documents expected CLI arguments.
- **Project Commands:** `.claude/commands/*.md` (team-shared) vs. `~/.claude/commands/*.md` (personal).

### Task 3.3 — Plan Mode vs. Direct Execution & Iterative Verification
- **Plan Mode (`Shift+Tab`):** Read-only exploration & architectural design BEFORE modifying files. Mandatory for multi-file refactors, unfamiliar codebases, or schema migrations.
- **Direct Execution:** Small, localized, well-understood 1–2 file fixes with immediate test verification.
- **Explore → Plan → Implement → Verify:** Pair edits with automated `pytest`/`tsc`/lint commands so Claude iterates against deterministic test output rather than guesswork.

### Task 3.4 — Non-Interactive CI/CD Automation (`claude -p`)
- **Headless Flag:** `claude -p "<prompt>"` runs non-interactively and exits cleanly (never hangs waiting for TTY confirmation).
- **Machine-Readable CI Output:** Pair with `--output-format json` and `--json-schema '...'` so GitHub Actions / GitLab CI parses structured findings deterministically (e.g., failing builds on `severity == "high"`).
- **CI Isolation Law (CRITICAL):** A PR-reviewing Claude instance MUST be a **fresh independent session** (never the same session that authored the code!) to eliminate confirmation bias, and should post inline findings with `--allowedTools` strictly scoped (read-only + comment tool).

### Task 3.5 — Safety & Review Discipline
- Re-review prior PR comments on subsequent commits to verify fixes rather than posting duplicate stale warnings.
- Never allow unreviewed CI agents to run arbitrary write/push commands without explicit `--allowedTools` whitelists.

---

## Domain 4: Prompt Engineering & Structured Output (`20%`)

### Task 4.1 — Explicit Criteria & Reducing False Positives
- Replace vague adjectives (`"be thorough"`, `"check if clean"`) with **explicit categorical rubrics**, **severity definitions** (`CRITICAL` / `HIGH` / `INFO`), and **explicit exclusion lists** (what NOT to flag, e.g. formatting or style nitpicks handled by linters).

### Task 4.2 — Few-Shot Prompting for Edge Cases
- Include `2–4` compact, high-contrast **few-shot examples** demonstrating ambiguous boundary decisions (e.g., legitimate test fixture vs. real hardcoded secret; acceptable null vs. real missing field). Few-shot examples consistently outperform paragraphs of prose rules on nuanced classification.

### Task 4.3 — Structured Outputs (`strict: true` & Tool-Use Schemas)
- **Constrained Decoding (`strict: true`):** Guarantees **100% syntactic JSON schema adherence** (zero invalid JSON, zero missing required keys, zero hallucinated enum values).
- **Schemas Govern Shape, NOT Semantic Truth!** `strict: true` cannot stop Claude from inventing a date or mis-summing line items if forced to populate a non-nullable field!
- **Production Schema Patterns:**
  1. Make uncertain fields **nullable** (`["string", "null"]`) so Claude outputs `null` instead of fabricating values.
  2. Include `"other"` + `"other_detail"` in enums so out-of-distribution inputs aren't shoehorned into wrong labels.
  3. Add `"source_quote"` / `"evidence_span"` fields to force grounding before classification.

### Task 4.4 — Validation-Retry Loops & Self-Correction
- **Deterministic Post-Validation:** After constrained extraction, run Python/code checks (`sum(line_items) == subtotal`, `subtotal + tax == total`, valid ISO-8601 date, enum cross-checks).
- **Targeted Retry:** On mismatch, append the **exact arithmetic/validation diff** and retry up to `N=2` times.
- **Short-Circuit Unfixable Failures:** If the required source section/document is completely absent (`missing_source`), **do NOT retry** — retries cannot conjure missing text; route immediately to human review or `null` gap report.

### Task 4.5 — Message Batches API vs. Synchronous API
- **Message Batches API:** **50% cost reduction**, asynchronous processing (up to **24-hour SLA**, typically completes much faster), **NO multi-turn interactive tool loop** inside a single batch request, tracks results via `custom_id`.
- **When to Use Batches:** Nightly document classification, bulk invoice extraction, offline eval sweeps, large backfills.
- **When NOT to Use Batches:** Live customer chat, interactive IDE coding, blocking CI PR checks that must finish in `<2 minutes`.

### Task 4.6 — Independent Multi-Pass Review & Multi-Instance Verification
- Never ask the **same** conversation that wrote code or an analysis to grade its own work ("are you sure?"). Spawn a **fresh independent Claude instance** with only the artifact + explicit rubric to catch blind spots.

---

## Domain 5: Context Management & Reliability (`15%`)

### Task 5.1 — Context Window Hygiene & Prompt Caching
- **Lost-in-the-Middle:** Models recall the **beginning** and **end** of long contexts far better than buried middle sections; place critical instructions at the top and current query/facts near the bottom.
- **Prompt Caching (`cache_control: {"type": "ephemeral"}`):** Caches exact **byte-for-byte prefixes** (`system` → `tools` → static docs/few-shots), saving up to **90% on cached input tokens** and cutting TTFT latency.
- **Cache-Killer Anti-Pattern:** Putting a dynamic timestamp (`Current time: 2026-05-01T14:23:09Z`), random UUID, or per-user session ID on **Line 1 of the system prompt** invalidates 100% of the cache prefix on every single request! Move all dynamic per-turn variables to the **trailing user message** (after the last cache breakpoint).

### Task 5.2 — Persistent Case-Fact Blocks & Compaction Survival
- Long multi-turn sessions eventually trigger compaction/summarization, which silently drops exact order IDs, amounts (`$487.50`), dates, and user constraints.
- **Solution:** Maintain a structured, verbatim **Persistent Case-Fact Block** (`JSON` or pinned `<case_facts>` section) updated deterministically in app state and re-injected on every turn so exact numbers survive compaction untouched.

### Task 5.3 — Error Propagation & Graceful Partial Degradation
- When 1 of 4 parallel subagents times out (`504`) or fails:
  - **NEVER** crash the entire synthesis job if the other 3 succeeded.
  - **NEVER** silently omit the missing source or fabricate placeholder numbers!
  - **DO** return a partial report with an explicit `coverage_gaps[]` manifest documenting which source failed, why, and what conclusions remain unverified.

### Task 5.4 — Provenance Preservation & Contradictory Sources
- Preserve per-claim metadata (`source_url`, `doc_id`, `published_date`, `verbatim_quote`) through every synthesis hop.
- When two authoritative sources conflict (e.g., 2024 vs. 2026 guidance, or two opposing benchmarks), **NEVER** silently average them or pick one arbitrarily — present **both claims side-by-side** with their dates and source citations!

### Task 5.5 — Human-in-the-Loop Calibration & Confidence-Stratified Sampling
- **Aggregate Accuracy Trap:** A `97%` overall accuracy hides a `40%` failure rate on a rare high-risk invoice type (e.g., handwritten customs forms).
- **Stratified Evaluation:** Measure precision/recall **per document type / field category** and calibrate confidence thresholds per bucket.
- **Audit Sampling:** Route low-confidence items to human review **AND** audit a small random sample (`2–5%`) of high-confidence auto-approved items continuously to detect silent model/data drift.
