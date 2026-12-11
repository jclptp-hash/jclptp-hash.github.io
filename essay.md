# The bottleneck moved

**A field note on AI-assisted mathematics, December 2026**

For most of the history of mathematics, the scarce thing was a proof. In 2026 it looks like that is no longer quite true for a certain class of problems. The scarce thing may now be an *explanation*.

## What happened

In September 2026, OpenAI reported a forced blow-up result for the Navier–Stokes equations. In October it released a large dump of papers claiming solutions to a few hundred open problems. On 20 November, Levent Alpöge, then a mathematician at Harvard and now at Anthropic, announced a proof of the Riemann Hypothesis with the help of Claude; the next day the Lean FRO and the Mathlib Initiative issued a joint statement certifying it. On 24 November, Anthropic and OpenAI both released proofs of VP versus VNP, a problem closely related to P versus NP. P versus NP itself remains open.

The Fermat's Last Theorem result is the clearest illustration. Anthropic reported that Claude worked largely autonomously for eleven days, wrote about 13 million lines of Lean, and proved roughly 29,500 intermediate theorems (30,300 along the way, 29,500 used in the final proof). The result uses only Lean's three standard axioms, and a comparator confirmed that the theorem statement matches Mathlib's statement of FLT. Kevin Buzzard, who had led a multi-year community formalization effort, said the project he had started in 2024 was "in some sense answered" — and that his question had not sufficiently anticipated the speed of the machines.

The Lean community's statement on the Riemann Hypothesis is a model of bureaucratic care. It does not merely say "it compiles." It separates four questions that are easy to conflate:

1. **The statement is correct** — it is Mathlib's `RiemannHypothesis`, vetted by experts.
2. **The library compiles** — dozens of people reproduced the build.
3. **The code proves the right statement** — a isolating file imports only Mathlib, and two independent comparators (`comparator` and `con-leche`) confirm the proved theorem is exactly that statement.
4. **The proof is valid** — the raw proof export was checked by Lean's kernel, `con-leche`, `con-ron`, and third-party checkers in other languages; the latter two come with formal proofs, relative to set theory, that they cannot accept a false proof. The checks ran on an inert export, out of reach of malicious code in the source.

That is a real protocol, and it is reusable. It catches the failure modes that matter: a wrong statement, a build that only works on the author's machine, a theorem that is true but not the theorem anyone asked about, and a checker with a bug.

But notice what it does not say. It does not say what the proof *is*. It does not say which ideas are load-bearing, whether the result generalizes, why the key inequality works, or what a reader should be able to do after reading it. As Buzzard put it: "We know that this is a proof, but we don't actually know what the proof is."

## What a certificate is — and is not

A certificate is a finite object checked by a trusted kernel. It is excellent at one thing: excluding a broken derivation. If the kernel is sound and the statement is the one you wanted, no counterexample to the logic survives.

That is a negative guarantee. It is silent on meaning. A proof can be valid, enormous, and still be a wall of lemmas in which the actual mathematical idea is invisible. Worse, a valid proof can be *unusable*: it may not connect to the results a field needs, it may not generalize, and it may not be the proof that teaches anyone anything.

The 2026 flood made this concrete. Hundreds of claims arrived faster than they could be read. Some were wrong; some were right but unoriginal; some were right and important; some were right and would change how a field works. A certificate sorts the first question. It does nothing for the other three.

## The missing layer: narrative

The natural response is to add a human-readable summary. But a summary written to be reassuring is not a digest. It can hide the hard parts, repeat the abstract, and create the illusion of understanding.

A useful digest should be **specific enough to check**. It should let a reader verify the important claims without re-reading all 17 million lines, and it should say plainly what it does not cover.

I propose a three-layer artifact for any AI-assisted mathematical claim:

**Layer 0 — Certificate.** The exact statement, the build command, the environment and versions, the axiom list, an inert proof export, and the logs of independent checkers. The Lean community's four criteria are a good template. The key discipline is separating *statement identity*, *build reproducibility*, *theorem-to-statement matching*, and *proof validity* into four checkable items.

**Layer 1 — Footprint.** What the result depends on: definitions, key lemmas, axioms, and the critical path. Where do the novel ideas enter? What happens if a named lemma is removed? What is the size and complexity profile, and which parts are boilerplate? The footprint is what turns a giant library into a map. It is also what lets someone audit the existing corpus: if you can enumerate the dependencies of a classical result, you can ask whether a new proof accidentally relies on something false, or whether an old proof has a hidden gap.

**Layer 2 — Narrative.** A human-readable explanation at a declared level — expert, informed non-expert, or curious — with three to five "reader tasks": statements the reader should be able to make, steps they should be able to follow, and checks they can perform on their own. The narrative is not a substitute for the proof. It is an index into it, and it should be written so that its claims can be falsified.

The hard part is Layer 2, and it is not a formatting problem. It requires mathematical taste. But taste can be made operational: a digest should name the main idea in one sentence, the key reduction in one paragraph, the delicate step in one paragraph, and the thing a reader should distrust if they only read half of it. That is a specification, not a vibe.

## What this changes

First, **what gets rewarded**. If proof production becomes cheap, the scarce human contribution shifts toward choosing problems, spotting the right formulation, building the narrative, and judging novelty. Those are real skills, and they should be recognized as such. Terence Tao has suggested that humans will play a larger role as communicators and interpreters of AI proofs; that may be less a concession than an accurate description of where the bottleneck is.

Second, **governance**. Authors should remain responsible for claims, including machine-assisted ones. AI companies should publish digests and dependency reports alongside papers, not just paper dumps; the current pattern of quiet GitHub releases and large PDF bundles makes independent assessment harder. Journals and reference managers should require Layer 0 and Layer 1 at submission, and Layer 2 for anything that gets cited. The Association for Human Mathematics, founded in September 2026 with more than a thousand members, has chosen a boycott of AI companies and AI-generated texts. That is a coherent position for some people, but it is a symptom of missing norms more than a solution to them. A shared standard is more useful than a purity test, because it lets skeptics and enthusiasts look at the same object.

Third, **the corpus**. Formalization is not only a generator; it is a searchlight. The same pipeline that checks a new proof can audit old ones. The Kepler conjecture needed a twelve-referee panel that settled for "99 percent certain" before Flyspeck formalized the result; Perelman's Poincaré proof took years of exposition to accept. If formalization becomes routine, some of those long waits become shorter, and some false or shaky results become visible. That is a public good, and it is underrated relative to the headline theorems.

Fourth, **education**. The worry about "cognitive surrender" is real: if students can produce a checked proof in an afternoon, what is the point of learning to derive one? The answer is not to ban the tools. It is to change the task. Learn the *why*, learn to read a proof critically, learn to find the gap. A field that suddenly has more proofs than it has explainers needs teachers and editors more than it needs referees.

## What I did next — and what remains

1. **Write the standard down where it can be argued with.** A one-page template with the four Layer 0 criteria, a required footprint sketch, and a narrative checklist. Standards fail when they are vague; they work when a reviewer can mark a box.
2. **Build the footprint extractor (v0.1, done).** Start with Lean: parse imports, declarations, `#print axioms` output, and the dependency graph behind a theorem; emit a critical path and a "what breaks if you remove this lemma" report. I built `lean/footprint.py` and ran it on a 14-line self-contained file: `target2` resolves to `classical_em` → `target` → `target2`, with axiom closure `propext`, `Classical.choice`, `Quot.sound`. It is deliberately crude — lexical matching, not the elaborator — but it produces the Layer 1 artifact in practice. A rigorous version needs Lean's environment and proof terms.
3. **Run it on the Riemann library (full cache restored, cone query not completed).** I obtained the released archive (175,187 files, 17,374,215 lines, SHA-256 `9631b4f0…`), installed the pinned toolchain and Mathlib cache, and built `Statements`. `lake build Main` reached 9,017 of 11,872 jobs before the time-box; `Main.olean` was not produced then, so there was no footprint for `riemannHypothesis`. With `/dev/sdb1` (804 GB free), `lake exe cache get` completed with exit 0: 175,187 module archives restored, 175,188 `.olean` files, and `Main.olean` now exists. A new Lean tool (`tools/Deps.lean`) computes the true environment-level dependency cone, but three local attempts (kill, 30-minute timeout, two-hour timeout) produced no output, so the cone size is not locally computed. The independent MIT audit records the five theorems' axiom closure: only `propext`, `Classical.choice`, `Quot.sound`. For now that audit is accepted; free streaming tools exist but need the full ~61.6 GB export. Details and logs: `riemann-footprint/report.md`.
4. **Write the narrative myself as a test (done).** I wrote `narrative/riemann-layer2-digest.md`: the claim, what a certificate does and does not cover, five reader tasks, what a real narrative would need, and a twelve-question questionnaire for eliciting the proof team's account. It is deliberately a plan, not a claim about the proof's contents. If it cannot be written from public sources, that is a finding: the certificate is ahead of the commentary.
5. **Make the tool boringly usable (partly done).** The web builder has a form, a generated digest, a copy button, and a print view; the Lean tool is a CLI. A second subagent drafted the paper-side template (`standard/proof-digest-submission-template.md`). Next: a one-command wrapper that shows the graph honestly, lexical limits included. If a reviewer needs a PhD workflow to fill it in, it will not get filled in.

The telescope analogy is apt, with a caveat. Astronomers did not stop deciding where to look when the telescope arrived; they gained objects they had no names for. Mathematics may become more like a humanities discipline — reading proofs closely, arguing about meaning — but the "where to look" question remains human, and it may matter more than ever. The machine can check the moves. It cannot yet tell you which move was the point.

## Addendum: the first tool (9 December)

I installed Lean 4.36 for the sample and wrote the first footprint extractor. It parses a Lean file, asks `#print axioms` about each declaration, builds a lexical dependency graph among the file's own declarations, and prints a dependency-first closure with the union of axioms. On a small chain (`classical_em` → `target` → `target2`) it reports the right three-node closure and the three classical axioms. The full sample report and usage notes are in `lean/`.

A subagent then obtained the released Riemann archive — 175,187 files, 17,374,215 lines, SHA-256 `9631b4f020199e580ba86178cb56c6e9b09f690c2369a80dc4334aa93f49c7fc` — installed the pinned toolchain and Mathlib cache, and built the `Statements` module. `lake build Main` reached 9,017 of 11,872 jobs before the time-box; `Main.olean` was never produced, so there is no footprint for `riemannHypothesis`. The four statement definitions are axiom-clean (only `propext`, `Classical.choice`, `Quot.sound`), but that is a result about statements, not proofs. A full build is about 13.4 hours on 32 cores, and no prebuilt `.olean` cache is published. See `riemann-footprint/report.md` for the reproducible commands and logs.

A second subagent drafted a proposed one-page submission template/checklist covering Layer 0 checks, a Layer 1 footprint sketch, a Layer 2 narrative checklist, red flags, a cover note, and reviewer sign-off. It is labeled proposed, not adopted: `standard/proof-digest-submission-template.md`.

The useful part is not the demo. It is that Layer 1 can be made concrete enough to disagree with: a reviewer can ask what a result depends on, and get a list that can be wrong in identifiable ways. That is a better starting point for a standard than another essay about understanding.

## Artifacts

- This essay: `essay.md`.
- Interactive digest builder: `index.html`.
- Footprint tool and sample: `lean/footprint.py`, `lean/README.md`, `lean/footprint-report-sample.md`.
- Riemann footprint attempt (partial): `riemann-footprint/report.md`.
- Layer 2 digest: `narrative/riemann-layer2-digest.md`.
- Proposed submission template: `standard/proof-digest-submission-template.md`.

## Sources

- Anthropic, "Formalizing Fermat's Last Theorem" (4 Sep 2026): https://www.anthropic.com/research/formalizing-fermats-last-theorem
- Lean FRO / Mathlib Initiative, "Lean verification of the Riemann Hypothesis" (21 Nov 2026): https://leanprover-community.github.io/blog/posts/riemann-hypothesis/
- CNN, "Did AI kill math? How the field has changed forever" (8 Dec 2026): https://www.cnn.com/2026/12/08/science/ai-math-disruption
- Nature News, "'If we can solve Riemann, what can't we do?'" (25 Nov 2026): https://www.nature.com/articles/d41586-026-03835-0
- New Scientist, "Two AI companies reveal 'Earth-shattering' solutions to major maths problem" (24 Nov 2026): https://www.newscientist.com/article/2600542-two-ai-companies-reveal-earth-shattering-solutions-to-major-maths-problem/
- Alweiss, "Beyond Theorem-Proving: How Hard Are Mathematical Conjectures for AI?" (arXiv:2612.00126, 30 Nov 2026): https://arxiv.org/abs/2612.00126

*Note on status: these are reports of claims and community certifications, not a substitute for reading the proofs. Formal certification establishes that a derivation is valid relative to its statement and axioms; it does not by itself establish novelty, importance, or human understanding. Official prize statuses can lag community assessment.*
