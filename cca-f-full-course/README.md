# Claude Certified Architect – Foundations (CCA-F) — Extensive Full Course Companion Repo

> Official free companion repository for the **CertPathways 3.5-Hour Faceless Extensive Full Course** covering **100% of all 5 Official Domains, 29 Task Statements, 6 Published Production Scenarios, 6 Zero-API-Key Labs, and a Complete 60-Question Timed Mock Exam**.

---

## Repository Map

| Folder / File | What's Inside |
| :--- | :--- |
| [`cheatsheets/all-5-domains-deep-reference.md`](cheatsheets/all-5-domains-deep-reference.md) | Complete deep engineering reference covering all **5 domains & 29 official task statements** (`1.1`–`5.5`) |
| [`cheatsheets/top-25-exam-traps.md`](cheatsheets/top-25-exam-traps.md) | All **25 high-frequency CCA-F exam traps** (5 golden rules per domain) + 4 Classic Distractor Archetypes |
| [`scenarios/all-6-official-scenarios.md`](scenarios/all-6-official-scenarios.md) | End-to-end cross-domain architectural blueprints for all **6 Anthropic published production scenarios** |
| [`practice-exam/cca-f-60q-mock-exam.md`](practice-exam/cca-f-60q-mock-exam.md) | Full-length **60-question, 120-minute simulated CCA-F exam** with full distractor rationales & `720/1000` estimator |
| [`labs/01_agentic_loop_and_hooks.py`](labs/01_agentic_loop_and_hooks.py) | **Labs 1A & 1B:** `stop_reason` loop, parallel `tool_use_id` pairing, `PreToolUse` `$500`/identity firewall & `PostToolUse` CRM trimmer |
| [`labs/02_mcp_config_and_errors.py`](labs/02_mcp_config_and_errors.py) | **Lab 2:** Production `.mcp.json` (`${ENV_VAR}`), MCP Resources vs. Tools, and 4-category `isError: true` taxonomy simulator |
| [`labs/03_claude_code_ci_and_rules.md`](labs/03_claude_code_ci_and_rules.md) | **Lab 3:** Ready-to-copy `./CLAUDE.md`, `.claude/rules/*.md` YAML globs, `context: fork` `SKILL.md`, and GitHub Actions `claude -p` CI workflow |
| [`labs/04_strict_json_and_batch.py`](labs/04_strict_json_and_batch.py) | **Lab 4:** `strict: true` nullable JSON schema, arithmetic validation retry loop, missing-source short-circuit, and Batch vs. Sync cost calculator |
| [`labs/05_prompt_cache_and_case_facts.py`](labs/05_prompt_cache_and_case_facts.py) | **Lab 5:** Byte-prefix Prompt Cache HIT vs. Line-1 Timestamp MISS simulator + Persistent Verbatim Case-Fact Block engine |
| [`labs/06_multi_agent_provenance_sim.py`](labs/06_multi_agent_provenance_sim.py) | **Lab 6:** Hub-and-Spoke single-turn parallel fan-out, blank-context handoffs, side-by-side provenance conflicts, and graceful `504` partial degradation |

---

## Quick Start (Zero API Key Needed!)

All Python labs run locally with standard Python 3.10+ (zero external billing or API keys required):

```bash
python labs/01_agentic_loop_and_hooks.py
python labs/02_mcp_config_and_errors.py
python labs/04_strict_json_and_batch.py
python labs/05_prompt_cache_and_case_facts.py
python labs/06_multi_agent_provenance_sim.py
```

---

## 7-Day Pass Playbook (`720+ / 1,000`)
1. **Days 1–2:** Run all 6 labs locally and deliberately break/fix each guardrail.
2. **Days 3–4:** Study all 6 published scenario blueprints in `scenarios/all-6-official-scenarios.md`.
3. **Days 5–6:** Take `practice-exam/cca-f-60q-mock-exam.md` in one strict 120-minute sitting (target **≥ 50 / 60**).
4. **Day 7:** Review `cheatsheets/top-25-exam-traps.md` and apply **Code Over Hope · Nothing Is Automatic · Schemas Govern Shape, Not Truth**!

---

## Full Course Chapter Timestamps (`3:08:51`)

```text
00:00   0.0 Course Cold Open & What Makes CCA-F Different
13:18   1.1 Domain 1 Launch — Agentic Loops & stop_reason State Machines
22:58   1.2 & 1.3 Hub-and-Spoke Coordinators & Subagent Context Isolation
31:12   1.4 & 1.5 Programmatic Gates, Human Handoffs & Agent SDK Hooks
39:33   1.6 & 1.7 Task Decomposition, Session State & Domain 1 Capstone
47:46   2.1 & 2.2 Domain 2 Launch — Tool Descriptions & Structured Errors
57:13   2.3 Specialist Tool Scoping & Mastering All 4 tool_choice Modes
1:05:11 2.4 & 2.5 MCP Architecture, .mcp.json, Resources & Least Privilege
1:14:45 3.1 & 3.4 Domain 3 Launch — CLAUDE.md Hierarchy & .claude/rules/ Globs
1:24:14 3.2, 3.3 & 3.5 Plan Mode, Custom Skills (context: fork) & Iterative Habits
1:32:32 3.6 Headless Claude Code in CI/CD, Independent Review & Domain 3 Finale
1:41:16 4.1 & 4.2 Domain 4 Launch — Explicit Rubrics & Targeted Few-Shot Prompting
1:48:50 4.3 & 4.4 Guaranteed JSON (strict: true), Nullability & Validation Retries
1:57:40 4.5 & 4.6 Message Batches API, Multi-Pass Reviews & Domain 4 Finale
2:05:48 5.1–5.3 Domain 5 Launch — Context Decay, Escalation & Provenance
2:15:47 5.4 & 5.5 Lost-in-the-Middle, Graceful Degradation & Prompt Caching (Lab 5)
2:25:00 6.0 Part 6 Launch — Dissecting All 6 Official CCA-F Exam Scenarios
2:34:34 6.4 Official Exam Scenarios #4, #5 & #6 End-to-End Synthesis
2:44:19 7.0 Final Boss Mock Exam Sprint — 13 Cross-Domain Questions (Q48–Q60)
3:00:06 7.1 Course Finale — Top 25 CCA-F Exam Traps & 7-Day Study Playbook
```
