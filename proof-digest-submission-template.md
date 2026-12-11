# Proof-digest submission template (proposed v0.1)

Author fills; reviewer ticks. **Proposed, not adopted.** Layers: **0 certificate** (true and right statement?), **1 footprint** (what it rests on?), **2 narrative** (human usable?).

## 1. Metadata

- **Claim (one sentence, exact statement):** `____________________`
- **Author / accountability:** name, affiliation, email; human signer: `__________`
- **AI assistance:** model/version/date `__________`; what it did (prove / formalize / draft / summarize) `__________`; human review time `__________`; unverified AI claims `__________`
- **Source / archive:** URL or DOI `__________`; commit/hash `__________`; deposit (Zenodo/OSF/arXiv) `__________`; size/license `__________`
- **Status:** ☐ preprint ☐ submitted ☐ peer-reviewed ☐ certified by named body `__________`

## 2. Layer 0 — Certificate (P pass / F fail / U unknown; evidence required)

| # | Check | P/F/U | Evidence |
|---|---|---|---|
| 0.1 | **Statement identity.** Proved statement is authoritative — Mathlib's `RiemannHypothesis`/`FermatLastTheorem`, expert-vetted — not a paraphrase or special case; custom statements need expert sign-off. | ☐ P ☐ F ☐ U | module/declaration `__________`; custom sign-off `__________` |
| 0.2 | **Build from inert export.** Clean checkout, no local patches, build log; a non-author reproduces it. | ☐ P ☐ F ☐ U | command `__________`; log hash `__________`; reproducer `__________` |
| 0.3 | **Environment / versions.** Lean toolchain, Mathlib commit, platform, OS, container/lockfile. | ☐ P ☐ F ☐ U | Lean `___` / Mathlib `___` / platform `___` |
| 0.4 | **Axioms.** `#print axioms`; only `propext`, `Classical.choice`, `Quot.sound` or every extra named. No `sorry`; `native_decide`/extra axioms declared and justified. | ☐ P ☐ F ☐ U | closure `__________`; exceptions `__________` |
| 0.5 | **Theorem-to-statement match.** Isolating file imports only Mathlib; two independent comparators confirm exact type (RH: `comparator`, `con-leche –compare`). Record versions/hashes and what was compared (universes, implicit args). | ☐ P ☐ F ☐ U | comparator 1 `__________`; comparator 2 `__________`; diff/log `__________` |
| 0.6 | **Independent checkers.** Raw export checked by Lean kernel plus independent checkers (RH: `con-leche`, `con-ron`, third-party in other languages); `con-leche`/`con-ron` have formal soundness arguments relative to set theory. Name/versions/logs; inert export. | ☐ P ☐ F ☐ U | checkers `__________`; soundness argument `__________`; log hash `__________` |
| 0.7 | **What was NOT checked.** Informal correctness, novelty/importance, dependent theorems, performance, etc. | ☐ P ☐ F ☐ U | `__________` |

Any F/U blocks "certified"; a self-check is not an independent check.

## 3. Layer 1 — Footprint (≤ 8 lines)

- **Dependencies:** Mathlib commit, top modules, external libs, custom axioms. `__________`
- **Critical path:** 3–6 declarations in the longest chain (name, lines); where size/time concentrates. `__________`
- **Novelty entry:** new vs imported lemmas; lemma, definition, or reformulation; where used. `__________`
- **Size / complexity:** lines, declarations, files, build time, boilerplate share (RH 17M lines; FLT 13M, 29,500 used, ~7% of non-boilerplate lines from failures). `__________`
- **Removal / sensitivity:** stub/delete candidate lemma `L` and rebuild — if target still goes through, `L` is not load-bearing; if it fails, record where. Or weaken one hypothesis/change one constant; record survival. Test/result `__________`
- **Remains unclear:** semantic dependence, notation/macros, v0.1 lexical limits; rigorous version needs the elaborator. `__________`

## 4. Layer 2 — Narrative

- **Reader level:** ☐ expert ☐ informed non-expert ☐ curious; assumed background `__________`
- **Main idea (one sentence):** `__________`
- **Key reduction (one paragraph):** `__________`
- **Delicate step (one paragraph):** `__________`
- **Checkable reader tasks (3–5, with pass criteria):**
  1. `__________` — pass if `__________`
  2. `__________` — pass if `__________`
  3. `__________` — pass if `__________`
  4. `__________` — pass if `__________`
  5. `__________` — pass if `__________`
- **What to distrust if reading only half:** `__________`
- **What the digest does not cover:** `__________`
- **After reading, a reader should be able to:** `__________`

## 5. Red flags (any one = stop or resolve before certification)

☐ Statement mismatch (different/stronger/weaker statement; unvetted custom statement)
☐ Hidden assumptions (extra axioms, `sorry`, unchecked `native_decide`, hypotheses absent from statement)
☐ Unreproducible build (author machine only; unpinned versions; local patches)
☐ No independent check (self-check only; no second tool; no third-party checker for flagship claim)
☐ Unclear novelty (restates known theorem; no prior-work comparison; new proof of old result, no new use)
☐ No named human author/accountability (AI-only authorship; no signer)

## 6. Author cover note (4–6 sentences)

We submit `________________` as a machine-checked result in Lean `___`/Mathlib commit `___`, with the exact statement at `__________` and a build that N people reproduced from an inert export. The proof uses only `__________`; the statement was compared with Mathlib's `__________` by `comparator` and `con-leche –compare`, and the raw export was checked by `__________`. We claim no novelty, importance, or understanding from the certificate alone; Layer 1–2 are separate and incomplete in `__________`. The named human author, `__________`, is responsible for the claim and this disclosure. Layer 0 establishes validity, not significance; consult `__________` before citing. We welcome reproduction attempts and will release `__________` on request.

## 7. Reviewer sign-off

Reviewer `__________` (role `__________`, date `__________`; not author, not vendor-paid ☐). Inspected: ☐ build ☐ statement match ☐ checker log ☐ footprint ☐ narrative. Layer 0 ☐ pass ☐ fail ☐ unknown; Layer 1 ☐ adequate ☐ thin ☐ absent; Layer 2 ☐ adequate ☐ thin ☐ absent. Verdict: ☐ certified ☐ with conditions (`__________`) ☐ not certified. Notes/signature: `____________________`

**Status caveat:** certification establishes validity relative to statement and axioms, not novelty, importance, or understanding. Proposed template, not adopted.

Sources: Lean FRO/Mathlib, “Lean verification of the Riemann Hypothesis” (21 Nov 2026), https://leanprover-community.github.io/blog/posts/riemann-hypothesis/; Anthropic, “Formalizing Fermat’s Last Theorem” (4 Sep 2026), https://www.anthropic.com/research/formalizing-fermats-last-theorem.
