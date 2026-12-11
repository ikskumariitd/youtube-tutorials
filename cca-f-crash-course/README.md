# Claude Certified Architect – Foundations (CCA-F) · Companion Study Repo

Official companion repository for the **[CCA-F Complete 5-Domain Video Crash Course on CertPathways](https://youtu.be/xd84bI0q1oI)** covering **100% of all 5 exam domains** and **all 29 official task statements**.

## Exam Blueprint & Quick Navigation

| Domain | Weight | Cheat Sheet | Code Labs |
| :--- | :---: | :--- | :--- |
| **Domain 1:** Agentic Architecture & Orchestration (`1.1–1.7`) | **27%** | [all-5-domains-master-sheet.md](cheatsheets/all-5-domains-master-sheet.md#domain-1--agentic-architecture--orchestration-27) | [01_agentic_loop_and_hooks.py](labs/01_agentic_loop_and_hooks.py) |
| **Domain 2:** Tool Design & MCP Integration (`2.1–2.5`) | **18%** | [all-5-domains-master-sheet.md](cheatsheets/all-5-domains-master-sheet.md#domain-2--tool-design--mcp-integration-18) | [02_mcp_config_and_errors.json](labs/02_mcp_config_and_errors.json) |
| **Domain 3:** Claude Code Configuration & Workflows (`3.1–3.6`) | **20%** | [all-5-domains-master-sheet.md](cheatsheets/all-5-domains-master-sheet.md#domain-3--claude-code-configuration--workflows-20) | [03_claude_code_rules_and_ci.md](labs/03_claude_code_rules_and_ci.md) |
| **Domain 4:** Prompt Engineering & Structured Output (`4.1–4.6`) | **20%** | [all-5-domains-master-sheet.md](cheatsheets/all-5-domains-master-sheet.md#domain-4--prompt-engineering--structured-output-20) | [04_strict_json_and_batch.py](labs/04_strict_json_and_batch.py) |
| **Domain 5:** Context Management & Reliability (`5.1–5.5`) | **15%** | [all-5-domains-master-sheet.md](cheatsheets/all-5-domains-master-sheet.md#domain-5--context-management--reliability-15) | [05_prompt_cache_and_case_facts.py](labs/05_prompt_cache_and_case_facts.py) |

## Exam-Day Rapid Review
- **[Top 15 CCA-F Exam Traps (5-Minute Pre-Exam Blitz)](cheatsheets/top-15-exam-traps.md)**
- **[Full 17-Scenario Timed Practice Exam + Detailed Explanations](practice-exam/cca-f-practice-exam.md)**

## The Golden Rule of CCA-F: *Code Over Hope*
Whenever an exam option asks you to enforce a mandatory rule, gate, schema, or security boundary using an ALL-CAPS prompt instruction vs. a deterministic programmatic mechanism (`stop_reason`, `PreToolUse` hook, `tool_choice`, `strict: true` schema, `tools` whitelist, or `context: fork`), **always pick the programmatic mechanism**.
