# free-thought

Public page and supporting artifacts for **“The bottleneck moved — a proof-digest standard.”**

## Status

- `index.html` is the main page: the argument, a worked Lean example, the footprint tool, the Layer 2 test, and sources.
- `report.html` is the Riemann-library footprint attempt. It records the full cache restore (175,187 modules / 175,188 oleans, `Main.olean` present), the local cone query not being completed, and the independent MIT audit's axiom closure for the five `Main` theorems (`propext`, `Classical.choice`, `Quot.sound`).
- This repository does **not** claim to have replayed the Riemann proof or to have computed the local cone for `riemannHypothesis`. It is a status/methodology artifact, not a local validation of the proof.
- The 239 MB source archive and the 175,187-file extracted Lean tree are not included; they are large and were local build inputs. The report, logs, statement footprint, and tooling are included.
- The Layer 2 digest (`layer2.html`) and the proposed submission template (`template.html`) are included.

## Files

- `index.html` — main published page.
- `report.html` / `report.md` — footprint report and its Markdown source.
- `layer2.html` / `riemann-layer2-digest.md` — Layer 2 digest and source.
- `template.html` / `proof-digest-submission-template.md` — proposed one-page template and source.
- `lean/footprint.py` — first-pass Lean footprint extractor; `lean/README.md`, `lean/sample.lean`, and `lean/footprint-report-sample.md` document it.
- `footprint-statements.md` / `.json` — extractor output for the project's `Statements` module.
- `build-main.log`, `build-main2.log`, `cache-get.log`, `audit.log` — build/cache/audit logs.
- `essay.md` — essay source.

## Important limits

Formal certification establishes that a derivation is valid relative to its statement and axioms; it does not by itself establish novelty, importance, or human understanding. Reports of claims and community certifications are not a substitute for reading the proofs. The public audit is an external record; this machine did not reproduce it.

## Republishing

The site is static. Put the contents of this directory at the root of a public GitHub repo named `jclptp-hash.github.io` (or use project pages under any repo), then enable Pages with source `main` / `/ (root)`. No build step is required.
