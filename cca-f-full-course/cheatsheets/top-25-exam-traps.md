# Top 25 CCA-F Exam Traps — Master Quick-Reference Grid

> Five high-frequency exam traps per official domain + the 4 recurring distractor archetypes. Review this sheet the morning of your exam!

---

## The 3 Unbreakable CCA-F Laws
1. **Code Over Hope:** System prompts guide probabilistically; `PreToolUse` hooks, state machines, and code gates enforce deterministically.
2. **Nothing Is Automatic:** Subagents start blank, caches break on byte-0 timestamps, CI hangs without `-p` — if you didn't wire it, it doesn't happen.
3. **Schemas Govern Shape, Not Truth:** `strict: true` guarantees syntax, never semantic truth — pair with nullable fields and validation loops.

---

## Domain 1 — Agentic Architecture & Orchestration (27%)
1. **String-Parsing Exit Markers:** Never check `if "DONE" in resp.text` — branch strictly on `resp.stop_reason` (`tool_use`, `end_turn`, `max_tokens`, `pause_turn`, `refusal`).
2. **Dropping Parallel `tool_use` Blocks:** Execute ALL `b.type == "tool_use"` blocks per turn and return 1-to-1 matching `tool_use_id` `tool_result`s in one user message (else HTTP `400`).
3. **Assuming Subagents Inherit History:** Subagents start **100% blank**. Explicitly serialize goals, scope, IDs, and output schemas into the `Task` payload — and emit independent `Task` blocks in **one turn** for parallel execution.
4. **Prompt-Only Security / Ordering Gates:** Enforce mandatory prerequisites (`identity_verified`) and `$500` caps inside `PreToolUse` using trusted server state — never ALL-CAPS prompts or model-supplied booleans. Send **self-contained handoff packets** on human escalation.
5. **Over-Engineered Swarms & Stale `--resume`:** Use Fixed Pipelines for known stage orders; explicitly warn Claude of out-of-band file edits on `--resume`; use `fork_session` for A/B branches; start fresh + structured summary after dead ends.

## Domain 2 — Tool Design & MCP Integration (18%)
6. **Fixing Misrouting in System Prompts:** Tool descriptions are the #1 routing lever — include purpose, concrete format examples, **explicit `DO NOT USE` negative boundaries** naming sibling tools, and output shape.
7. **Silent Empty Array `[]` on Backend Outages:** Reserve `[]` strictly for valid zero-match queries. Backend failures MUST return `isError: true` + `{errorCategory, isRetryable, message}` (`true`: `TRANSIENT`/`VALIDATION`; `false`: `BUSINESS_RULE`/`PERMISSION` 403).
8. **25-Tool Generalist Monoliths & Forced Loop Trap:** Cap specialists at **4–5 cohesive tools**. Master `tool_choice`: `auto`, `any`, forced `tool` (reset on turn 2!), and `none` (clean final synthesis while keeping `tools[]` intact for Prompt Caching!).
9. **Secrets in Git / Missing Team MCP Config:** Commit shared team servers in repo-root `.mcp.json` using `${ENV_VAR}` expansion; keep personal servers in `~/.claude.json`. Expose read-only schemas/catalogs as **MCP Resources** to eliminate exploratory tool turns.
10. **Over-Permissioned Read-Only Auditors:** Restrict read-only roles strictly to `["Read", "Grep", "Glob"]` — never raw `Bash` or `Write`. Prefer structured built-ins (`Grep`, `Glob`, `Edit`, `Write`) over shell commands everywhere.

## Domain 3 — Claude Code Configuration & Workflows (20%)
11. **Putting Team Conventions in `~/.claude/CLAUDE.md`:** Personal prefs live in `~/.claude/CLAUDE.md` (untracked); team conventions live in git-committed `./CLAUDE.md` (+ `@path` imports) and lazy-loaded `subdir/CLAUDE.md`.
12. **Bloating Root `CLAUDE.md` With Scattered File Rules:** Commit `.claude/rules/*.md` with YAML frontmatter `paths: ["**/*.test.ts"]` so cross-cutting file rules activate repo-wide ONLY when matching files are touched.
13. **Letting Noisy Custom Skills Pollute Main Context:** Commit team skills in `.claude/skills/<name>/SKILL.md` and set **`context: fork`** so 30k-token audits/scans run in an isolated forked subagent and return only a concise summary.
14. **Skipping `/plan` or Confusing `/compact` vs `/clear`:** Use `/plan` for multi-file/unfamiliar refactors; direct execution for small 1-file fixes. Run **`/compact`** between phases of ONE task; run **`/clear`** when switching to an UNRELATED ticket!
15. **Hanging CI & Self-Review Bias:** Always run `claude -p ... --output-format json --json-schema ... --allowedTools "Read,Grep,Glob" --max-turns 5` inside a **fresh independent reviewer session** — never let the authoring session approve its own diff or `grep` Markdown!

## Domain 4 — Prompt Engineering & Structured Output (20%)
16. **Vague Adjectives Causing Alert Fatigue:** Replace `"review carefully"` with explicit operational severity rubrics (`CRITICAL` / `HIGH` / `IGNORE`) separated cleanly from untrusted data via semantic XML tags (`<rubric>`, `<document>`).
17. **Positive-Only Few-Shot Bias:** Supply 2–4 concise edge-case `input -> output` pairs showing **BOTH true positives AND acceptable non-issues to skip**.
18. **Non-Nullable Strict Schemas Forcing Hallucinations:** `tool_use` + `strict: true` guarantees syntax only — make uncertain fields nullable (`["string", "null"]`) + `"other"` enum fallback so Claude emits `null` instead of fabricating missing data.
19. **Blind Retries & Retrying Missing Source Data:** Inject concrete validator error diffs into bounded retries (≤2) for fixable math/logic errors — **STOP retrying immediately** when data is genuinely absent/illegible in the source document!
20. **Message Batches SLA Mismatch & Single-Pass 40-File PRs:** Batches API = 50% cheaper, ≤24h async SLA, single-turn only (`custom_id`) — NEVER use for blocking pre-merge CI or live chat! Split large PRs into parallel **per-file detail passes** + an independent **cross-file integration pass**.

## Domain 5 — Context Management & Reliability (15%)
21. **Prose Summarization Corrupting Transactional Facts:** Trim verbose 40-field tool outputs AND pin exact IDs, amounts, dates, and statuses verbatim in a **Persistent Case-Fact Block** kept outside prose summarization.
22. **Escalating on Self-Reported Confidence or Sentiment Alone:** LLMs are miscalibrated. Escalate deterministically on explicit user request for a human, policy gap/exception, or bounded retry exhaustion.
23. **Stripping Provenance & Averaging Conflicting Sources:** Carry `{claim, doc_name, source_url, published_date, excerpt}` across every subagent handoff; surface conflicting authoritative sources **side-by-side with exact dates** (never average or silently drop one!).
24. **Burying Rules Mid-Context & Blank 500 on Partial Outages:** Place critical constraints at TOP or BOTTOM to beat Lost-in-the-Middle. When 1 subagent hits `504`, return **verified partial results + provenance + explicit coverage gap**.
25. **Busting Prompt Caching With Line-1 Timestamps:** Prompt Caching matches exact byte-identical prefixes from token 0. Put static **System -> Tools -> Static Docs (`cache_control: ephemeral`, 5-min TTL, 90% off reads) FIRST** and volatile timestamps, UUIDs & user queries **LAST**!
