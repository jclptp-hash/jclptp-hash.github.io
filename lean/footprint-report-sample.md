# Layer 1 footprint: `sample.lean`

## `double` (def)

- **Lines:** 4–5
- **Statement (source):** `def double (n : Nat) : Nat`
- **Direct axioms:** none

**Lexical dependencies:**

_none found by lexical matching._

**Closure:** 1 declaration; axioms: none

```
double
```

## `double_pos` (theorem)

- **Lines:** 6–9
- **Statement (source):** `theorem double_pos {n : Nat} (h : 0 < n) : 0 < double n`
- **Direct axioms:** none

**Lexical dependencies:**

| declaration | lines | axioms |
|---|---|---|
| `double` | 4–5 | — |

**Closure:** 2 declarations; axioms: none

```
double
double_pos
```

## `classical_em` (theorem)

- **Lines:** 10–11
- **Statement (source):** `theorem classical_em (p : Prop) : p ∨ ¬p`
- **Direct axioms:** `propext`, `Classical.choice`, `Quot.sound`

**Lexical dependencies:**

_none found by lexical matching._

**Closure:** 1 declaration; axioms: `Classical.choice`, `Quot.sound`, `propext`

```
classical_em
```

## `target` (theorem)

- **Lines:** 12–13
- **Statement (source):** `theorem target (p : Prop) (h : p) : p ∨ ¬p`
- **Direct axioms:** `propext`, `Classical.choice`, `Quot.sound`

**Lexical dependencies:**

| declaration | lines | axioms |
|---|---|---|
| `classical_em` | 10–11 | propext, Classical.choice, Quot.sound |

**Closure:** 2 declarations; axioms: `Classical.choice`, `Quot.sound`, `propext`

```
classical_em
target
```

## `target2` (theorem)

- **Lines:** 14–14
- **Statement (source):** `theorem target2 (p : Prop) (h : p) : p ∨ ¬p`
- **Direct axioms:** `propext`, `Classical.choice`, `Quot.sound`

**Lexical dependencies:**

| declaration | lines | axioms |
|---|---|---|
| `target` | 12–13 | propext, Classical.choice, Quot.sound |

**Closure:** 3 declarations; axioms: `Classical.choice`, `Quot.sound`, `propext`

```
classical_em
target
target2
```

## Caveats

- Lexical matching is a first pass: it can miss notation/macros/instance arguments and can over-report names in comments or strings.
- Axioms are those reported by Lean's #print axioms for each declaration; the closure is the union over the lexical graph.
- This is triage, not a proof of semantic dependence. For a rigorous footprint, use the elaborator or a dedicated dependency analysis.

