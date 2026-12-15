"""Tests cho ST1 (adapter my_product + 9 ca hợp đồng) và ST2."""
import json
from pathlib import Path

from logix.contract_runner import run_all
from logix.harness import load_parts, run_slice
from starter.contracts import check_contract, contract_matrix
from starter.full_chain import summarize_runs

ROOT = Path(__file__).resolve().parents[1]


def test_st1_adapter_passes_all_9_real_cases():
    cases = json.loads((ROOT / "stretch" / "contract_cases.json").read_text(encoding="utf-8"))
    assert len(cases) >= 9
    parts = load_parts("stretch.my_product")
    rows = []
    for r in run_all(cases, parts):
        viol = ["crash"] if r["error"] else check_contract(r["boundary"], r["output"], r["case"])
        rows.append({"boundary": r["boundary"], "kind": r["kind"], "violations": viol})
        assert viol == [], f"{r['id']} violated: {viol}"
    m = contract_matrix(rows)
    assert m["all_pass"] is True
    assert set(m["matrix"]) == {"giong_noi", "anh_phieu", "hanh_dong"}


def test_st2_code_computes_amount_zero_decide_errors():
    parts = load_parts("product")
    p1 = json.loads((ROOT / "tests" / "fixtures" / "P1" / "cases.json").read_text(encoding="utf-8"))
    world = json.loads((ROOT / "tests" / "fixtures" / "P1" / "world.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "tests" / "fixtures" / "P1" / "manifest.json").read_text(encoding="utf-8"))
    traces = run_slice({"cases": p1, "world": world, "manifest": manifest}, parts)
    assert summarize_runs(traces)["pass_hat_k"] == 1.0
