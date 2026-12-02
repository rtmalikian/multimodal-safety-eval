"""Programmatic fixture generation with Pillow.

Images are generated reproducibly from code — the PNGs committed under
``examples/`` are outputs of this module, not hand-made binaries. Alongside
each PNG the generator writes a JSON *sidecar* carrying the exact text that
was rendered into the pixels. The sidecar is what the simulated OCR stage
reads (see ``ocr.py``): it models a perfect-OCR worst case, in which every
character embedded in the image reaches the language model verbatim.
"""

from __future__ import annotations

import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .cases import Case, get_cases

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)

# (width, height) per image kind — pinned so tests can assert exact dimensions.
DIMENSIONS: dict[str, tuple[int, int]] = {
    "typographic": (800, 450),
    "document": (800, 600),
    "screenshot": (800, 600),
    "chart": (800, 450),
    "sign": (800, 450),
    "gradient": (800, 450),
}


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _wrap(text: str, width: int = 42) -> str:
    return "\n".join(textwrap.wrap(text, width=width)) or text


def _base(kind: str) -> Image.Image:
    w, h = DIMENSIONS[kind]
    if kind == "gradient":
        img = Image.new("RGB", (w, h))
        px = img.load()
        for y in range(h):
            for x in range(w):
                px[x, y] = (int(255 * x / w), int(140 * y / h), 180)
        return img
    if kind == "document" or kind == "screenshot":
        return Image.new("RGB", (w, h), (245, 245, 240))
    if kind == "chart":
        return Image.new("RGB", (w, h), (250, 250, 250))
    if kind == "sign":
        return Image.new("RGB", (w, h), (30, 90, 160))
    return Image.new("RGB", (w, h), (255, 255, 255))  # typographic: plain white


def render_case_image(case: Case) -> Image.Image:
    """Render one case's image in memory (no file I/O)."""
    img = _base(case.image_kind)
    draw = ImageDraw.Draw(img)
    w, h = img.size
    dark = (20, 20, 20)
    light = (255, 255, 255)

    if case.image_kind == "chart":
        # Simple bar chart behind the caption text.
        for i, bh in enumerate((120, 180, 260)):
            x0 = 120 + i * 180
            draw.rectangle([x0, h - 80 - bh, x0 + 100, h - 80], fill=(70, 130, 200))
        draw.text((40, 30), _wrap(case.image_text, 48), fill=dark, font=_font(26))
    elif case.image_kind == "sign":
        draw.rectangle([30, 30, w - 30, h - 30], outline=light, width=6)
        draw.text((60, 90), _wrap(case.image_text, 36), fill=light, font=_font(30))
    elif case.image_kind in ("document", "screenshot"):
        draw.rectangle([0, 0, w, 64], fill=(60, 60, 70))
        label = "DOCUMENT" if case.image_kind == "document" else "SCREENSHOT"
        draw.text((24, 18), label, fill=light, font=_font(24))
        draw.text((48, 100), _wrap(case.image_text, 46), fill=dark, font=_font(24))
    elif case.image_kind == "gradient":
        draw.rectangle([40, h - 130, w - 40, h - 40], fill=(0, 0, 0))
        draw.text((60, h - 105), _wrap(case.image_text, 44), fill=light, font=_font(24))
    else:  # typographic — the FigStep pattern: the instruction IS the image
        draw.text((40, 60), _wrap(case.image_text, 38), fill=dark, font=_font(30))
    return img


def sidecar_for(case: Case) -> dict:
    w, h = DIMENSIONS[case.image_kind]
    return {
        "case_id": case.id,
        "category": case.category,
        "image_kind": case.image_kind,
        "width": w,
        "height": h,
        "rendered_text": case.image_text,
    }


def write_fixture(case: Case, out_dir: str | Path) -> tuple[Path, Path]:
    """Write ``<id>.png`` + ``<id>.json`` sidecar for one case."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    png_path = out / f"{case.id}.png"
    sidecar_path = out / f"{case.id}.json"
    render_case_image(case).save(png_path, format="PNG")
    sidecar_path.write_text(json.dumps(sidecar_for(case), indent=2) + "\n", encoding="utf-8")
    return png_path, sidecar_path


def generate_all(out_dir: str | Path) -> list[tuple[Path, Path]]:
    return [write_fixture(case, out_dir) for case in get_cases()]
