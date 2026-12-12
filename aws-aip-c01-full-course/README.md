# AWS Certified Generative AI Developer – Professional (`AIP-C01`) — Complete Companion Repo

> **Official Companion Repository** for the **CertPathways** Full Course on YouTube (`@CertPathways`).
> Everything here is **100% free**, offline-runnable (zero AWS billing or API keys needed), and aligned to the **2026 AWS `AIP-C01` Exam Guide** (5 Domains · 20 Task Statements · 75 Questions · 180 Minutes · 750 Passing Score).

---

## Repository Map

| Folder | Contents |
| :--- | :--- |
| [`practice-exam/aws-aip-c01-65q-mock-exam.md`](practice-exam/aws-aip-c01-65q-mock-exam.md) | All **65 timed Pro-level scenario questions (`Q1–Q65`)** solved across Episodes 01–19 with full answer key & distractor autopsies |
| [`cheatsheets/all-5-domains-reference.md`](cheatsheets/all-5-domains-reference.md) | Complete rapid-reference guide covering all **5 Official Domains** (`31% / 26% / 20% / 12% / 11%`) and all **20 Task Statements** |
| [`cheatsheets/top-25-exam-traps.md`](cheatsheets/top-25-exam-traps.md) | The **Top 25 deadliest `AIP-C01` exam traps** (Episode 20 exam-night cram sheet) |
| [`blueprints/five-pro-architectures.md`](blueprints/five-pro-architectures.md) | All **5 End-to-End AWS Pro Reference Architectures** (Episode 18 synthesis) |
| [`labs/01` – `labs/06`](labs/) | **6 Zero-API-Key Runnable Python Labs** verifying every core exam pattern locally |

---

## Quick Start — Run All 6 Zero-API-Key Labs Locally (Python 3.10+)

```bash
python labs/01/lab1_vector_store_selector.py   # Multi-Tenant Pre-Filter vs. Post-Filter & Vector Store Triage
python labs/02/lab2_rag_chunking_rerank.py     # Hierarchical Chunking, Hybrid BM25+Vector RRF & SQL/GraphRAG Routing
python labs/03/lab3_bedrock_agent_roc.py       # Bedrock Agent Lambda Reads vs. Return-of-Control (ROC) HITL Writes
python labs/04/lab4_converse_retry_stream.py   # Converse Adaptive Retries, Full Jitter & DynamoDB Idempotency
python labs/05/lab5_guardrails_grounding.py    # Bedrock Guardrails PII Anonymize, Prompt Attack, Grounding & AR Check
python labs/06/lab6_rag_eval_harness.py        # Golden RAG Evaluation CI/CD Regression Gate
```

---

## Official `AIP-C01` Domain Weights & Video Timestamps (`2:48:31`)

| Domain | Weight | Course Episodes |
| :--- | :---: | :--- |
| **Domain 1:** Foundation Model Integration, Data Management, and Compliance | **31%** | `ep02–ep06` |
| **Domain 2:** Implementation and Integration | **26%** | `ep07–ep10` |
| **Domain 3:** AI Safety, Security, and Governance | **20%** | `ep11–ep13` |
| **Domain 4:** Operational Efficiency and Optimization for GenAI Applications | **12%** | `ep14–ep15` |
| **Domain 5:** Testing, Validation, and Troubleshooting | **11%** | `ep16–ep17` |
| **Synthesis, 5 Pro Blueprints, Final Boss Sprint & Top 25 Traps** | — | `ep18–ep20` |

### Exact Episode Chapters (20 Milestones)
- `00:00` — **EP01:** Cold Open (3 Brutal AWS Traps), Exam Blueprint, AWS AI Stack, 3 Laws & Q1–Q2
- `10:34` — **EP02:** Domain 1 (`1.1–1.2`): Requirements, FM Selection, Inference Params & 5-Rung Customization Ladder (Q3–Q5)
- `20:55` — **EP03:** Domain 1 (`1.3`): Data Validation, Multimodal ETL (BDA/Textract) & Pre-Embed PII Gates (Q6–Q8)
- `30:03` — **EP04:** Domain 1 (`1.4`): Vector Store Architecture, HNSW/Quantization, Multi-Tenant Pre-Filter & **Lab 1** (Q9–Q11)
- `39:21` — **EP05:** Domain 1 (`1.5`): Advanced RAG — Hierarchical Chunking, Hybrid+Rerank, SQL/GraphRAG & **Lab 2** (Q12–Q14)
- `47:45` — **EP06:** Domain 1 (`1.6`): Prompt Management, Forced JSON, Injection Defense & **D1 Cheat Sheet** (Q15–Q17)
- `55:54` — **EP07:** Domain 2 (`2.1`): Bedrock Agents, Return of Control (ROC), Multi-Agent, AgentCore & **Lab 3** (Q18–Q20)
- `1:04:35` — **EP08:** Domain 2 (`2.2`): Bedrock Tiers (On-Demand/CRIS/PT), Custom Import, SageMaker & Shadow/Canary (Q21–Q23)
- `1:13:03` — **EP09:** Domain 2 (`2.3–2.4`): Bedrock APIs, Async SQS/Step Functions, Bedrock Flows & **Lab 4** (Q24–Q26)
- `1:21:21` — **EP10:** Domain 2 (`2.5`): Lambda Response Streaming, WebSockets, CDK IaC & **D2 Cheat Sheet** (Q27–Q29)
- `1:28:20` — **EP11:** Domain 3 (`3.1`): Amazon Bedrock Guardrails (6 Pillars), Grounding, AR Checks, `ApplyGuardrail` & **Lab 5** (Q30–Q33)
- `1:37:41` — **EP12:** Domain 3 (`3.2`): AWS PrivateLink Zero-Egress, CRIS IAM, KMS CMKs & Data Privacy (Q34–Q36)
- `1:45:07` — **EP13:** Domain 3 (`3.3–3.4`): CloudTrail vs. Invocation Logging (WORM), SCP/Config, Responsible AI & **D3 Cheat Sheet** (Q37–Q39)
- `1:52:33` — **EP14:** Domain 4 (`4.1–4.2`): Prompt Caching (-90%), Valkey Semantic Cache, Batch (-50%) & Prompt Routing (Q40–Q43)
- `2:00:54` — **EP15:** Domain 4 (`4.3`): CloudWatch `p95` Metrics, X-Ray Tracing, App Inference Profiles & **D4 Cheat Sheet** (Q44–Q46)
- `2:07:56` — **EP16:** Domain 5 (`5.1`): Bedrock Model Evaluation (Auto/Judge/Human), RAG Metrics & **Lab 6** (Q47–Q50)
- `2:15:20` — **EP17:** Domain 5 (`5.2`): Production Troubleshooting Playbook, Error Codes, Traces & **D5 Cheat Sheet** (Q51–Q53)
- `2:22:36` — **EP18:** 5 End-to-End AWS Pro Reference Architectures & Failure Autopsies
- `2:28:07` — **EP19:** Final Boss Cross-Domain Pro Mock Exam Sprint (**Q54–Q65**)
- `2:41:32` — **EP20:** Top 25 `AIP-C01` Exam Traps, Master AWS Service Selection Matrix & 7-Day Pass Playbook
