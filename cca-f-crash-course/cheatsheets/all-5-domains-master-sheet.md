# CCA-F Master Cheat Sheet — All 5 Official Domains (29 Task Statements)

---

## Domain 1 — Agentic Architecture & Orchestration (27%)
- **1.1 Agentic Loops:** Branch strictly on `stop_reason` (`tool_use` → execute & append `tool_result`; `end_turn` → done; `max_tokens` → handle truncation).
- **1.2 Hub-and-Spoke Coordinator:** Route work through a central coordinator that synthesizes results and enforces contracts—never unmanaged flat agent-to-agent prose chains.
- **1.3 Subagent Isolation & Spawning:** Subagents start with **blank context**. Pass explicit inputs/goals in `Task` calls; emit multiple `Task` tool blocks in one assistant turn for parallel execution.
- **1.4 Programmatic Gates & Human Handoffs:** Enforce mandatory ordering (e.g., verify identity before refund) in code, not prompts. Escalation handoffs must be **self-contained** (customer ID, facts, actions taken, exact open decision).
- **1.5 Agent SDK Hooks:** `PreToolUse` enforces deterministic guardrails (block/approve/modify before execution). `PostToolUse` normalizes outputs/logging without swallowing errors.
- **1.6 Task Decomposition:** Single Agent (bounded linear tasks) vs. Fixed Pipeline (deterministic stages) vs. Dynamic Parallel Coordinator (open-ended multi-domain research/code analysis).
- **1.7 Session State:** `--resume` (+ explicitly inform Claude of external file edits), `fork_session` (branch A/B explorations), Fresh Session + Structured Summary (discard stale dead ends).

---

## Domain 2 — Tool Design & MCP Integration (18%)
- **2.1 Routing-Optimized Descriptions:** Include (1) exact single purpose, (2) input format + concrete examples, (3) **explicit negative boundaries** (`DO NOT USE FOR...; use sibling_tool`), (4) output shape & edge cases.
- **2.2 Structured Errors:** Always set `isError: true` + `errorCategory` + `isRetryable` (`true` for Transient 429/503 & Validation with fix hint; `false` for Business Rule & 403 Permission). Never return silent `[]` on outages or raw 60-line tracebacks.
- **2.3 Distribution & `tool_choice`:** Cap specialists at **4–5 tools**. `auto` (text or tool), `any` (must call a tool), `{"type": "tool", "name": "X"}` (forced exact schema), `none` (final synthesis).
- **2.4 MCP Scoping & Resources:** Shared team servers in git-committed `.mcp.json` using `${ENV_VAR}` expansion (zero hardcoded secrets); personal servers in `~/.claude.json`. Use **MCP Resources** for read-only schemas/catalogs to avoid wasted exploratory tool calls.
- **2.5 Least Privilege & Built-In Tools:** Read-only roles get `["Read", "Grep", "Glob"]` only. Prefer `Grep`, `Glob`, `Edit`, `Write` over raw `Bash`.

---

## Domain 3 — Claude Code Configuration & Workflows (20%)
- **3.1 `CLAUDE.md` Hierarchy:** `~/.claude/CLAUDE.md` (personal, not in git) → `./CLAUDE.md` (team-shared in git) → `subdir/CLAUDE.md` (lazy-loaded per directory). Use `@path` imports to keep root `CLAUDE.md` concise.
- **3.2 Plan Mode (`/plan`):** Use for multi-file refactors, unfamiliar modules, migrations, and architectural ambiguity; use direct execution for small, bounded single-file fixes.
- **3.3 Custom Skills & Slash Commands:** Team skills in `.claude/skills/<name>/SKILL.md`; personal in `~/.claude/skills/`. Add `context: fork` to isolate verbose audits/research from the main conversation window.
- **3.4 Path-Specific Rules (`.claude/rules/`):** Commit `.claude/rules/*.md` with YAML frontmatter `paths: ["**/*.test.ts"]` to apply cross-cutting rules repo-wide only when matching files are touched.
- **3.5 Iterative Refinement:** Concrete input/output examples, test-driven feedback loops, `@file` references, `/compact` between phases, `/clear` between unrelated tasks.
- **3.6 Headless CI/CD:** Use `claude -p ... --output-format json --json-schema ... --allowedTools ...` in a **fresh independent reviewer session** separate from the authoring session.

---

## Domain 4 — Prompt Engineering & Structured Output (20%)
- **4.1 Explicit Criteria:** Replace vague instructions ("be careful") with explicit severity rubrics (`CRITICAL`/`HIGH`/`IGNORE`) and concrete categories.
- **4.2 Few-Shot Examples:** Provide 2–4 targeted edge-case input→output pairs showing both true positives and acceptable patterns to skip.
- **4.3 Guaranteed JSON (`tool_use` + `strict: true`):** Guarantees schema syntax, **not** semantic accuracy. Make uncertain fields nullable (`["string", "null"]`) + `"other"` enum fallback so Claude emits `null` instead of hallucinating.
- **4.4 Validation & Retry Loops:** Append concrete validator error messages into retries; stop retrying when failure stems from missing source information.
- **4.5 Message Batches API:** 50% cheaper, ≤24h SLA, single-turn only (no interactive tool loops). Use for async overnight audits/evals — never live users or blocking pre-merge CI gates.
- **4.6 Multi-Pass Reviews:** Split large PRs into parallel **per-file detail passes** + an independent **cross-file integration pass** to prevent attention dilution.

---

## Domain 5 — Context Management & Reliability (15%)
- **5.1 Context Decay & Case-Fact Blocks:** Trim verbose tool payloads and pin exact transactional IDs, amounts, dates, and statuses in a verbatim **Persistent Case-Fact Block** outside prose summarization.
- **5.2 Programmatic Escalation:** Escalate deterministically on explicit user request, policy gap/exception, or bounded retry exhaustion — never rely on self-reported LLM confidence scores or sentiment alone.
- **5.3 Provenance Handoffs:** Preserve `{claim, source_url, doc_name, date, excerpt}` across subagents; surface conflicting authoritative sources side-by-side with dates.
- **5.4 Lost-in-the-Middle & Graceful Degradation:** Place critical instructions at top/bottom; on partial subagent outages, return **verified partial results + explicit coverage gaps**.
- **5.5 Prompt Caching:** Byte-identical prefix matching — put **static content first** (System → Tools → Reference Docs with `cache_control: {"type": "ephemeral"}`) and **dynamic per-request data LAST** (timestamps, session IDs, user message).
