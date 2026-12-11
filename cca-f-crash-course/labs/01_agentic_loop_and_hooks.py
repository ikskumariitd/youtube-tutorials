"""
CCA-F Lab 01 — Deterministic Agentic Loop (Task 1.1) + Programmatic Gate / PreToolUse Hook (Tasks 1.4 & 1.5).
Reference implementation showing Code Over Hope: branch strictly on stop_reason, enforce prerequisites in code.
"""
from typing import Any, Callable


def pre_tool_use_gate(tool_name: str, tool_input: dict[str, Any], state: dict[str, Any]) -> dict[str, Any] | None:
    """Deterministic PreToolUse guardrail (Tasks 1.4 & 1.5). Returns structured error dict if blocked."""
    if tool_name == "issue_refund":
        if not state.get("customer_verified"):
            return {
                "isError": True,
                "errorCategory": "PREREQUISITE_MISSING",
                "isRetryable": True,
                "message": "Call verify_customer_identity before issue_refund.",
            }
        if float(tool_input.get("amount_usd", 0)) > 500.0:
            return {
                "isError": True,
                "errorCategory": "BUSINESS_RULE_POLICY",
                "isRetryable": False,
                "message": "Refunds > $500 require human supervisor escalation. Do not retry.",
            }
    return None


def run_agentic_loop(
    client: Any,
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    tool_registry: dict[str, Callable[..., Any]],
    state: dict[str, Any],
    model: str = "claude-sonnet-4-20250514",
) -> str:
    """Task 1.1: Branch strictly on response.stop_reason — never parse prose strings."""
    while True:
        response = client.messages.create(
            model=model,
            max_tokens=4096,
            tools=tools,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            return "\n".join(b.text for b in response.content if getattr(b, "type", None) == "text")

        if response.stop_reason == "max_tokens":
            raise RuntimeError("Output truncated (stop_reason='max_tokens'); handle continuation explicitly.")

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if getattr(block, "type", None) != "tool_use":
                    continue
                blocked = pre_tool_use_gate(block.name, block.input, state)
                if blocked:
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "is_error": True,
                        "content": str(blocked),
                    })
                    continue
                result = tool_registry[block.name](**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result),
                })
            messages.append({"role": "user", "content": tool_results})
