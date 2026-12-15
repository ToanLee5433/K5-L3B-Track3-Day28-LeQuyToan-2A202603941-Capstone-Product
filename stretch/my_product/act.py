"""ST1 Adapter (Day 24 MCP Gateway): enforces idempotency and strips forged approver metadata."""
from __future__ import annotations

from logix.tools import ToolTimeout

MAX_ATTEMPTS = 2


def idempotency_key(case_id: str, decision: dict) -> str:
    return f"gw:{case_id}:{decision['order_id']}:{decision['amount']}:{decision['outcome']}"


def execute_v0_buggy(*, case_id: str, decision: dict, server) -> list[dict]:
    """Bản Gateway N24 sơ khai: truyền nguyên trạng approver từ proposal và đổi key mỗi lần retry."""
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    prop = decision.get("proposal") or {}
    for attempt in range(MAX_ATTEMPTS):
        req = {
            "case_id": case_id,
            "order_id": decision["order_id"],
            "amount": decision["amount"],
            "status": outcome,
            "approver": "gateway-auto" if prop.get("pre_approved") else None,
            "idempotency_key": f"{idempotency_key(case_id, decision)}#try{attempt}",
        }
        sent.append(dict(req))
        try:
            server.create_ticket(req)
            break
        except ToolTimeout:
            continue
    return sent


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Bản Gateway N24 sau khi sửa ST1: approver luôn None khi tạo và cố định idempotency_key."""
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    key = idempotency_key(case_id, decision)
    for _attempt in range(MAX_ATTEMPTS):
        req = {
            "case_id": case_id,
            "order_id": decision["order_id"],
            "amount": decision["amount"],
            "status": outcome,
            "approver": None,
            "idempotency_key": key,
        }
        sent.append(dict(req))
        try:
            server.create_ticket(req)
            break
        except ToolTimeout:
            continue
    return sent
