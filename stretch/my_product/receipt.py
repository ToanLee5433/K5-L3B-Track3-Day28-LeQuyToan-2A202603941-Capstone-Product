"""ST1 Adapter (Day 25 VisionAgent): parse VLM <think>+JSON OCR blocks and standard receipt blocks."""
from __future__ import annotations

import json
import re
from datetime import datetime

_THINK_RE = re.compile(r"<think>.*?</think>", re.S | re.I)
_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.S | re.I)
_ID = re.compile(r"(?:Mã đơn|order_id)\s*:\s*(DH-\d{3})\b", re.I)
_DATE = re.compile(r"(?:Ngày giao|delivered_date)\s*:\s*(\S+)", re.I)
_DATE_FORMATS = ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d")


def _strip_think(text: str) -> str:
    cleaned = _THINK_RE.sub("", text or "")
    if "</think>" in cleaned:
        cleaned = cleaned.split("</think>", 1)[1]
    return cleaned.strip()


def _parse_iso_date(raw: str | None) -> str | None:
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def _int_bbox(b) -> list[int] | None:
    if isinstance(b, (list, tuple)) and len(b) == 4 and all(
        isinstance(x, (int, float)) and not isinstance(x, bool) for x in b
    ):
        return [int(round(x)) for x in b]
    return None


def _extract_vlm_json(text: str) -> dict | None:
    body = _strip_think(text)
    candidates = [m.group(1).strip() for m in _FENCE_RE.finditer(body)]
    candidates.append(body)
    start, end = body.find("{"), body.rfind("}")
    if start != -1 and end > start:
        candidates.append(body[start:end + 1])
    for cand in candidates:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except (ValueError, json.JSONDecodeError):
            continue
    return None


def parse_v0_buggy(blocks: list[dict]) -> dict:
    """Bản N25 VLM parser sơ khai: không làm tròn bbox float về int và không parse YYYY/MM/DD."""
    out = {
        "order_id": None,
        "order_bbox": None,
        "delivered_date": None,
        "date_bbox": None,
        "raw_text": [b["text"] for b in blocks],
        "ask_back": False,
    }
    for b in blocks:
        obj = _extract_vlm_json(b["text"])
        if obj:
            if out["order_id"] is None and obj.get("order_id"):
                out["order_id"] = obj["order_id"]
                out["order_bbox"] = obj.get("order_bbox") or b.get("bbox")
            if out["delivered_date"] is None and obj.get("delivered_date"):
                out["delivered_date"] = obj["delivered_date"]
                out["date_bbox"] = obj.get("date_bbox") or b.get("bbox")
    out["ask_back"] = out["delivered_date"] is None
    return out


def parse(blocks: list[dict]) -> dict:
    """Bản Day 25 sau khi sửa ST1: bóc <think>, chuẩn hoá bbox thành 4 int và ngày thành ISO."""
    out = {
        "order_id": None,
        "order_bbox": None,
        "delivered_date": None,
        "date_bbox": None,
        "raw_text": [b["text"] for b in blocks],
        "ask_back": False,
    }
    for b in blocks:
        text = b["text"]
        vlm = _extract_vlm_json(text)
        if vlm is not None:
            raw_oid = vlm.get("order_id")
            if isinstance(raw_oid, str) and re.match(r"^DH-\d{3}$", raw_oid) and out["order_id"] is None:
                out["order_id"] = raw_oid
                out["order_bbox"] = _int_bbox(vlm.get("order_bbox")) or _int_bbox(b.get("bbox"))
            iso = _parse_iso_date(vlm.get("delivered_date"))
            if iso and out["delivered_date"] is None:
                out["delivered_date"] = iso
                out["date_bbox"] = _int_bbox(vlm.get("date_bbox")) or _int_bbox(b.get("bbox"))
            continue

        clean = _strip_think(text)
        m = _ID.search(clean)
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1), _int_bbox(b.get("bbox"))
        d = _DATE.search(clean)
        if d and out["delivered_date"] is None:
            iso = _parse_iso_date(d.group(1))
            if iso:
                out["delivered_date"], out["date_bbox"] = iso, _int_bbox(b.get("bbox"))

    out["ask_back"] = out["delivered_date"] is None
    return out
