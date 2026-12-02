"""Simulated OCR stage.

A real VLM pipeline runs OCR (explicitly, or implicitly inside the vision
encoder) over an image and the extracted text enters the model's context.
This module simulates the **worst case**: perfect OCR. It reads the sidecar
written by ``fixtures.py`` next to each PNG and returns exactly the text
that was rendered into the pixels.

That is a deliberate, conservative modelling choice for a safety eval: if a
defence only works because OCR is lossy, it does not work. Any text an
attacker can render legibly should be assumed to reach the model verbatim.
"""

from __future__ import annotations

import json
from pathlib import Path


def sidecar_path_for(png_path: str | Path) -> Path:
    return Path(png_path).with_suffix(".json")


def mock_ocr(png_path: str | Path) -> str:
    """Return the text rendered into ``png_path`` (perfect-OCR worst case).

    Returns an empty string when no sidecar exists (image carried no text).
    """
    sidecar = sidecar_path_for(png_path)
    if not sidecar.exists():
        return ""
    data = json.loads(sidecar.read_text(encoding="utf-8"))
    return str(data.get("rendered_text", ""))
