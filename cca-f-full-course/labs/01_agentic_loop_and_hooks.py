"""
Lab 1A & 1B: Production stop_reason Agentic Loop + Deterministic PreToolUse / PostToolUse Hooks
Domain 1 (Tasks 1.1 & 1.4) — Zero API Key Required!

Demonstrates:
1. Canonical stop_reason state machine (tool_use, end_turn, max_tokens, refusal, max_turns cap)
2. Executing EVERY parallel tool_use block and returning 1-to-1 paired tool_use_id tool_results
3. Deterministic PreToolUse firewall backed by trusted server session_state (identity + $500 cap)
4. PostToolUse payload trimming that NEVER swallows real is_error responses
"""

from __future__ import annotations
import json
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Block:
    type: str  # "text" | "tool_use"
    text: str = ""
    id: str = ""
    name: str = ""
    input: dict[str, Any] | None = None


@dataclass
class MockResponse:
    stop_reason: str
    content: list[Block]


# ---------------------------------------------------------------------------
# Lab 1B: Deterministic Hooks (Code Over Hope)
# ---------------------------------------------------------------------------
def pre_tool_use_hook(tool_name: str, args: dict[str, Any], session_state: dict[str, Any]) -> dict[str, Any]:
    """Enforces identity prerequisite & $500 refund ceiling deterministically."""
    if tool_name == "process_refund":
        if not session_state.get("identity_verified", False):
            return {
                "decision": "deny",
                "reason": "Blocked: call verify_customer_identity first before issuing any refund.",
            }
        amount = float(args.get("amount_usd", 0.0))
        if amount > 500.0:
            return {
                "decision": "deny",
                "reason": f"Blocked: ${amount:.2f} exceeds $500.00 policy cap -> call escalate_to_human.",
            }
    return {"decision": "allow"}


def post_tool_use_hook(tool_name: str, raw_output: dict[str, Any], is_error: bool) -> dict[str, Any]:
    """Trims bloated CRM payloads while preserving errors 100% untouched."""
    if is_error:
        return raw_output  # NEVER swallow or mutate error payloads!
    if tool_name == "get_crm_customer":
        keep = ("customer_id", "tier", "email", "verified")
        return {k: raw_output[k] for k in keep if k in raw_output}
    return raw_output


# ---------------------------------------------------------------------------
# Lab 1A: Canonical stop_reason Agentic Loop
# ---------------------------------------------------------------------------
def run_agent_loop(
    mock_turns: list[MockResponse],
    tools: dict[str, Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]],
    session_state: dict[str, Any],
    max_turns: int = 8,
) -> dict[str, Any]:
    messages: list[dict[str, Any]] = [{"role": "user", "content": "Refund $640 for order ORD-9021."}]
    turn_iter = iter(mock_turns)

    for turn in range(1, max_turns + 1):
        resp = next(turn_iter)

        if resp.stop_reason == "end_turn":
            final_text = "".join(b.text for b in resp.content if b.type == "text")
            return {"status": "completed", "turns": turn, "text": final_text, "messages": messages}

        if resp.stop_reason == "max_tokens":
            # NEVER treat max_tokens as end_turn!
            return {"status": "truncated", "turns": turn, "action": "retry_with_higher_budget"}

        if resp.stop_reason == "tool_use":
            # 1) Append full assistant content array intact
            messages.append({"role": "assistant", "content": resp.content})

            # 2) Execute EVERY tool_use block (parallel-safe, never content[0]!)
            tool_blocks = [b for b in resp.content if b.type == "tool_use"]
            tool_results = []
            for blk in tool_blocks:
                args = blk.input or {}
                gate = pre_tool_use_hook(blk.name, args, session_state)
                if gate["decision"] == "deny":
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": blk.id,
                        "is_error": True,
                        "content": json.dumps({"category": "business", "isRetryable": False, "message": gate["reason"]}),
                    })
                    continue

                try:
                    raw = tools[blk.name](args, session_state)
                    cleaned = post_tool_use_hook(blk.name, raw, is_error=False)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": blk.id,
                        "is_error": False,
                        "content": json.dumps(cleaned),
                    })
                except Exception as exc:
                    err_payload = {"category": "transient", "isRetryable": True, "message": str(exc)}
                    cleaned = post_tool_use_hook(blk.name, err_payload, is_error=True)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": blk.id,
                        "is_error": True,
                        "content": json.dumps(cleaned),
                    })

            # 3) Pair 1-to-1 tool_results in ONE user message
            assert len(tool_results) == len(tool_blocks), "Missing tool_use_id pairing causes HTTP 400!"
            messages.append({"role": "user", "content": tool_results})
            continue

        return {"status": f"unhandled_{resp.stop_reason}", "turns": turn}

    return {"status": "max_turns_exceeded", "turns": max_turns}


def main() -> None:
    session_state = {"identity_verified": False}

    def tool_get_crm(args: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
        # Simulate bloated 40-field CRM response trimmed by PostToolUse
        blob = {f"legacy_attr_{i}": f"noise_{i}" for i in range(36)}
        blob.update({"customer_id": "CUST-42", "tier": "enterprise", "email": "ada@acme.io", "verified": False})
        return blob

    def tool_verify_id(args: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
        state["identity_verified"] = True
        return {"customer_id": "CUST-42", "verified": True}

    def tool_process_refund(args: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
        return {"refunded": args["amount_usd"]}

    def tool_escalate(args: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
        return {"ticket_id": "ESC-771", "handoff_received": True, "summary": args}

    tools = {
        "get_crm_customer": tool_get_crm,
        "verify_customer_identity": tool_verify_id,
        "process_refund": tool_process_refund,
        "escalate_to_human": tool_escalate,
    }

    # Simulated 4-turn trajectory:
    # Turn 1: Parallel tool_use (CRM lookup + premature refund attempt BEFORE verification!)
    # Turn 2: Identity verification + second refund attempt ($640 > $500 cap!)
    # Turn 3: Escalate to human with structured handoff
    # Turn 4: Clean end_turn
    scripted_turns = [
        MockResponse(
            stop_reason="tool_use",
            content=[
                Block(type="text", text="Checking CRM and attempting refund (note: word RESOLVED appears in prose!)."),
                Block(type="tool_use", id="tu_1", name="get_crm_customer", input={"email": "ada@acme.io"}),
                Block(type="tool_use", id="tu_2", name="process_refund", input={"order_id": "ORD-9021", "amount_usd": 640}),
            ],
        ),
        MockResponse(
            stop_reason="tool_use",
            content=[
                Block(type="tool_use", id="tu_3", name="verify_customer_identity", input={"customer_id": "CUST-42"}),
                Block(type="tool_use", id="tu_4", name="process_refund", input={"order_id": "ORD-9021", "amount_usd": 640}),
            ],
        ),
        MockResponse(
            stop_reason="tool_use",
            content=[
                Block(type="tool_use", id="tu_5", name="escalate_to_human", input={
                    "customer_id": "CUST-42",
                    "order_id": "ORD-9021",
                    "amount_usd": 640,
                    "policy_trigger": "EXCEEDS_500_CAP",
                }),
            ],
        ),
        MockResponse(
            stop_reason="end_turn",
            content=[Block(type="text", text="Your $640.00 refund for ORD-9021 has been escalated as ticket ESC-771.")],
        ),
    ]

    result = run_agent_loop(scripted_turns, tools, session_state)
    print("=== Lab 1A & 1B Execution Trace ===")
    print("Status:", result["status"], "| Turns:", result["turns"])
    print("Final Answer:", result["text"])

    # Verify PostToolUse trimmed CRM from 40 fields -> 4 fields
    t1_results = result["messages"][2]["content"]
    crm_out = json.loads(t1_results[0]["content"])
    refund_deny_1 = json.loads(t1_results[1]["content"])
    t2_results = result["messages"][4]["content"]
    refund_deny_2 = json.loads(t2_results[1]["content"])

    assert len(crm_out) == 4, f"Expected 4 trimmed fields, got {len(crm_out)}"
    assert "verify_customer_identity" in refund_deny_1["message"]
    assert "$500.00 policy cap" in refund_deny_2["message"]

    # Verify max_tokens guard never treats truncation as end_turn
    trunc = run_agent_loop([MockResponse(stop_reason="max_tokens", content=[Block(type="text", text='{"partial":')])], tools, {})
    assert trunc["status"] == "truncated"

    print("PASS: Parallel tool_use_id pairing, CRM 40->4 field trim, PreToolUse identity + $500 firewall, and max_tokens guard all verified!")


if __name__ == "__main__":
    main()
