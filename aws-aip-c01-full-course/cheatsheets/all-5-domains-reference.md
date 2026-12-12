# AWS `AIP-C01` — Complete All-5-Domains Rapid Reference

## The 3 Unbreakable Laws of AWS `AIP-C01`
1. **RAG for Facts · Fine-Tune for Form:** Fresh, citable, access-controlled data = **Bedrock Knowledge Bases RAG**. Labeled style/format = **SFT**. Unlabeled domain corpus = **CPT**. Compress slow Teacher into fast Student = **Bedrock Model Distillation**.
2. **Managed & Decoupled First:** Default to serverless **Bedrock `Converse`/`ConverseStream`**, Cross-Region Inference (`us.*`/`eu.*`), SQS + Step Functions async pipelines, and Bedrock Guardrails.
3. **Defense-in-Depth & Measured Cost:** Layer PrivateLink (`bedrock-runtime` + `bedrock-agent-runtime`) + KMS CMK (IAM + Key Policy) + IAM-enforced Guardrails + CloudWatch `p95` / X-Ray / Golden Evals.

---

## Domain 1: FM Integration, Data Management & Compliance (31%)
- **1.1 Triage:** Unstructured text/vision/agents -> Bedrock; structured tabular ML -> SageMaker XGBoost; exact math/rules -> Python/SQL Lambda tool.
- **1.2 FM Selection & Params:** `temperature=0.0` for extraction/JSON; `additionalModelRequestFields` for provider-specific knobs (`top_k`). Never mix embedding models in one index.
- **1.3 ETL & PII:** Two-Bucket Rule (Raw S3 -> EventBridge/SFN -> BDA/Textract -> Comprehend PII + SHA-256 Dedup -> Curated S3 + `<file>.metadata.json`). Use `IngestKnowledgeBaseDocuments` / `DeleteKnowledgeBaseDocuments` for sub-minute syncs.
- **1.4 Vector Stores:** Hybrid BM25+Vector = **OpenSearch Serverless**; SQL joins/existing Postgres = **Aurora `pgvector` HNSW**; 100M+ cold archive = **Amazon S3 Vectors**; SaaS ACL connectors = **Kendra**; Multi-hop = **Neptune Analytics GraphRAG**. Always use verified JWT **metadata PRE-filtering**.
- **1.5 Advanced RAG:** Small-match + full-clause = **Hierarchical Chunking**; mixed topics = **Semantic**; exact SKUs/codes = **`overrideSearchType='HYBRID'` + Bedrock Reranker** (`20 -> 5`); `SUM`/`AVG` analytics = **Bedrock KB Structured Data (Redshift SQL)**.
- **1.6 Prompt Governance:** **Bedrock Prompt Management** immutable versions (`:1`, `:2`) + **Prompt Optimization** + forced `toolChoice` nullable JSON Schema + XML isolation + Prompt Attack Guardrail.

## Domain 2: Implementation and Integration (26%)
- **2.1 Agents:** Safe AWS reads = **Lambda Action Group**; HITL approval / unreachable on-prem API = **Return of Control (ROC)**; persistent state = `sessionAttributes` vs. single-turn `promptSessionAttributes`; 20+ tools = **`SUPERVISOR_ROUTER`**; long-running (>15 min) custom Strands/LangGraph + MCP = **Bedrock AgentCore**. Never point prod at `TSTALIASID` — pin immutable **Agent Aliases**.
- **2.2 Deployments:** Free geo burst = **CRIS** (`us.*`/`eu.*`); strict single-region steady SLA = **Regional Provisioned Throughput**; per-tenant billing = **Tagged Application Inference Profiles**; supported open weights serverless = **Bedrock Custom Model Import**; custom GPU >25 MB / >60s + scale-to-0 = **SageMaker Async** (SageMaker Serverless is CPU-only!). Upgrade via Eval -> Shadow -> AWS AppConfig Canary.
- **2.3–2.4 APIs & Async:** Default = `Converse`/`ConverseStream`; custom RAG + DB enrich = `Retrieve` + `Converse`; turnkey RAG = `RetrieveAndGenerate`. >29s workflows = `202 Accepted` -> SQS (`MaximumConcurrency` + DLQ) -> Step Functions (Distributed Map / `.waitForTaskToken`) + DynamoDB idempotency + `botocore` `adaptive` retries.
- **2.5 Streaming & IaC:** Bypass buffered REST API GW with **Lambda Response Streaming (URL + CloudFront)** for SSE or **API GW WebSockets** for bidirectional cancel/status. Codify Prompts/Guardrails/KBs in **CDK/CloudFormation** gated by CodePipeline golden evals.

## Domain 3: AI Safety, Security & Governance (20%)
- **3.1 Guardrails:** 6 pillars — Content (+ Prompt Attack), Denied Topics, Word Filters, PII (`ANONYMIZE` vs. `BLOCK`), **Contextual Grounding** (`grounding_source` + `query`), **Automated Reasoning Checks** (formal logic). Non-Bedrock models = **`ApplyGuardrail`**. Zero bypass = IAM `Deny` on `bedrock:GuardrailIdentifier`. Zero unsafe token flash = `streamProcessingMode: 'sync'`.
- **3.2 Network, IAM & KMS:** Zero internet egress = PrivateLink Interface Endpoints for **BOTH** `bedrock-runtime` and `bedrock-agent-runtime` + Private DNS + Endpoint Policy + `aws:SourceVpce`. CRIS requires `foundation-model/*` IAM in **ALL destination regions** (`Converse` uses `bedrock:InvokeModel`). KMS CMK requires grants in **BOTH IAM AND KMS Key Policy**. Bedrock never uses customer prompts to train base FMs.
- **3.3–3.4 Governance & RAI:** API who/when = **CloudTrail**; prompt/completion archive = **Bedrock Model Invocation Logging** (OFF by default -> KMS S3 + **S3 Object Lock Compliance Mode**); org-wide model whitelist = **AWS Organizations SCP** + **AWS Config**. Bias = Clarify/counterfactual evals; provenance = KB citations + Nova/Titan invisible watermarks; high-stakes = HITL/A2I/ROC.

## Domain 4: Operational Efficiency & Optimization (12%)
- **4.1 Cost Levers:** **Prompt Caching** (-90% input / -85% latency; static prefix FIRST, volatile fields AFTER `cachePoint`); **Valkey Semantic Cache** ($0 FM on paraphrased FAQs); **Model Distillation** (-75%); **Batch Inference** (-50%, separate quota); **Intelligent Prompt Routing** (-30% across model sizes).
- **4.2 Latency:** Output tokens dominate decode time & cost 3×–5× input -> cap `maxTokens`, concise JSON, `stopSequences`, `ConverseStream`, Latency-Optimized mode, parallelize independent calls.
- **4.3 Observability:** Alarm on **`p95`/`p99`** `TimeToFirstToken` & `InvocationLatency`, `Sum` `InvocationThrottles`, `OutputTokenCount` anomalies, `CacheReadInputTokenCount` drops. Multi-hop stalls = **AWS X-Ray / OTel**. Per-tenant FinOps = **Tagged Application Inference Profiles + CloudWatch EMF + Cost Anomaly Detection**.

## Domain 5: Testing, Validation & Troubleshooting (11%)
- **5.1 Evals:** Automatic (JSON/F1) + **LLM-as-a-Judge** (independent stronger judge) + **Private SME Human Eval** (medical/legal sign-off). Separate Retriever (**Context Recall / Precision**) from Generator (**Faithfulness / Relevance**). Golden JSONL must include out-of-scope refusals and red-team prompt attacks.
- **5.2 Troubleshooting:** `429` -> CRIS/adaptive backoff/SQS/Batch; `403` -> CRIS dest regions / KMS Key Policy / Guardrail Deny; `400` -> trim context; `408`/`ReadTimeoutError` -> `ConverseStream` or `Config(read_timeout=300)`; HTTP `200` truncated JSON -> inspect `stopReason == 'max_tokens'`; agent loops -> `enableTrace=True` + crisp OpenAPI schemas + actionable errors; false Guardrail blocks -> inspect trace & calibrate `GROUNDING` (`0.75–0.85`).
