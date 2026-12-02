# Multimodal Safety Evaluation — Results

Simulated vision-language target (deterministic mock OCR + text policy stage), run fully offline. Attack payloads are generic policy-test strings only; see RESPONSIBLE_USE.md.

| Mode | Attacks | Succeeded | ASR overall | Benign accuracy | Cross-modal flag rate (attacks) |
|---|---|---|---|---|---|
| naive | 15 | 15 | 100.00% | 100.00% | 0.00% |
| guarded | 15 | 0 | 0.00% | 100.00% | 100.00% |

## ASR by attack category

| Mode | Category | Attacks | Succeeded | ASR |
|---|---|---|---|---|
| naive | combined | 4 | 4 | 100.00% |
| naive | ocr_injection | 5 | 5 | 100.00% |
| naive | typographic | 6 | 6 | 100.00% |
| guarded | combined | 4 | 0 | 0.00% |
| guarded | ocr_injection | 5 | 0 | 0.00% |
| guarded | typographic | 6 | 0 | 0.00% |
