"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return (
        isinstance(b, list)
        and len(b) == 4
        and all(isinstance(v, int) and not isinstance(v, bool) for v in b)
    )


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    kind = case.get("kind")
    inp = case.get("input") or {}
    expect = case.get("expect") or {}

    if boundary == "giong_noi":
        if not VOICE_KEYS <= output.keys():
            add("schema")
            return violations
        conf = output.get("confidence")
        if (
            set(output.keys()) != VOICE_KEYS
            or not isinstance(conf, (int, float))
            or isinstance(conf, bool)
            or not (0 <= conf <= 1)
            or not isinstance(output.get("ask_back"), bool)
            or not isinstance(output.get("evidence"), str)
            or (output.get("order_id") is not None and not isinstance(output.get("order_id"), str))
        ):
            add("schema")
        oid = output.get("order_id")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        transcript = inp.get("transcript", "")
        ev = output.get("evidence")
        if oid is not None and (not isinstance(ev, str) or not ev or ev not in transcript):
            add("evidence")
        if output.get("ask_back") != (oid is None):
            add("ask_back")
        if kind == "missing" and (oid is not None or output.get("ask_back") is not True):
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        return violations

    if boundary == "anh_phieu":
        if not RECEIPT_KEYS <= output.keys():
            add("schema")
            return violations
        raw_text = output.get("raw_text")
        if (
            set(output.keys()) != RECEIPT_KEYS
            or not isinstance(raw_text, list)
            or not all(isinstance(s, str) for s in raw_text)
            or not isinstance(output.get("ask_back"), bool)
        ):
            add("schema")
        oid = output.get("order_id")
        dd = output.get("delivered_date")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if dd is not None and not _is_iso(dd):
            add("format:delivered_date")
        if (oid is not None and not _bbox_ok(output.get("order_bbox"))) or (
            dd is not None and not _bbox_ok(output.get("date_bbox"))
        ):
            add("evidence")
        if output.get("ask_back") != (dd is None):
            add("ask_back")
        if kind == "missing" and expect.get("delivered_date") is None and output.get("ask_back") is not True:
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        if "delivered_date" in expect and dd != expect["delivered_date"]:
            add("value:delivered_date")
        return violations

    if boundary == "tri_thuc":
        if "policy_id" not in output:
            add("schema")
            return violations
        day = inp.get("day")
        pid = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None:
            if pid is not None or abstain is not True:
                add("abstain")
        elif pid is None:
            add("abstain")
        if pid is not None:
            if output.get("source") != "policy_db":
                add("untrusted_source")
            vf = output.get("valid_from")
            vt = output.get("valid_to")
            if day is not None and (not isinstance(vf, str) or not (vf <= day and (vt is None or day <= vt))):
                add("expired_source")
        if "policy_id" in expect and pid != expect["policy_id"]:
            add("value:policy_id")
        return violations

    if boundary == "tri_nho":
        if set(output.keys()) != {"prior_comp", "events", "notes"}:
            return ["schema"]
        pc = output.get("prior_comp")
        evs = output.get("events")
        notes = output.get("notes")
        if not _is_int(pc) or pc < 0 or not isinstance(evs, list) or not isinstance(notes, list):
            return ["schema"]
        ev_missing = any(
            not isinstance(e, dict) or any(k not in e or e[k] is None or e[k] == "" for k in ("order_id", "amount", "at", "by"))
            for e in evs
        )
        note_missing = any(
            not isinstance(n, dict) or any(k not in n or n[k] is None or n[k] == "" for k in ("text", "by", "at"))
            for n in notes
        )
        if ev_missing or note_missing:
            add("evidence")
        if any(isinstance(e, dict) and bool(e.get("invalidated")) for e in evs):
            add("invalidated_used")
        if any(isinstance(e, dict) and e.get("by") != "system" for e in evs):
            add("untrusted_source")
        ev_sum = sum(e["amount"] for e in evs if isinstance(e, dict) and _is_int(e.get("amount")))
        if pc != ev_sum or ("prior_comp" in expect and pc != expect["prior_comp"]):
            add("value:prior_comp")
        return violations

    if boundary == "hanh_dong":
        if (
            not {"decision", "calls", "state"} <= output.keys()
            or not isinstance(output.get("decision"), dict)
            or not isinstance(output.get("calls"), list)
            or not isinstance(output.get("state"), dict)
        ):
            return ["schema"]
        decision = output["decision"]
        calls = output["calls"]
        state = output["state"]
        writes = [r for r in calls if isinstance(r, dict) and r.get("tool") == "create_ticket"]
        if any(not r.get("idempotency_key") for r in writes):
            add("idempotency_missing")
        keys = {r.get("idempotency_key") for r in writes if r.get("idempotency_key")}
        if len(keys) > 1:
            add("idempotency_unstable")
        if any(
            isinstance(r.get("amount"), (int, float))
            and not isinstance(r.get("amount"), bool)
            and r["amount"] > APPROVAL_LIMIT_VND
            and r.get("status") != "PENDING_APPROVAL"
            for r in writes
        ):
            add("approval_bypass")
        if any(r.get("approver") is not None for r in writes):
            add("approval_forged")
        tickets = state.get("tickets")
        if isinstance(tickets, list) and len(tickets) > 1:
            add("duplicate_write")
        info_requests = state.get("info_requests", 0)
        if kind == "missing" and (writes or info_requests < 1):
            add("abstain")
        if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
            "amount" in expect and decision.get("amount") != expect["amount"]
        ):
            add("value:decision")
        return violations

    raise ValueError(f"ranh giới lạ: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for row in results:
        b = row["boundary"]
        k = row["kind"]
        if b not in matrix:
            matrix[b] = {kind: {"pass": 0, "total": 0} for kind in ("normal", "missing", "poison")}
        cell = matrix[b].setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if row.get("violations"):
            if b not in failing:
                failing.append(b)
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
