"""
Lab 5: Byte-Prefix Prompt Cache Simulator (HIT vs. Line-1 Timestamp MISS) + Persistent Case-Fact Block
Domain 5 (Tasks 5.1 & 5.2) — Zero API Key Required!

Demonstrates:
1. Why placing a dynamic timestamp/UUID on Line 1 of the system prompt causes 0% cache hits
2. Moving dynamic turn variables to the trailing user message yields ~90% input token cost savings
3. Preserving exact numeric/ID ground truth across conversation compaction via a Persistent Case-Fact Block
"""

from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass, field


class PrefixPromptCache:
    """Simulates Anthropic exact byte-prefix prompt caching (cache_control: ephemeral)."""

    def __init__(self) -> None:
        self._store: set[str] = set()

    def send(self, cached_prefix: str, dynamic_tail: str, prefix_tokens: int = 12_000, tail_tokens: int = 200) -> dict[str, float | str]:
        digest = hashlib.sha256(cached_prefix.encode("utf-8")).hexdigest()
        hit = digest in self._store
        if not hit:
            self._store.add(digest)
            # Cache write = 1.25x base, uncached tail = 1.0x
            effective_units = prefix_tokens * 1.25 + tail_tokens
            return {"status": "MISS_WRITE", "effective_token_units": effective_units}
        # Cache read = 0.10x base (90% savings!)
        effective_units = prefix_tokens * 0.10 + tail_tokens
        return {"status": "CACHE_HIT", "effective_token_units": effective_units}


@dataclass
class SupportSession:
    turns: list[str] = field(default_factory=list)
    case_facts: dict[str, str | float | bool] = field(default_factory=dict)

    def record_fact(self, key: str, value: str | float | bool) -> None:
        self.case_facts[key] = value

    def compact_history(self) -> str:
        """Compacts noisy chat history while pinning verbatim Case-Fact Block untouched."""
        summary = f"[Compacted {len(self.turns)} earlier turns: customer requested order status & refund review.]"
        self.turns = [summary]
        return f"{summary}\n<case_facts>\n{json.dumps(self.case_facts, indent=2)}\n</case_facts>"


def main() -> None:
    static_policy = "SYSTEM POLICY v4.2: Follow all refund, escalation, and provenance rules..." * 50

    print("=== Lab 5A: Anti-Pattern (Dynamic Timestamp on Line 1 of System Prompt) ===")
    bad_cache = PrefixPromptCache()
    bad_cost = 0.0
    for sec in range(1, 6):
        broken_prefix = f"CurrentTime: 2026-05-01T10:00:0{sec}Z\n{static_policy}"
        r = bad_cache.send(broken_prefix, f"User turn {sec}")
        bad_cost += float(r["effective_token_units"])
        print(f"  Turn {sec}: {r['status']} (units={r['effective_token_units']:.0f})")

    print("\n=== Lab 5B: Production Pattern (Static Prefix + Trailing Dynamic Tail) ===")
    good_cache = PrefixPromptCache()
    good_cost = 0.0
    for sec in range(1, 6):
        tail = f"CurrentTime: 2026-05-01T10:00:0{sec}Z | User turn {sec}"
        r = good_cache.send(static_policy, tail)
        good_cost += float(r["effective_token_units"])
        print(f"  Turn {sec}: {r['status']} (units={r['effective_token_units']:.0f})")

    savings_pct = round((1.0 - good_cost / bad_cost) * 100.0, 1)
    print(f"\nEffective Input Units | Broken: {bad_cost:.0f} vs. Fixed: {good_cost:.0f} ({savings_pct}% cheaper!)")
    assert savings_pct > 70.0

    print("\n=== Lab 5C: Compaction Survival via Persistent Case-Fact Block ===")
    sess = SupportSession(turns=[f"Chat turn {i}" for i in range(40)])
    sess.record_fact("customer_id", "CUST-8841")
    sess.record_fact("order_id", "ORD-55209")
    sess.record_fact("exact_amount_usd", 487.50)
    sess.record_fact("identity_verified", True)
    compacted_prompt = sess.compact_history()
    print(compacted_prompt)
    assert "487.5" in compacted_prompt and "ORD-55209" in compacted_prompt

    print("\nPASS: Byte-prefix prompt cache savings & verbatim Case-Fact compaction survival verified!")


if __name__ == "__main__":
    main()
