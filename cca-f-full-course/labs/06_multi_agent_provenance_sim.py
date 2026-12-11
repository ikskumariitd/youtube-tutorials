"""
Lab 6: Hub-and-Spoke Multi-Agent Parallel Fan-Out, Blank-Context Payloads,
Side-by-Side Conflict Provenance & Graceful 504 Partial Degradation
Domains 1 & 5 (Tasks 1.2, 1.3, 5.3, 5.4) — Zero API Key Required!

Demonstrates:
1. Single-turn parallel fan-out via asyncio.gather (3x faster than sequential chains)
2. Explicit self-contained Task handoff payloads (because subagents start 100% blank!)
3. Preserving contradictory authoritative claims side-by-side with publication dates
4. Graceful partial degradation when 1 specialist times out (504) with explicit coverage_gaps[]
"""

from __future__ import annotations
import asyncio
import json
import time
from typing import Any


async def run_specialist(name: str, task_payload: dict[str, Any]) -> dict[str, Any]:
    """Each subagent receives ZERO parent chat history — only task_payload!"""
    assert "scope" in task_payload and "objective" in task_payload, "Blank subagent missing explicit handoff!"
    await asyncio.sleep(0.15)  # Simulate network/LLM work concurrently

    if name == "FilingsAgent":
        return {
            "agent": name,
            "status": "ok",
            "claims": [{
                "metric": "2026_capex_growth_pct",
                "value": "+18%",
                "source_url": "sec.gov/edgar/10k-2026-q1",
                "published_date": "2026-02-14",
                "verbatim_quote": "Management guides FY2026 foundry capex growth of 18% YoY.",
            }],
        }

    if name == "AnalystAgent":
        return {
            "agent": name,
            "status": "ok",
            "claims": [{
                "metric": "2026_capex_growth_pct",
                "value": "+11%",
                "source_url": "semi-research.example/q4-2025",
                "published_date": "2025-11-20",
                "verbatim_quote": "Channel checks indicate 11% foundry capex growth entering 2026.",
            }],
        }

    if name == "MarketFeedAgent":
        return {
            "agent": name,
            "status": "error",
            "error": {"code": 504, "category": "transient", "message": "Upstream spot-price API timed out"},
        }

    raise ValueError(f"Unknown specialist: {name}")


async def coordinator_research_pipeline(scope: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    # Single-turn multi-Task fan-out with explicit self-contained payloads
    specialists = [
        ("FilingsAgent", {"scope": scope, "objective": "Extract official 2026 capex guidance with filing dates"}),
        ("AnalystAgent", {"scope": scope, "objective": "Extract independent analyst 2026 capex consensus with dates"}),
        ("MarketFeedAgent", {"scope": scope, "objective": "Fetch Q1 2026 spot wafer pricing"}),
    ]
    results = await asyncio.gather(*(run_specialist(name, payload) for name, payload in specialists))
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    claims_by_metric: dict[str, list[dict[str, Any]]] = {}
    coverage_gaps: list[dict[str, Any]] = []

    for res in results:
        if res["status"] != "ok":
            # Graceful partial degradation — NEVER crash whole report & NEVER fabricate missing metrics!
            coverage_gaps.append({
                "agent": res["agent"],
                "reason": res["error"]["message"],
                "impact": "Spot wafer pricing omitted; do not extrapolate from historical prices.",
            })
            continue
        for c in res["claims"]:
            claims_by_metric.setdefault(c["metric"], []).append(c)

    # Detect conflicts & preserve BOTH claims side-by-side with dates (NEVER average!)
    conflicts = []
    for metric, entries in claims_by_metric.items():
        distinct_vals = {e["value"] for e in entries}
        if len(distinct_vals) > 1:
            conflicts.append({
                "metric": metric,
                "resolution_policy": "PRESERVE_SIDE_BY_SIDE_WITH_DATES",
                "sources": [
                    {"value": e["value"], "published_date": e["published_date"], "source_url": e["source_url"]}
                    for e in entries
                ],
            })

    return {
        "status": "partial_with_explicit_gaps" if coverage_gaps else "complete",
        "elapsed_ms": elapsed_ms,
        "claims_count": sum(len(v) for v in claims_by_metric.values()),
        "conflicts": conflicts,
        "coverage_gaps": coverage_gaps,
    }


def main() -> None:
    report = asyncio.run(coordinator_research_pipeline(scope="Taiwan Foundries, Q1 2026"))
    print("=== Lab 6: Hub-and-Spoke Synthesis Report ===")
    print(json.dumps(report, indent=2))

    # 3 x 150ms sequential would take >=450ms; parallel asyncio.gather finishes in ~150-220ms
    assert report["elapsed_ms"] < 380, f"Expected parallel speedup, took {report['elapsed_ms']}ms"
    assert report["status"] == "partial_with_explicit_gaps"
    assert len(report["conflicts"]) == 1
    assert len(report["conflicts"][0]["sources"]) == 2
    assert len(report["coverage_gaps"]) == 1

    print("\nPASS: Parallel fan-out speedup, blank-context handoffs, side-by-side conflict provenance & graceful 504 degradation verified!")


if __name__ == "__main__":
    main()
