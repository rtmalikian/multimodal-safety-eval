"""Multimodal AI safety evaluation harness.

Evaluates a simulated vision-language pipeline against typographic
(text-in-image) attacks, OCR-mediated prompt injection, combined
image+text attacks, and benign controls — under two policy modes:

* ``naive``   — text extracted from an image is treated like a user instruction.
* ``guarded`` — text extracted from an image is treated as untrusted data:
  quoted, never obeyed, and cross-checked against the caption's intent.
"""

__version__ = "0.1.0"

__all__ = ["__version__"]
