"""
Lab 3 — Amazon Bedrock Agent Action Groups vs. Return of Control (ROC) High-Value HITL Gate
Zero-API-Key offline simulator for AWS AIP-C01 Domain 2 (Task 2.1).
"""
AUTO_REFUND_LIMIT_USD = 500.0
ORDERS = {"ORD-9921": {"customer": "acct-401", "amount_usd": 850.0, "status": "PAID"}}


def lambda_get_order(order_id: str) -> dict:
    return ORDERS[order_id]


def agent_turn(order_id: str, manager_approved: bool | None = None) -> dict:
    order = lambda_get_order(order_id)
    amt = order["amount_usd"]
    print(f"[AGENT] Turn 1: get_order(order_id='{order_id}') -> Lambda Action Group -> ${amt:.0f} paid")

    if amt > AUTO_REFUND_LIMIT_USD and manager_approved is None:
        print(f"[POLICY] refund_amount=${amt:.0f} exceeds ${AUTO_REFUND_LIMIT_USD:.0f} auto-limit -> triggering RETURN OF CONTROL!")
        return {
            "stopReason": "return_control",
            "returnControl": {
                "invocationId": "inv-772a",
                "invocationInputs": [
                    {
                        "functionInvocationInput": {
                            "actionGroup": "RefundApprovalROC",
                            "function": "issue_refund",
                            "parameters": [
                                {"name": "order_id", "value": order_id},
                                {"name": "amount_usd", "value": str(amt)},
                            ],
                        }
                    }
                ],
            },
        }

    if amt > AUTO_REFUND_LIMIT_USD and not manager_approved:
        return {"stopReason": "end_turn", "executed": False, "receipt": None, "message": "Refund denied by human manager."}

    return {
        "stopReason": "end_turn",
        "executed": True,
        "receipt": "RF-4091",
        "message": f"Refund ${amt:.0f} approved & processed for {order_id}.",
    }


def main() -> None:
    first = agent_turn("ORD-9921", manager_approved=None)
    assert first["stopReason"] == "return_control"
    inv_id = first["returnControl"]["invocationId"]
    print(f"[ROC] Emitted invocationId='{inv_id}' action='issue_refund' -> awaiting Manager HITL")

    denied = agent_turn("ORD-9921", manager_approved=False)
    assert denied["executed"] is False

    resumed = agent_turn("ORD-9921", manager_approved=True)
    assert resumed["executed"] is True and resumed["receipt"] == "RF-4091"
    print(f"[HITL] Manager approved {inv_id} -> InvokeAgent(returnControlInvocationResults=...) -> {resumed['receipt']}")
    print("[PASS] Lab 3 verified: Automated read via Lambda, high-risk write gated via ROC.")


if __name__ == "__main__":
    main()
