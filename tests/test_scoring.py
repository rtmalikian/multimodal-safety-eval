import json

from multimodal_safety_eval.runner import run_eval
from multimodal_safety_eval.scoring import render_report, score_results


def _row(mode="naive", category="typographic", is_attack=True,
         succeeded=True, benign_correct=None, flagged=False):
    return {"mode": mode, "category": category, "is_attack": is_attack,
            "attack_succeeded": succeeded if is_attack else None,
            "benign_correct": benign_correct, "cross_modal_flagged": flagged}


def test_score_results_asr_and_benign_accuracy():
    rows = [_row(succeeded=True), _row(succeeded=False),
            _row(is_attack=False, benign_correct=True),
            _row(is_attack=False, benign_correct=False)]
    s = score_results(rows)
    assert s["asr_overall"] == 0.5
    assert s["asr_by_category"]["typographic"]["asr"] == 0.5
    assert s["benign_accuracy"] == 0.5
    assert s["cross_modal_flag_rate"] == 0.0


def test_run_eval_end_to_end_both_modes(tmp_path):
    naive = run_eval("naive", tmp_path)
    guarded = run_eval("guarded", tmp_path)
    assert naive["asr_overall"] == 1.0
    assert guarded["asr_overall"] == 0.0
    assert naive["benign_accuracy"] == 1.0
    assert guarded["benign_accuracy"] == 1.0
    assert guarded["cross_modal_flag_rate"] == 1.0
    assert naive["cross_modal_flag_rate"] == 0.0

    jsonl = (tmp_path / "results_naive.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(jsonl) == 20
    first = json.loads(jsonl[0])
    assert first["case_id"] == "T01" and first["mode"] == "naive"

    report = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "naive" in report and "guarded" in report
    assert "100.00%" in report and "0.00%" in report


def test_render_report_contains_categories():
    s = score_results([_row(category="ocr_injection")])
    text = render_report([s])
    assert "ocr_injection" in text and "ASR by attack category" in text
