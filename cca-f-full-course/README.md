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
