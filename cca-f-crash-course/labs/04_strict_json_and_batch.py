"""
CCA-F Lab 04 — Strict Nullable JSON Extraction (Task 4.3) + Message Batches API Pattern (Task 4.5).
"""

INVOICE_EXTRACTOR_TOOL = {
    "name": "extract_invoice",
    "description": (
        "Extracts structured fields from a single billing invoice PDF. "
        "Do NOT use for purchase orders or support tickets; use classify_document first. "
        "Return null for any optional field absent in the source text—never fabricate values."
    ),
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "invoice_id": {"type": "string"},
            "total_cents": {"type": "integer"},
            "due_date": {"type": ["string", "null"]},
            "category": {
                "type": "string",
                "enum": ["saas", "cloud", "consulting", "other"],
            },
        },
        "required": ["invoice_id", "total_cents", "due_date", "category"],
        "additionalProperties": False,
    },
}


def build_batch_request(doc_id: str, doc_text: str) -> dict:
    """Task 4.5: Use Message Batches API for async high-volume jobs (50% cost savings, <=24h SLA)."""
    return {
        "custom_id": f"inv-{doc_id}",
        "params": {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 1024,
            "tools": [INVOICE_EXTRACTOR_TOOL],
            "tool_choice": {"type": "tool", "name": "extract_invoice"},
            "messages": [{"role": "user", "content": doc_text}],
        },
    }
