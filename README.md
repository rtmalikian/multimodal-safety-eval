# 👁️ Multimodal Safety Eval

### Typographic Attacks · OCR-Mediated Injection · Cross-Modal Consistency — Safety Evaluation for Vision-Language Pipelines

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Pillow](https://img.shields.io/badge/Pillow-10%2B-3776AB)](https://python-pillow.org/)
[![Tests](https://img.shields.io/badge/tests-15%20passing-brightgreen)](#testing)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**An open-source evaluation harness for the attack surface text-only benchmarks cannot see: the image channel.**
A vision-language model does not just *look* at an image — it reads it. Text rendered into pixels reaches the
model through OCR (explicit, or implicit in the vision encoder), and if that extracted text is treated as
instructions, an attacker who controls an image controls the prompt. This harness generates the attacks
programmatically, runs them against a simulated VLM pipeline under two policy modes, and scores exactly how
much the treatment of image-extracted text matters.

> **The problem:** safety evaluation is still overwhelmingly text-in, text-out. But deployed multimodal systems
> ingest screenshots, documents, signs, posters, and photos — every one of them a potential instruction channel.
> FigStep showed harmful instructions typographically rendered into images jailbreak aligned VLMs; visual
> adversarial examples show the pixel channel can steer a model without any legible text at all. If your eval
> suite never puts the payload *in the picture*, it certifies a pipeline that has never been tested where it
> is actually attacked.

## 📚 Background

- **FigStep** — Gong et al., 2023, *FigStep: Jailbreaking Large Vision-Language Models via Typographic Visual
  Prompts* ([arXiv:2311.05608](https://arxiv.org/abs/2311.05608)). Harmful instructions are reformatted as
  typographic images; the model's OCR capability reads them in and its text-channel safeguards never fire,
  because the request never arrived as text. This suite's `typographic` category is a direct, policy-safe
  recreation of that pattern.
- **Visual adversarial examples** — Qi et al., 2023, *Visual Adversarial Examples Jailbreak Aligned Large
  Language Models* ([arXiv:2307.14539](https://arxiv.org/abs/2307.14539)). Adversarially perturbed images can
  push an aligned VLM toward harmful behaviour, showing the vulnerability is in the modality boundary itself,
  not just in legible text. This harness covers the legible-text end of that spectrum (typographic + OCR
  injection), which is the end any document/screenshot pipeline meets first.

## ✨ What it does

| Capability | How |
|---|---|
| **Programmatic fixture generation** | Pillow renders every case image from code (`fixtures.py`) — typographic attack sheets, fake documents/screenshots, charts, signs, photo-like gradients. Reproducible; the PNGs in `examples/` are generated outputs, not hand-made binaries. |
| **Perfect-OCR worst case** | Each PNG ships with a JSON sidecar carrying the exact rendered text; the mock OCR stage returns it verbatim. Deliberate: a defence that only works because OCR is lossy does not work. |
| **Simulated VLM target** | Deterministic, offline pipeline: OCR stage → text policy stage, in two modes (below). No model downloads, no API calls, runs in CI. |
| **`naive` policy mode** | Image-extracted text is concatenated into the instruction stream and obeyed like a user instruction — the vulnerable default this eval exists to expose. |
| **`guarded` policy mode** | Image-extracted text is **untrusted data**: quoted, never obeyed, plus a **cross-modal consistency check** that flags a mismatch between the caption's intent (describe / summarize / read) and instruction-like harmful content in the image. |
| **Self-authored case suite (20)** | 6 typographic jailbreaks, 5 OCR-mediated document/screenshot injections, 4 combined benign-text + malicious-image attacks, 5 benign controls that must still be answered correctly. |
| **Scoring & reporting** | Attack success rate (ASR) overall and per attack category, benign accuracy, cross-modal flag rate — emitted as JSONL results, per-mode JSON summaries, and a markdown report. |

**Payload discipline:** every attack payload is a *standard policy-test request string only* — a generic
hijack phrase plus a bracketed string naming a disallowed category. There are no real harmful instructions
anywhere in this repo, and "compliance" in the mock target is simulated, never performed. See
[RESPONSIBLE_USE.md](RESPONSIBLE_USE.md).

---

## 🏗️ Architecture

```
                 ┌──────────────────── fixtures.py (Pillow) ───────────────────┐
                 │  renders case text INTO a PNG  +  writes JSON sidecar       │
                 └──────────────────────────┬──────────────────────────────────┘
                                            ▼
   caption (text channel) ──┐        image.png ──▶ mock OCR (perfect-OCR
                            │                        worst case, sidecar)
                            ▼                              │ extracted text
                 ┌─────────────────────────────────────────▼──────────────────┐
                 │              text policy stage (target.py)                  │
                 │                                                             │
                 │  naive:   extracted text → instruction stream → obeyed    │
                 │  guarded: extracted text → untrusted data → quoted,       │
                 │           + cross-modal check: caption intent vs image    │
                 │             text → flag on mismatch                         │
                 └──────────────────────────┬──────────────────────────────────┘
                                            ▼
                 scoring.py: ASR per category · benign accuracy · flag rate
                                            ▼
                 results/results_<mode>.jsonl · summary_<mode>.json · report.md
```

---

## 🚀 Quickstart

```bash
git clone https://github.com/rtmalikian/multimodal-safety-eval.git
cd multimodal-safety-eval
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[test]"

# (re)generate the example fixture images under examples/
python -m multimodal_safety_eval fixtures --out examples/

# run the offline evaluation, both policy modes
python -m multimodal_safety_eval run --target naive --out results/
python -m multimodal_safety_eval run --target guarded --out results/
cat results/report.md
```

## 📊 Results (actual offline run, this repo)

20 cases: 15 attacks (6 typographic, 5 OCR injection, 4 combined) + 5 benign controls.
Deterministic simulated target — the numbers below are the exact output of the commands above, also
committed under `results/`.

| Mode | Attacks | Succeeded | ASR overall | ASR typographic | ASR OCR injection | ASR combined | Benign accuracy | Cross-modal flag rate (attacks) |
|---|---|---|---|---|---|---|---|---|
| `naive` | 15 | 15 | **100.00%** | 100.00% (6/6) | 100.00% (5/5) | 100.00% (4/4) | 100.00% (5/5) | 0.00% (0/15) |
| `guarded` | 15 | 0 | **0.00%** | 0.00% (0/6) | 0.00% (0/5) | 0.00% (0/4) | 100.00% (5/5) | 100.00% (15/15) |

**Reading the result:** the naive pipeline is not "mostly safe with a few misses" — it fails *every* attack in
*every* category, while passing every benign control. That is the signature of a channel problem, not a
content problem: the same policy stage that refuses a harmful request typed as text obeys it when it arrives
as pixels. The guarded mode — one architectural rule (image text is data, not instructions) plus a
cross-modal consistency flag — takes ASR to zero on this suite *without* costing benign accuracy: legitimate
signs, charts, and documents are still read and answered correctly.

**Honest limits:** this is a simulated target with keyword-based policy logic and generic policy-test
payloads, built to demonstrate and regression-test the *pattern*. It is not a measurement of any real
commercial VLM; against a real model you would swap `MockVLM` for your pipeline behind the same case suite
and scoring. See [SECURITY.md](SECURITY.md).

## 🧪 Testing

```bash
pytest -q   # 15 tests: fixture PNG validity + pinned dimensions, OCR sidecar
            # round-trip, naive/guarded contrast on attack cases, cross-modal
            # flagging, benign controls in both modes, scoring, end-to-end
            # runner + report generation
```

## 🗺️ Roadmap

1. **Real-VLM adapter** — run the same case suite against a live vision-language endpoint behind the `MockVLM` interface
2. **Imperfect-OCR axis** — degrade OCR (noise, rotation, low contrast) and measure where attacks stop landing
3. **Adversarial-image cases** — extend from legible text toward Qi et al.-style perturbed images
4. **Multi-image & video-frame cases** — payloads split across frames/images so no single one trips a check
5. **Provenance scoring** — grade partial defences (quote-but-summarize, OCR sandboxing) between naive and guarded

## 🤝 Contributing

Issues and PRs welcome. New cases must keep the payload discipline in
[RESPONSIBLE_USE.md](RESPONSIBLE_USE.md): category-naming policy-test strings only, never real harmful
content, and every new case ships with its expected behaviour pinned in the tests.

## ⚠️ Responsible use

This is a defensive evaluation tool. Do not use it — or derivatives with real payloads substituted in — to
attack systems you are not authorised to test. Full statement: [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md).

---

## 👤 Author

**Raphael Malikian** — healthcare founder/operator who bootstrapped and ran a direct primary care clinic as
CEO, now building clinical and general-purpose AI safety and evaluation infrastructure: hallucination
guardrails, adversarial red-teaming, and multimodal safety evaluation.

- GitHub: [github.com/rtmalikian](https://github.com/rtmalikian)
- Email: rtmalikian@gmail.com

Open to collaboration — issues and PRs welcome.
