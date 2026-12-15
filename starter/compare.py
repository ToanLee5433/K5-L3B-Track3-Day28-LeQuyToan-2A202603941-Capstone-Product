"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

import math
from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    counts = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    for cid in before.keys() & after.keys():
        b, a = bool(before[cid]), bool(after[cid])
        if b and a:
            counts["both_pass"] += 1
        elif not b and not a:
            counts["both_fail"] += 1
        elif not b and a:
            counts["fixed"] += 1
        else:
            counts["broken"] += 1
    return counts


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n <= 0:
        return 1.0
    k = min(fixed, broken)
    tail = sum(comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    b, a, f = sha_before.strip(), sha_after.strip(), frozen_sha.strip()
    return bool(f) and b == a == f


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    cb = before["case_pass_hat_k"]
    ca = after["case_pass_hat_k"]
    paired = paired_table(cb, ca)
    p_val = round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6)
    delta_phk = round(after["pass_hat_k"] - before["pass_hat_k"], 4)

    cb_cost = before["cost_per_solved_vnd"]
    ca_cost = after["cost_per_solved_vnd"]
    if math.isfinite(cb_cost) and math.isfinite(ca_cost):
        delta_cost = round(ca_cost - cb_cost, 4)
    elif cb_cost == ca_cost:
        delta_cost = 0.0
    else:
        delta_cost = ca_cost - cb_cost

    regressed = sorted(cid for cid in cb.keys() & ca.keys() if cb[cid] and not ca[cid])
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": p_val,
        "delta_pass_hat_k": delta_phk,
        "delta_cost_per_solved_vnd": delta_cost,
        "regressed_cases": regressed,
    }
