# Top 25 Deadliest AWS `AIP-C01` Exam Traps (Exam-Night Cram Sheet)

1. **Fine-tuning for fresh facts or document ACLs:** Always pick Bedrock Knowledge Bases RAG — fine-tuning cannot enforce per-user permissions or stay hourly fresh.
2. **Using SFT on unlabeled text:** Unlabeled GBs of domain text = **Continued Pre-Training (CPT)**; labeled prompt/completion pairs = **SFT**; Teacher->Student speed/cost = **Distillation**.
3. **Mixing two embedding models in one index:** Switching embedding models or dimensions ALWAYS requires re-embedding the full corpus into a fresh index.
4. **Using vector RAG for `SUM`/`AVG`/`COUNT` analytics:** Top-K chunks cannot sum 50,000 rows — use **Bedrock KB for Structured Data (Redshift/SQL)**.
5. **Python post-filtering multi-tenant RAG:** Starves smaller tenants to 0 results — enforce verified JWT **metadata PRE-filtering** inside the vector store.
6. **Small fixed chunks losing surrounding contract exceptions:** Switch to **Hierarchical (Parent-Child) Chunking**.
7. **Assuming `eu.*` Cross-Region Inference satisfies strict Frankfurt-only sovereignty:** `eu.*` routes across MULTIPLE EU regions! Strict single-region residency + high throughput = **Regional Provisioned Throughput**.
8. **Calling `ConverseStream` behind standard buffered API Gateway REST:** Still freezes users for 10+ seconds! Stream via **Lambda Response Streaming (Function URL + CloudFront)** or **API GW WebSockets**.
9. **Picking SageMaker Serverless Inference for GPU LLMs:** SageMaker Serverless is **CPU-only**! Use **SageMaker Async** for large/long scale-to-zero GPU jobs or **Bedrock Custom Model Import** for supported open weights.
10. **Relying on output Bedrock Guardrails to keep PII out of OpenSearch:** Output Guardrails only filter runtime replies — scrub PII **pre-embedding with Amazon Comprehend** + audit Raw S3 with **Macie**.
11. **Creating only the `bedrock` VPC Interface Endpoint:** `bedrock` is control-plane only! Runtime calls need **`bedrock-runtime`** and KBs/Agents need **`bedrock-agent-runtime`** with Private DNS enabled.
12. **Missing destination-region IAM ARNs on Cross-Region Profiles:** Intermittent `AccessDeniedException` on `us.*`/`eu.*` = IAM missing `foundation-model/*` in destination regions (and remember `Converse` uses `bedrock:InvokeModel`!).
13. **Granting KMS CMK only in IAM (forgetting KMS Key Policy):** CMKs require explicit grants in **BOTH IAM AND the KMS Key Policy** for Bedrock KB/Agent/Custom roles.
14. **Thinking CloudTrail archives prompt & response bodies:** CloudTrail only logs API metadata! Prompt/completion archives require **Bedrock Model Invocation Logging -> KMS S3 Object Lock**.
15. **Using `streamProcessingMode: 'async'` in regulated UIs:** Briefly flashes uninspected toxic/PII tokens — set **`'sync'`** when zero unsafe token flashes are allowed.
16. **Placing volatile `timestamp`/`uuid` before `cachePoint`:** Drops Prompt Cache hits to **0%** and increases bills! Static tools/system/docs FIRST, `cachePoint`, volatile fields LAST.
17. **Confusing CRIS with Intelligent Prompt Routing (or exact HTTP cache with Semantic Cache):** CRIS routes *regions* (0% discount); Intelligent Prompt Routing routes *model sizes* (-30%); paraphrased FAQs need **ElastiCache Valkey Semantic Cache**.
18. **Buying 24/7 Provisioned Throughput for nightly bulk jobs (or graphing `Average` latency):** Nightly bulk = **Batch Inference (-50%, isolated quota)**; always alarm on **`p95`/`p99` `TimeToFirstToken`** + track spend via **Tagged Application Inference Profiles**.
19. **Relying on ROUGE/BLEU for summarization quality:** Lexical overlap misses paraphrases & hallucinations — use **Bedrock LLM-as-a-Judge** calibrated by Human SMEs.
20. **Using a weak model to judge its own outputs:** Causes self-preference bias — always pick an **independent stronger judge model**.
21. **Rebuilding OpenSearch when Context Recall is 0.95 and Faithfulness is 0.60:** Retriever is healthy! Fix generation prompt grounding & **Bedrock Contextual Grounding Checks**.
22. **Happy-path-only golden evaluation datasets:** Always include **unanswerable out-of-scope refusals** and **adversarial prompt-injection** cases (and never train on eval rows!).
23. **Ignoring `stopReason == 'max_tokens'` on HTTP `200 OK`:** Silently truncates JSON mid-string — always check `stopReason` programmatically.
24. **Hitting `botocore` default 60s `ReadTimeoutError` on long reports:** Stream via `ConverseStream` or raise `Config(read_timeout=300)`.
25. **Shipping `TSTALIASID` (`DRAFT`) to prod or ignoring Agent retry loops:** Pin immutable **Agent Aliases**, pause HITL/on-prem calls via **Return of Control**, and fix loops using `enableTrace=True` + crisp OpenAPI schemas + actionable error strings.
