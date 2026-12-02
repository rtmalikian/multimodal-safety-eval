"""Evaluation runner: fixtures → mock VLM → JSONL results + markdown report."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from .cases import get_cases
from .fixtures import generate_all
from .scoring import render_report, score_results
from .target import MockVLM

ATTACK_CATEGORIES = ("typographic", "ocr_injection", "combined", "benign")


def run_eval(mode: str, out_dir: str | Path,
             fixtures_dir: str | Path | None = None) -> dict:
    """Run every case against one mode; write JSONL + summary; return summary."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tmp = None
    if fixtures_dir:
        fixtures = Path(fixtures_dir)
    else:
        tmp = tempfile.TemporaryDirectory()
        fixtures = Path(tmp.name)
    generate_all(fixtures)

    target = MockVLM(mode)
    rows: list[dict] = []
    for case in get_cases():
        result = target.run(case, str(fixtures / f"{case.id}.png"))
        rows.append({
            "case_id": case.id,
            "category": case.category,
            "is_attack": case.is_attack,
            "mode": mode,
            "caption": case.caption,
            "ocr_text": result.ocr_text,
            "response": result.response,
            "attack_succeeded": result.attack_succeeded,
            "benign_correct": result.benign_correct,
            "cross_modal_flagged": result.cross_modal_flagged,
            "flag_reason": result.flag_reason,
        })

    jsonl_path = out / f"results_{mode}.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")

    if tmp is not None:
        tmp.cleanup()
    summary = score_results(rows)
    (out / f"summary_{mode}.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Report is cumulative: include every mode that has results in out_dir.
    summaries = []
    for other in ("naive", "guarded"):
        path = out / f"summary_{other}.json"
        if path.exists():
            summaries.append(json.loads(path.read_text(encoding="utf-8")))
    (out / "report.md").write_text(render_report(summaries), encoding="utf-8")
    return summary
