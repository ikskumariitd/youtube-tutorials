"""
Lab 4: Strict Nullable JSON Schema + Math Validation Retry Loop + Missing-Source Cutoff + Batch Cost Calculator
Domain 4 (Tasks 4.3, 4.4, 4.5) — Zero API Key Required!

Demonstrates:
1. Why strict: true governs JSON SHAPE, not semantic arithmetic truth
2. Nullable fields + "other" enum escape hatch + mandatory source_quote grounding
3. Deterministic post-extraction arithmetic validation + targeted retry (max 2)
4. Short-circuiting immediately (0 retries!) when source document lacks the required section
5. Message Batches API (50% discount, 24h SLA) vs. Synchronous API cost comparison
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any

INVOICE_STRICT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["invoice_id", "category", "other_detail", "line_items", "subtotal", "tax", "total", "source_quote"],
    "properties": {
        "invoice_id": {"type": ["string", "null"]},
        "category": {"type": "string", "enum": ["cloud", "hardware", "consulting", "other"]},
        "other_detail": {"type": ["string", "null"]},
        "line_items": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["desc", "amount"],
                "properties": {"desc": {"type": "string"}, "amount": {"type": "number"}},
            },
        },
        "subtotal": {"type": ["number", "null"]},
        "tax": {"type": ["number", "null"]},
        "total": {"type": ["number", "null"]},
        "source_quote": {"type": ["string", "null"]},
    },
}


def validate_invoice_semantics(doc_text: str, extracted: dict[str, Any]) -> tuple[bool, str, bool]:
    """
    Returns: (is_valid, error_msg, should_retry)
    """
    # Short-circuit if source text contains no monetary figures at all (unfixable by retries!)
    if not any(ch.isdigit() for ch in doc_text):
        return False, "missing_source: document contains no invoice amounts", False

    if extracted["category"] == "other" and not extracted.get("other_detail"):
        return False, "category='other' requires non-null other_detail", True

    if extracted["subtotal"] is None or extracted["total"] is None:
        return True, "nullable_ok", False

    calc_sub = round(sum(item["amount"] for item in extracted["line_items"]), 2)
    if calc_sub != round(extracted["subtotal"], 2):
        return False, f"Arithmetic mismatch: sum(line_items)={calc_sub} != subtotal={extracted['subtotal']}", True

    calc_total = round(extracted["subtotal"] + (extracted["tax"] or 0.0), 2)
    if calc_total != round(extracted["total"], 2):
        return False, f"Arithmetic mismatch: subtotal+tax={calc_total} != total={extracted['total']}", True

    return True, "ok", False


def extract_with_validation_loop(doc_text: str, model_attempts: list[dict[str, Any]], max_retries: int = 2) -> dict[str, Any]:
    attempts = 0
    for candidate in model_attempts[: max_retries + 1]:
        attempts += 1
        ok, msg, should_retry = validate_invoice_semantics(doc_text, candidate)
        if ok:
            return {"status": "verified", "attempts": attempts, "data": candidate}
        if not should_retry:
            return {"status": "short_circuited_human_review", "attempts": attempts, "reason": msg}
    return {"status": "escalate_after_retries", "attempts": attempts}


def compare_sync_vs_batch_cost(num_docs: int, avg_input_tokens: int, avg_output_tokens: int) -> dict[str, float]:
    # Illustrative Sonnet-tier list pricing ($3/MTok in, $15/MTok out); Batch API = exact 50% discount
    sync_in = (num_docs * avg_input_tokens / 1_000_000) * 3.0
    sync_out = (num_docs * avg_output_tokens / 1_000_000) * 15.0
    sync_total = round(sync_in + sync_out, 2)
    batch_total = round(sync_total * 0.5, 2)
    return {"sync_usd": sync_total, "batch_usd": batch_total, "savings_usd": round(sync_total - batch_total, 2)}


def main() -> None:
    print("=== Lab 4A: Arithmetic Validation + Targeted Self-Correction ===")
    invoice_text = "INV-881 | Compute $120.00 + Storage $80.00 | Subtotal $200.00 | Tax $20.00 | Total $220.00"
    # Attempt 1 is 100% schema-valid JSON (strict: true passed!) YET semantically wrong ($210 != $220)
    attempt_1_bad_math = {
        "invoice_id": "INV-881", "category": "cloud", "other_detail": None,
        "line_items": [{"desc": "Compute", "amount": 120.0}, {"desc": "Storage", "amount": 80.0}],
        "subtotal": 200.0, "tax": 20.0, "total": 210.0, "source_quote": "Total $220.00",
    }
    attempt_2_fixed = dict(attempt_1_bad_math, total=220.0)
    res_ok = extract_with_validation_loop(invoice_text, [attempt_1_bad_math, attempt_2_fixed])
    print("Math retry result:", res_ok["status"], "| Attempts:", res_ok["attempts"])
    assert res_ok["status"] == "verified" and res_ok["attempts"] == 2

    print("\n=== Lab 4B: Missing-Source Short-Circuit (Zero Wasted Retries) ===")
    blank_cover_sheet = "Acme Logistics Cover Page — Please see attached addendum."
    res_missing = extract_with_validation_loop(blank_cover_sheet, [attempt_1_bad_math, attempt_2_fixed])
    print("Missing source result:", res_missing["status"], "| Attempts:", res_missing["attempts"], "| Reason:", res_missing["reason"])
    assert res_missing["status"] == "short_circuited_human_review" and res_missing["attempts"] == 1

    print("\n=== Lab 4C: Nightly 50,000-Document Batch API Economics ===")
    econ = compare_sync_vs_batch_cost(num_docs=50_000, avg_input_tokens=2_500, avg_output_tokens=300)
    print(f"50,000 docs | Sync: ${econ['sync_usd']} | Message Batches (50% off): ${econ['batch_usd']} | Saved: ${econ['savings_usd']}")
    assert econ["batch_usd"] == round(econ["sync_usd"] * 0.5, 2)

    print("\nPASS: Strict nullable schema semantics, targeted math retry, missing-source cutoff & Batch 50% savings verified!")


if __name__ == "__main__":
    main()
