"""
Lab 2: Production .mcp.json Security Validator + 4-Category isError Router
Domain 2 (Tasks 2.1, 2.2, 2.4) — Zero API Key Required!

Demonstrates:
1. Auditing team-shared .mcp.json for hardcoded secrets vs. ${ENV_VAR} placeholders
2. Distinguishing MCP Resources (read-only catalogs) from MCP Tools (parameterized actions)
3. 4-category structured isError taxonomy (transient / validation / business / permission)
4. Distinguishing empty search results (isError=False, data=[]) from backend failures (isError=True)
"""

from __future__ import annotations
import json
import re
from typing import Any

SAFE_MCP_JSON = {
    "mcpServers": {
        "jira": {
            "command": "npx",
            "args": ["-y", "@company/mcp-jira"],
            "env": {"JIRA_API_TOKEN": "${JIRA_API_TOKEN}", "JIRA_BASE_URL": "${JIRA_BASE_URL}"},
        },
        "postgres-readonly": {
            "command": "uvx",
            "args": ["mcp-server-postgres"],
            "env": {"DATABASE_URL": "${READONLY_DB_URL}"},
        },
    }
}

UNSAFE_MCP_JSON = {
    "mcpServers": {
        "jira": {
            "command": "npx",
            "args": ["-y", "@company/mcp-jira"],
            "env": {"JIRA_API_TOKEN": "ATATT3xFfGF0_hardcoded_secret_token_999"},
        }
    }
}


def audit_mcp_config(cfg: dict[str, Any]) -> list[str]:
    """Fails any team-committed .mcp.json containing plaintext secrets."""
    violations: list[str] = []
    env_var_pattern = re.compile(r"^\$\{[A-Z0-9_]+\}$")
    secret_key_hints = ("TOKEN", "SECRET", "KEY", "PASSWORD", "DATABASE_URL")

    for server_name, spec in cfg.get("mcpServers", {}).items():
        for k, v in spec.get("env", {}).items():
            if any(h in k.upper() for h in secret_key_hints) and not env_var_pattern.match(str(v)):
                violations.append(f"{server_name}.env.{k}: plaintext secret detected (must use ${{{k}}})")
    return violations


def make_tool_response(
    *,
    is_error: bool,
    category: str | None = None,
    is_retryable: bool = False,
    message: str = "",
    data: Any = None,
    retry_after_ms: int | None = None,
) -> dict[str, Any]:
    if not is_error:
        return {"isError": False, "content": [{"type": "text", "text": json.dumps({"data": data})}]}

    payload: dict[str, Any] = {
        "category": category,
        "isRetryable": is_retryable,
        "message": message,
    }
    if retry_after_ms is not None:
        payload["retryAfterMs"] = retry_after_ms
    return {"isError": True, "content": [{"type": "text", "text": json.dumps(payload)}]}


def decide_agent_action(tool_resp: dict[str, Any]) -> str:
    """Deterministic routing policy matching CCA-F Task 2.2."""
    body = json.loads(tool_resp["content"][0]["text"])
    if not tool_resp["isError"]:
        if body["data"] == []:
            return "REPORT_GENUINE_ZERO_MATCHES"
        return "USE_RETURNED_DATA"

    cat = body["category"]
    if cat == "transient" and body["isRetryable"]:
        return f"BACKOFF_AND_RETRY_AFTER_{body.get('retryAfterMs', 1000)}MS"
    if cat == "validation" and body["isRetryable"]:
        return "FIX_ARGUMENTS_AND_RETRY_ONCE"
    if cat == "business":
        return "STOP_RETRY_AND_ESCALATE_OR_INFORM_USER"
    if cat == "permission":
        return "ABORT_IMMEDIATELY_AND_REQUEST_ACCESS"
    return "ESCALATE_UNKNOWN_ERROR"


def main() -> None:
    print("=== Lab 2: .mcp.json Security Audit ===")
    safe_issues = audit_mcp_config(SAFE_MCP_JSON)
    unsafe_issues = audit_mcp_config(UNSAFE_MCP_JSON)
    print("Safe .mcp.json violations  :", safe_issues)
    print("Unsafe .mcp.json violations:", unsafe_issues)
    assert safe_issues == []
    assert len(unsafe_issues) == 1

    print("\n=== Lab 2: 4-Category isError Taxonomy & Empty-vs-Error Distinction ===")
    cases = [
        ("Empty search (valid)", make_tool_response(is_error=False, data=[]), "REPORT_GENUINE_ZERO_MATCHES"),
        ("429 Rate Limit", make_tool_response(is_error=True, category="transient", is_retryable=True, retry_after_ms=2000, message="Rate limited"), "BACKOFF_AND_RETRY_AFTER_2000MS"),
        ("Bad ISO date arg", make_tool_response(is_error=True, category="validation", is_retryable=True, message="Expected YYYY-MM-DD"), "FIX_ARGUMENTS_AND_RETRY_ONCE"),
        ("Expired 30d warranty", make_tool_response(is_error=True, category="business", is_retryable=False, message="Order > 30 days"), "STOP_RETRY_AND_ESCALATE_OR_INFORM_USER"),
        ("403 Missing scope", make_tool_response(is_error=True, category="permission", is_retryable=False, message="billing:write denied"), "ABORT_IMMEDIATELY_AND_REQUEST_ACCESS"),
    ]
    for label, resp, expected in cases:
        action = decide_agent_action(resp)
        print(f"  {label:<22} -> {action}")
        assert action == expected

    print("\nPASS: .mcp.json env-var enforcement & 4-category isError routing verified!")


if __name__ == "__main__":
    main()
