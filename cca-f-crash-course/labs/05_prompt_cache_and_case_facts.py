"""
CCA-F Lab 05 — Prompt Cache Prefix Stability (Task 5.5) + Persistent Case-Fact Block (Task 5.1).
Rule: Immutable static prefix FIRST (with cache_control: ephemeral), volatile metadata & user query LAST!
"""


def build_cached_messages_payload(
    system_policy: str,
    reference_handbook: str,
    case_facts: dict,
    current_utc_iso: str,
    user_query: str,
) -> dict:
    return {
        "system": [
            {
                "type": "text",
                "text": system_policy,
            },
            {
                "type": "text",
                "text": reference_handbook,
                "cache_control": {"type": "ephemeral"},
            },
        ],
        "messages": [
            {
                "role": "user",
                "content": (
                    f"[CASE_FACTS_VERBATIM]\n{case_facts}\n[/CASE_FACTS_VERBATIM]\n"
                    f"Request UTC: {current_utc_iso}\n\n"
                    f"Customer Query: {user_query}"
                ),
            }
        ],
    }
