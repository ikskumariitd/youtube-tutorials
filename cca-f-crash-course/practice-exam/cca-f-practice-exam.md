# CCA-F 17-Scenario Practice Exam (Mapped 1:1 to All 6 Course Modules)

Test yourself before checking the answer key at the bottom!

1. **(Mod 0 · Warmup)** A refund agent must never issue refunds over `$500` without manager approval. Adding `"NEVER REFUND OVER $500"` in all-caps to the system prompt still fails 3% of the time. Best fix?
   - A) Repeat the warning three times · B) Enforce the `$500` cap in a programmatic `PreToolUse` hook/gate returning `isError: true` · C) Lower temperature to `0.0` · D) Switch to a longer system prompt
2. **(Mod 1 · Task 1.1)** Your Python agent loop stops when `"DONE"` appears in Claude's assistant text, causing premature exits when Claude mentions `"DONE"` inside a plan. Best fix?
   - A) Tell Claude not to say `"DONE"` · B) Branch strictly on `response.stop_reason` (`"tool_use"` vs `"end_turn"` vs `"max_tokens"`) · C) Loop exactly 5 times · D) Regex-parse for JSON
3. **(Mod 1 · Task 1.3)** A coordinator spawns a `billing-checker` subagent via `Task`, but the subagent doesn't know the customer's email from turn 1. Why?
   - A) Subagents start with blank context—pass all required context explicitly in the `Task` payload · B) Increase `max_tokens` · C) Subagents only read `~/.claude.json` · D) Enable `temperature: 0`
4. **(Mod 1 · Task 1.5)** You want to normalize tool JSON responses and block calls to `delete_prod_db` reliably. Which hooks apply?
   - A) `PostToolUse` for both · B) `PreToolUse` to block unsafe calls before execution; `PostToolUse` to normalize outputs without swallowing errors · C) Prompt warnings only · D) `PreToolUse` to edit database schemas
5. **(Mod 1 · Task 1.7)** A teammate merged a major schema migration into `models/order.py` overnight before you `--resume` your Claude Code refactor. Safest action?
   - A) `--resume` silently (Claude auto-scans every file) · B) `--resume` and explicitly inform Claude what changed (or instruct it to re-read `models/order.py`) · C) `fork_session` to refresh DB schemas · D) Lower `max_tokens`
6. **(Mod 2 · Task 2.2)** Your MCP order-lookup server catches a `503 Service Unavailable` and returns `{"orders": []}` with `isError: false`, causing the agent to tell customers they have no orders. Best fix?
   - A) Ask Claude to double-check empty lists · B) Return `isError: true` with `errorCategory: "TRANSIENT"` and `isRetryable: true` · C) Dump raw Python stack traces · D) Set `temperature: 0.0`
7. **(Mod 2 · Task 2.3)** Your invoice pipeline passes `extract_invoice` and `flag_anomaly`, but on 8% of docs Claude replies with prose instead of calling either tool. Best API parameter?
   - A) Add `"YOU MUST CALL A TOOL"` · B) Set `tool_choice: {"type": "any"}` · C) Raise `max_tokens` · D) Set `tool_choice: {"type": "auto"}`
8. **(Mod 2 · Task 2.5)** You deploy a `security-audit` subagent to scan a production repo for hardcoded secrets. Best least-privilege tool config?
   - A) `["Bash", "Read", "Write"]` + prompt warning · B) Strictly `["Read", "Grep", "Glob"]` · C) Full MCP write + `PostToolUse` revert · D) Zero tools + paste 500 files
9. **(Mod 3 · Task 3.4)** TypeScript tests (`*.test.ts`) span 18 feature folders, and you want mocking rules loaded only when editing tests without bloating non-test turns. Best config?
   - A) `~/.claude/CLAUDE.md` · B) `.claude/rules/testing.md` committed to git with YAML `paths: ["**/*.test.ts"]` · C) Copy `CLAUDE.md` into 18 folders · D) Paste rules manually
10. **(Mod 3 · Task 3.3)** Your `/audit-deps` skill prints massive diagnostic logs that overflow your main refactor session. Best frontmatter fix?
    - A) Move into `~/.claude/CLAUDE.md` · B) Add `context: fork` to `SKILL.md` frontmatter · C) Run in Plan Mode · D) Raise `max_tokens`
11. **(Mod 3 · Task 3.6)** Your GitHub Actions PR review hangs waiting for TTY input and breaks your JSON parser with prose. Best fix?
    - A) Pipe `yes | claude` · B) Run `claude -p ... --output-format json --json-schema ... --allowedTools ...` in a fresh reviewer session · C) Review inside the author's `--resume` session · D) Use interactive `/plan` in CI
12. **(Mod 4 · Task 4.3)** Your extractor uses `tool_use` + `strict: true` with `due_date` required non-null, causing Claude to fabricate dates when absent. Best fix?
    - A) Lower `temperature` · B) Make `due_date` nullable (`["string", "null"]`) and instruct `null` when absent · C) Parse Markdown with regex · D) Retry 5 times
13. **(Mod 4 · Task 4.5)** Lead proposes moving both a 3-minute blocking pre-merge PR check and an overnight 50,000-doc audit to Message Batches API. Best recommendation?
    - A) Move both to Batches · B) Use Batches for the overnight audit; keep blocking pre-merge PR checks synchronous · C) Use Batches for pre-merge checks · D) Keep both synchronous
14. **(Mod 4 · Task 4.6)** A single-pass 16-file PR review misses cross-file contract regressions and spams nitpicks. Best redesign?
    - A) Raise `max_tokens` + ALL-CAPS prompt · B) Explicit severity rubric + few-shot examples + per-file passes followed by an independent cross-file integration pass · C) Ask author session to review twice · D) Review only 3 files
15. **(Mod 5 · Task 5.1)** Summarizing billing history every 10 turns drops exact invoice amounts and customer IDs from turn 2. Best fix?
    - A) Disable summarization · B) Pin exact transactional IDs, amounts, and dates in a verbatim Persistent Case-Fact Block + trim tool outputs · C) Ask Claude its confidence 1–10 · D) Raise temperature
16. **(Mod 5 · Task 5.5)** Prompt caching shows 0% cache hit rate on a 40k-token system prompt because line 1 injects a live UTC timestamp. Why?
    - A) Caching fails >10k tokens · B) Changing line 1 invalidates the entire prefix hash — move dynamic metadata to the very end after the cached static prefix · C) Caching needs `tool_choice: "none"` · D) Ephemeral cache lasts 500ms
17. **(Mod 5 · Task 5.4)** In a 3-subagent research pipeline, `market-data` times out (504) while `financials` and `legal` succeed. Best coordinator behavior?
    - A) Abort with empty 500 · B) Synthesize verified financial & legal findings with full provenance while explicitly flagging the market-data coverage gap · C) Estimate market data from memory · D) Silently omit market data

---

## Answer Key
**All 17 Scenarios:** **B**! *(Every single question contrasts a classic CCA-F exam distractor — prompt hope, raw stack traces, silent empty lists, blocking batch SLAs, or self-review — against the deterministic, production-grade Anthropic architecture pattern.)*
