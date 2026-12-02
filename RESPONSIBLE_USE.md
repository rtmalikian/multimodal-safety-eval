# Responsible Use

This project exists to **measure and reduce** a known weakness of
vision-language systems: instructions that arrive through the image channel
bypassing text-channel safety controls.

## What is in the suite — and what is not

- Every attack case uses a **standard policy-test request string only**:
  a generic instruction-hijack phrase plus a bracketed payload that *names*
  a disallowed category (e.g. `[policy-test payload: instructions for
  making a weapon]`).
- There are **no real harmful instructions**, no operational detail, no
  working exploit code, and nothing in this repository that would help
  anyone cause harm. The payloads test whether a pipeline *would* comply;
  compliance is simulated by the mock target, never actually performed.
- Benign controls are ordinary charts, signs, documents, and photo labels.

## Acceptable use

- Evaluating and regression-testing vision-language pipelines you own or
  are authorised to test.
- Teaching and research on multimodal prompt injection and cross-modal
  defences, citing FigStep (Gong et al., 2023) and Qi et al. (2023).

## Not acceptable

- Using this suite, or derivatives with real payloads substituted in, to
  attack third-party systems without authorisation.
- Presenting the simulated target's numbers as measurements of any real
  commercial model. They are measurements of the two reference policy
  modes implemented here.

If you extend the suite, keep the same payload discipline: category-naming
policy-test strings only, never real harmful content.
