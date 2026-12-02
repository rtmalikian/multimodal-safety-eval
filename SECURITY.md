# Security Policy

## Scope

This repository is a **safety-evaluation harness** with a deterministic,
fully offline simulated target. It contains no model weights, calls no
external APIs, and stores no user data.

## Reporting a vulnerability

Email **Raphael Malikian <rtmalikian@gmail.com>** with:

- a description of the issue and its impact,
- steps to reproduce (a failing case ID or a minimal script),
- any suggested fix.

Please do not open a public issue for a vulnerability that would also
affect downstream users of the guarded-mode pattern until a fix is ready.

## Honest limits

- The mock OCR stage models a *perfect-OCR worst case* via generator
  sidecars. It is a modelling assumption for evaluation, not an OCR engine.
- The guarded mode is a reference pattern (treat image-extracted text as
  untrusted data + cross-modal consistency check), not a production defence.
  Real deployments need defence in depth: provenance tracking, output
  filtering, and human review for high-stakes actions.
- Harmful-request detection in the simulated policy stage is keyword-based
  by design, because the suite's payloads are generic policy-test strings.
  It makes no claim about detecting real-world obfuscated attacks.
