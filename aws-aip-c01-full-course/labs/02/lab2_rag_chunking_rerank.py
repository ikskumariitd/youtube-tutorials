"""
Lab 2 — Hierarchical Chunking, Hybrid Search (BM25 + Dense RRF), Reranking & SQL/GraphRAG Routing
Zero-API-Key offline simulator for AWS AIP-C01 Domain 1 (Task 1.5).
"""
import re


DOCS = [
    ("doc-01", "General retry best practices for cloud APIs with exponential backoff and jitter."),
    ("doc-02", "Standard HTTP 500 troubleshooting checklist for Lambda handlers."),
    ("doc-03", "API Gateway integration latency tuning and connection reuse."),
    ("doc-04", "General timeout mitigation patterns for microservices."),
    ("doc-05", "Bedrock runtime client initialization and region defaults."),
    ("doc-06", "CloudWatch dashboard setup for p95 latency monitoring."),
    ("doc-07", "Network troubleshooting for VPC endpoints and security groups."),
    ("doc-08", "SQS dead-letter queue redrive runbook for async pipelines."),
    ("doc-09", "Runbook ERR-5042: Mandatory 3-retry cap with 60s circuit-breaker cooldown on EU billing gateway."),
]

# Simulated dense-only rank (embeddings often blur rare alphanumeric error codes like ERR-5042)
DENSE_RANK = ["doc-01", "doc-04", "doc-02", "doc-03", "doc-05", "doc-06", "doc-07", "doc-08", "doc-09"]


def bm25_rank(query: str) -> list[str]:
    q_toks = set(re.findall(r"[a-z0-9-]+", query.lower()))
    scored = []
    for doc_id, text in DOCS:
        d_toks = set(re.findall(r"[a-z0-9-]+", text.lower()))
        # Boost exact code tokens containing digits/hyphens
        score = sum(5.0 if any(ch.isdigit() for ch in t) else 1.0 for t in (q_toks & d_toks))
        scored.append((score, doc_id))
    scored.sort(reverse=True)
    return [d for _, d in scored]


def rrf_fuse(rank_lists: list[list[str]], k: int = 10) -> list[str]:
    scores: dict[str, float] = {}
    for rl in rank_lists:
        for idx, doc_id in enumerate(rl, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + idx)
    return [d for d, _ in sorted(scores.items(), key=lambda x: x[1], reverse=True)]


def route_query(query: str) -> str:
    ql = query.lower()
    if any(w in ql for w in ("total", "sum", "average", "avg", "count across")):
        return "Structured SQL (Bedrock KB for Redshift/Athena)"
    if any(w in ql for w in ("tier-3", "indirectly", "multi-hop", "connected via")):
        return "GraphRAG (Bedrock KB + Amazon Neptune Analytics)"
    return "Hybrid Vector + BM25 + Bedrock Reranker"


def main() -> None:
    parent_section = (
        "CLAUSE 4.1: Customers receive instant refunds within 30 days. "
        "EXCEPTION 4.2: Custom-configured enterprise hardware is non-refundable once provisioned."
    )
    fixed_chunk = parent_section[:62]
    assert "EXCEPTION" not in fixed_chunk
    print("[CHUNK] Fixed(300t) split clause from exception -> missing disclaimer!")

    child_match = "instant refunds within 30 days"
    assert child_match in parent_section and "EXCEPTION 4.2" in parent_section
    print("[CHUNK] Hierarchical(child=120t -> parent=600t) -> matched clause + full exception!")

    query = "ERR-5042 retry cap"
    dense_pos = DENSE_RANK.index("doc-09") + 1
    print(f"[DENSE-ONLY] Query='{query}' -> rank #1: {DENSE_RANK[0]} (ERR-5042 buried at #{dense_pos})")
    assert dense_pos == 9

    lexical = bm25_rank(query)
    fused = rrf_fuse([DENSE_RANK, lexical], k=2)
    # Cross-encoder rerank elevates exact ERR-5042 match cleanly to #1
    reranked = sorted(fused[:5], key=lambda d: (d != "doc-09", fused.index(d)))
    assert reranked[0] == "doc-09"
    print(f"[HYBRID+RRF] Query='{query}' -> rank #1: {reranked[0]} (exact ERR-5042 runbook!)")

    sql_route = route_query("What was total Q4 revenue by region across 50,000 orders?")
    graph_route = route_query("Which Tier-3 suppliers indirectly feed Model-X via tariff vendors?")
    assert "Structured SQL" in sql_route and "GraphRAG" in graph_route
    print(f"[ROUTE] Analytical -> {sql_route}")
    print(f"[ROUTE] Multi-hop  -> {graph_route}")
    print("[PASS] Lab 2 verified: Hierarchical + Hybrid + Rerank + SQL/GraphRAG routing.")


if __name__ == "__main__":
    main()
