# footprint.py — a first-pass Layer 1 footprint extractor for Lean 4

This is the first concrete tool from the "bottleneck moved" argument: for a
Lean declaration, what does it depend on locally, and which axioms does the
result rest on?

It is triage, not a final authority. The point is to make a large proof legible
enough to review — the Layer 1 "footprint" — without pretending a lexical scan
is the same as the elaborator.

## Quick start

Requires Lean 4 (tested with 4.36.0) and Python 3.10+.

```bash
python3 footprint.py sample.lean
python3 footprint.py sample.lean --target target2
python3 footprint.py sample.lean --json
```

`sample.lean` is a 14-line self-contained file (core Lean, no Mathlib) with a
small chain:

```lean
def double (n : Nat) : Nat := n + n

theorem double_pos {n : Nat} (h : 0 < n) : 0 < double n := by
  unfold double
  exact Nat.add_pos_left h n

theorem classical_em (p : Prop) : p ∨ ¬p := Classical.em p

theorem target (p : Prop) (h : p) : p ∨ ¬p := classical_em p

theorem target2 (p : Prop) (h : p) : p ∨ ¬p := target p h
```

For `target2`, the report shows a three-node closure:

```
classical_em
target
target2
```

with axiom closure `propext`, `Classical.choice`, `Quot.sound`. The full
generated report is in [`footprint-report-sample.md`](footprint-report-sample.md).

## How it works

1. **Parse** top-level declarations (`theorem`, `lemma`, `def`, `abbrev`,
   `axiom`, `inductive`, `structure`, `class`) from the source, with line
   ranges and rough signatures.
2. **Query Lean** on a temporary copy of the file, appending `#print axioms`
   for every declaration. Lean reports each declaration's axiom dependency
   directly, including the three classical axioms when they are used.
3. **Match locally** by scanning each proof body for identifiers that correspond
   to declarations in the same file. This builds a small lexical graph.
4. **Close** the graph with a postorder traversal, so the report lists
   dependencies before dependents, and unions the axiom sets along the closure.

## Using it on a real project

In a Lake project, point `LEAN` at `lake env lean` so imports and Mathlib resolve:

```bash
LEAN="lake env lean" python3 footprint.py path/to/Foo.lean
```

Make sure the project's build cache is present (for Mathlib,
`lake exe cache get` before the first run). The tool writes a temporary copy of
the file next to the original and removes it afterwards.

## What it is not

- **Not a semantic dependency analysis.** It matches identifiers lexically in
  proof bodies. It can miss references introduced by notation, macros, or
  instance arguments, and can over-report names that appear in comments or
  strings.
- **Not a replacement for `#print axioms` or the kernel.** The axiom data comes
  from Lean; the graph is a first pass.
- **Not a novelty or importance score.** A footprint tells you what a result
  rests on, not whether it matters.

## What a rigorous version needs

A real extractor would use Lean's environment/elaborator rather than source
text: resolve constants through the environment, walk the proof term (or the
declaration's value) after zeta/beta reduction, handle notation and macros
properly, and emit a graph with edges for definitions, theorem references,
instances, and axioms. That is a Lean plugin or a wrapper around the
elaborator — the natural next increment after this triage tool.
