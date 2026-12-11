-- sample.lean — a tiny self-contained file for testing the footprint extractor.
-- No Mathlib: core Lean only, so the tool can be tested without a large dependency build.

def double (n : Nat) : Nat := n + n

theorem double_pos {n : Nat} (h : 0 < n) : 0 < double n := by
  unfold double
  exact Nat.add_pos_left h n

theorem classical_em (p : Prop) : p ∨ ¬p := Classical.em p

theorem target (p : Prop) (h : p) : p ∨ ¬p := classical_em p

theorem target2 (p : Prop) (h : p) : p ∨ ¬p := target p h
