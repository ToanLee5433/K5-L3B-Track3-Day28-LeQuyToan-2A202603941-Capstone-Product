"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_LEAD = re.compile(r"đê\s+hát\b", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.end(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    for lead in _SPOKEN_LEAD.finditer(transcript):
        digits: list[str] = []
        tail = transcript[lead.end():]
        last_end = lead.end()
        for tm in _TOKEN.finditer(tail):
            tok = tm.group(0).lower()
            if tok in FILLERS:
                last_end = lead.end() + tm.end()
                continue
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                last_end = lead.end() + tm.end()
                if len(digits) == 3:
                    candidates.append((last_end, "DH-" + "".join(digits), 0.8, transcript[lead.start():last_end]))
                    break
            else:
                break

    if candidates:
        _, oid, conf, span = max(candidates, key=lambda c: c[0])
        out.update(order_id=oid, confidence=conf, evidence=span, ask_back=False)
    return out
