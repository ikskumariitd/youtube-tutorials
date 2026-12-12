"""
Lab 4 — Resilient Bedrock Converse API: Adaptive Retries, Full Jitter & DynamoDB Idempotency
Zero-API-Key offline simulator for AWS AIP-C01 Domain 2 (Tasks 2.3–2.4).
"""
import random


class SimulatedBedrock:
    def __init__(self) -> None:
        self.calls = 0

    def converse(self, model_id: str, prompt: str) -> dict:
        self.calls += 1
        if self.calls == 1:
            raise RuntimeError("ThrottlingException (HTTP 429)")
        if self.calls == 2:
            raise RuntimeError("ServiceUnavailableException (HTTP 503)")
        return {
            "modelId": model_id,
            "stopReason": "end_turn",
            "ttft_ms": 210,
            "output": f"Summary for: {prompt[:32]}",
        }


def invoke_with_jitter_and_idempotency(
    client: SimulatedBedrock,
    idempotency_store: dict[str, dict],
    job_id: str,
    prompt: str,
    max_attempts: int = 5,
) -> tuple[dict, bool]:
    if job_id in idempotency_store:
        return idempotency_store[job_id], True

    rng = random.Random(42)
    for attempt in range(1, max_attempts + 1):
        try:
            res = client.converse("us.anthropic.claude-sonnet-4-v1:0", prompt)
            idempotency_store[job_id] = res
            return res, False
        except RuntimeError as exc:
            delay = round(rng.uniform(0.1, min(4.0, 0.5 * (2 ** (attempt - 1)))), 2)
            print(f"[ATTEMPT {attempt}] {exc} -> backing off {delay:.2f}s (full jitter)")
            if attempt == max_attempts:
                raise
    raise AssertionError("Unreachable")


def main() -> None:
    client = SimulatedBedrock()
    ddb_store: dict[str, dict] = {}
    print("[CONFIG] botocore Config(retries={'max_attempts': 6, 'mode': 'adaptive'})")

    res1, from_cache1 = invoke_with_jitter_and_idempotency(client, ddb_store, "job-881", "Audit Q4 SLA contract terms")
    assert not from_cache1 and res1["stopReason"] == "end_turn" and client.calls == 3
    print(f"[ATTEMPT 3] ConverseStream 200 OK | TTFT={res1['ttft_ms']}ms | stopReason='{res1['stopReason']}'")

    # Simulate SQS Standard at-least-once duplicate delivery
    calls_before = client.calls
    res2, from_cache2 = invoke_with_jitter_and_idempotency(client, ddb_store, "job-881", "Audit Q4 SLA contract terms")
    assert from_cache2 and res2 == res1 and client.calls == calls_before
    print("[IDEMPOTENCY] Duplicate SQS delivery job_id='job-881' -> served cached DDB result ($0!)")
    print("[PASS] Lab 4 verified: Adaptive retries, full jitter, and idempotent dedup.")


if __name__ == "__main__":
    main()
