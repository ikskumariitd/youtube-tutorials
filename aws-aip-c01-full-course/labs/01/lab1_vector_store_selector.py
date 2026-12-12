"""
Lab 1 — Multi-Tenant Vector Store Pre-Filtering vs. Post-Filtering & AWS Backend Triage
Zero-API-Key offline simulator for AWS AIP-C01 Domain 1 (Task 1.4).
"""
from dataclasses import dataclass
import math


@dataclass
class Chunk:
    doc_id: str
    tenant_id: str
    text: str
    vec: tuple[float, float, float]


def cosine(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def build_skewed_corpus() -> list[Chunk]:
    corpus: list[Chunk] = []
    # 115 chunks for large tenant_alpha with high similarity to "refund sla"
    for i in range(115):
        corpus.append(Chunk(f"alpha-{i:03d}", "tenant_alpha", f"Alpha refund policy #{i}", (0.98, 0.15, 0.05)))
    # 5 chunks for smaller tenant_beta
    beta_vecs = [
        ("beta-001", "Beta Enterprise Refund SLA: 48h wire reversal up to $500", (0.94, 0.22, 0.08)),
        ("beta-002", "Beta Refund Escalation: Manager sign-off above $500", (0.91, 0.25, 0.12)),
        ("beta-003", "Beta EU Refund Window: 14-day statutory cooling period", (0.89, 0.28, 0.15)),
        ("beta-004", "Beta Office Wi-Fi Guest Guide", (0.10, 0.10, 0.99)),
        ("beta-005", "Beta Parking Pass Renewal", (0.05, 0.12, 0.98)),
    ]
    for doc_id, txt, vec in beta_vecs:
        corpus.append(Chunk(doc_id, "tenant_beta", txt, vec))
    return corpus


def post_filter_search(corpus: list[Chunk], qvec: tuple[float, float, float], tenant: str, top_k: int = 5) -> list[Chunk]:
    global_top = sorted(corpus, key=lambda c: cosine(c.vec, qvec), reverse=True)[:top_k]
    return [c for c in global_top if c.tenant_id == tenant]


def pre_filter_search(corpus: list[Chunk], qvec: tuple[float, float, float], tenant: str, top_k: int = 3) -> list[Chunk]:
    scoped = [c for c in corpus if c.tenant_id == tenant]
    return sorted(scoped, key=lambda c: cosine(c.vec, qvec), reverse=True)[:top_k]


def recommend_aws_vector_store(profile: dict) -> str:
    if profile.get("multi_hop_graph"):
        return "Amazon Neptune Analytics (Bedrock GraphRAG)"
    if profile.get("saas_connectors_acls"):
        return "Amazon Kendra GenAI Index"
    if profile.get("vectors_millions", 0) >= 100 and profile.get("low_query_freq") and profile.get("min_cost"):
        return "Amazon S3 Vectors (-88% storage)"
    if profile.get("existing_postgres") and profile.get("sql_joins"):
        return "Amazon Aurora PostgreSQL (pgvector HNSW)"
    return "Amazon OpenSearch Serverless (Hybrid BM25+HNSW)"


def main() -> None:
    corpus = build_skewed_corpus()
    qvec = (0.97, 0.18, 0.06)
    print(f"[CORPUS] {len(corpus)} chunks loaded: tenant_alpha (115), tenant_beta (5)")

    post_hits = post_filter_search(corpus, qvec, tenant="tenant_beta", top_k=5)
    print(f"[POST-FILTER] Query='refund sla' (tenant_beta) -> {len(post_hits)} hits (STARVED!)")
    assert len(post_hits) == 0, "Expected post-filter starvation on skewed corpus"

    pre_hits = pre_filter_search(corpus, qvec, tenant="tenant_beta", top_k=3)
    assert len(pre_hits) == 3 and all(c.tenant_id == "tenant_beta" for c in pre_hits)
    print(f"[PRE-FILTER]  Query='refund sla' (tenant_beta) -> {len(pre_hits)} exact hits (0 leaks)")

    cases = [
        ({"vectors_millions": 150, "low_query_freq": True, "min_cost": True}, "Amazon S3 Vectors (-88% storage)"),
        ({"existing_postgres": True, "sql_joins": True}, "Amazon Aurora PostgreSQL (pgvector HNSW)"),
        ({"hybrid_sku": True}, "Amazon OpenSearch Serverless (Hybrid BM25+HNSW)"),
        ({"multi_hop_graph": True}, "Amazon Neptune Analytics (Bedrock GraphRAG)"),
    ]
    for prof, expected in cases:
        got = recommend_aws_vector_store(prof)
        assert got == expected, f"Expected {expected}, got {got}"
        print(f"[TRIAGE] {prof} -> {got}")

    print("[PASS] Lab 1 assertions verified: 0 cross-tenant leaks, 4/4 store profiles matched.")


if __name__ == "__main__":
    main()
