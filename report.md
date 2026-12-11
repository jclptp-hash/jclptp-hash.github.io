# Riemann-library footprint attempt — full cache restored, local cone query not completed

Date: 2026-12-09. Scope: the Lean 4 source of Levent Alpöge's announced RH/GRH
formalisation (20 Nov 2026), and a Layer 1 footprint run on it with the project's
`lean/footprint.py`.

**Bottom line.** The full source was obtained and byte-verified (175,187 files,
17,374,215 lines, SHA-256 of the archive matches the published manifest), the
pinned toolchain and Mathlib cache were fetched, and the project's *statement*
library builds and was footprinted successfully. The *main theorem* initially
could not be built inside the 20–30 minute window: `lake build Main` was at 9,017
of 11,872 jobs when stopped, and `src/Main.olean` did not exist. No local
footprint output for `riemannHypothesis` existed at that point. A later prebuilt-
cache attempt restored 11,246 modules (11,481 oleans, 7.6 GB), but the full
cache/export need about 105 GB and 61.6 GB versus about 39 GB free, so it
stopped before `Main.olean`; the independent MIT audit supplies the axiom
closure (see §6). With `/dev/sdb1` (804 GB free), the full `lake exe cache get`
then completed with exit 0: 175,187 module archives restored, 175,188 `.olean`
files present, and `Main.olean` now exists. A new Lean tool
(`tools/Deps.lean`) computes the true environment-level dependency cone, but
three local attempts (kill, 30-minute timeout, two-hour timeout) produced no
output, so the cone size is not locally computed; §8 records the attempts.
The earlier partial build and the 11,246-module selective restore remain in the
log as the path that got here.

---

## 1. What was obtained

Source: `https://alpo.ge/lean.tar.gz.part01` … `part14` (14 parts of one gzip
stream), as mirrored by `github.com/tomdovodoo/Riemann`,
`github.com/mirkovicdev/riemann-hypothesis-lean`, `github.com/jsmorph/rh`,
`github.com/tamnd/riemann-lean` (all describe the same archive).

| Item | Value |
|---|---|
| Archive (`lean.tar.gz`, joined) | 239,275,554 bytes |
| SHA-256 | `9631b4f020199e580ba86178cb56c6e9b09f690c2369a80dc4334aa93f49c7fc` (matches the published manifest in the mirrors) |
| Unpacked size | ~1.03 GB (1.4 GB with the `.lake` directory after the build) |
| Lean files | 175,187 (`find src/lean/src -name '*.lean' \| wc -l`) |
| Lines | 17,374,215 (`find … -print0 \| xargs -0 cat \| wc -l`) |
| Toolchain pin | `leanprover/lean4:v4.33.1` (`lean/lean-toolchain`) |
| Mathlib pin | `0df444a360eaa60ab8c11dca51a86af692955474` (`lakefile.toml`) |
| Entry points | `src/Main.lean` (12 lines), `src/Statements.lean` |

Paths (all under the permitted directory):

```
/home/whateveryousayman/free-thought/riemann-footprint/src/lean.tar.gz
/home/whateveryousayman/free-thought/riemann-footprint/src/lean/      # extracted project
/home/whateveryousayman/free-thought/riemann-footprint/lean-env.sh   # wrapper for footprint.py
/home/whateveryousayman/free-thought/riemann-footprint/footprint-statements.md / .json
/home/whateveryousayman/free-thought/riemann-footprint/build-main.log / build-main2.log
/home/whateveryousayman/free-thought/riemann-footprint/cache-get.log
```

### Acquisition commands (reproducible)

```bash
mkdir -p riemann-footprint/src && cd riemann-footprint/src
for i in $(seq -w 1 14); do
  curl -fsSL -o lean.tar.gz.part$i https://alpo.ge/lean.tar.gz.part$i
done
cat lean.tar.gz.part{01..14} > lean.tar.gz
sha256sum lean.tar.gz
# 9631b4f020199e580ba86178cb56c6e9b09f690c2369a80dc4334aa93f49c7fc  lean.tar.gz
tar -xzf lean.tar.gz
find lean/src -name '*.lean' | wc -l          # 175187
find lean/src -name '*.lean' -print0 | xargs -0 cat | wc -l   # 17374215
```

Note: `alpo.ge/lean.tar.gz.olean.tar.gz`, `/cache.tar.gz`, `/lean.olean.tar.gz`
all return HTML (not archives) — **no prebuilt `.olean` cache is published by
the author**; the archive contains 0 `.olean` files.

---

## 2. Build

```bash
export PATH=$HOME/.elan/bin:$PATH
elan toolchain install leanprover/lean4:v4.33.1     # succeeded; 4.33.1 present
cd riemann-footprint/src/lean
lake exe cache get        # Mathlib cache for 0df444a3: 8690 files, EXIT=0 (~3 min)
lake build Statements     # 8706 jobs, 31s, "Build completed successfully"
```

`Statements` builds cleanly (it imports Mathlib and defines the four statement
propositions). 2.4 GB of `.lake/build` after the partial Main build; 44 GB disk free.

### Main theorem build (not completed)

```bash
lake build Main           # 11872 jobs total, -j default
```

Measured progress from `build-main2.log`:

```
[9017/11872] Built Formalism.PadicSubsetSums.… (last entry at stop)
```

An earlier capped run (`build-main.log`, 300 s) reached `[8845/11902]`; the job
count shifted slightly (11902 → 11872) as lake re-scoped after the first run.
The tail is slow: after ~8,900 modules the rate fell to roughly 3 modules/minute,
consistent with large proofs under `maxHeartbeats = 4000000` and `--tstack=400000`.
The process was stopped deliberately at the time-box; `Main.olean` was not produced.

Independent public data point (not my measurement): `github.com/leecrossley/riemann-lean-account`
reports a full build as `lake build Main` exiting 0 with "183893 jobs", all 175,187
modules, 13.4 hours on 32 cores, and `riemannHypothesis` depending on 1,478,219
declarations. That is consistent with the 11,872-job `Main` target here being a
subset of a much larger full build, and with the build being out of reach on 8
cores in 30 minutes.

---

## 3. Footprint run that did complete

Command (the wrapper exists because `footprint.py` runs Lean with the working
directory of the source file, which is `src/`, not the Lake project root):

```bash
LEAN=/home/whateveryousayman/free-thought/riemann-footprint/lean-env.sh \
  python3 /home/whateveryousayman/free-thought/lean/footprint.py \
  src/lean/src/Statements.lean --json > footprint-statements.json
```

`lean-env.sh` is:

```sh
#!/bin/sh
cd /home/whateveryousayman/free-thought/riemann-footprint/src/lean || exit 1
exec lake env lean "$@"
```

Real output (`footprint-statements.md`, JSON in `footprint-statements.json`):

```
## `RiemannZetaZerosOnLine` (def)
- Direct axioms: `propext`, `Classical.choice`, `Quot.sound`
- Lexical dependencies: _none found by lexical matching._
- Closure: 1 declaration; axioms: `Classical.choice`, `Quot.sound`, `propext`

## `DirichletLNonvanishingRightOfHalf` (def)   → same: 3 axioms, closure 1
## `DirichletLZerosOnLine` (def)                → same: 3 axioms, closure 1
## `PrimitiveDirichletLZerosOnLine` (def)        → same: 3 axioms, closure 1
```

All four targets: closure size 1, direct axioms exactly
`propext`, `Classical.choice`, `Quot.sound`, and the tool's standard three
caveats. The extractor was first checked on the project's own
`lean/sample.lean --target target2`, reproducing the documented 3-node closure
(`classical_em`, `target`, `target2`) and the same axiom triple — i.e. the tool
works, and the statement layer is axiom-clean apart from Lean's three standard
axioms.

**What this does and does not show.** It shows the four *statement* definitions in
the released project elaborate against Mathlib and depend on no custom axiom and
no `sorryAx`. It says nothing about the proofs: the statement layer is `def … :
Prop` with no proof term, so a one-node closure is expected, not a result about
the argument.

---

## 4. Why the main-theorem footprint is absent

`src/Main.lean` is:

```lean
import Statements
import Supplements.Kernels.MainTheoremsAll

theorem riemannHypothesis : RiemannHypothesis := rhOfAll
theorem riemannZeta_eq_zero_re : RiemannZetaZerosOnLine := rhOfAll
theorem LFunction_ne_zero_of_half_lt_re : DirichletLNonvanishingRightOfHalf := allChi
theorem LFunction_eq_zero_re : DirichletLZerosOnLine := claimAll.2.1
theorem LFunction_eq_zero_re_of_isPrimitive : PrimitiveDirichletLZerosOnLine := critAll
```

`RiemannHypothesis` and `riemannZeta` come from Mathlib
(`Mathlib.NumberTheory.LSeries.RiemannZeta`), so the statements are Mathlib's; the
proofs live in `Supplements.Kernels.MainTheoremsAll` and its dependencies, i.e.
the bulk of the 175,187 files. Until `Main.olean` exists, `footprint.py` cannot
run `#print axioms riemannHypothesis` (Lean would fail on the missing import), so
no closure or axiom list for the main theorem was produced. I did not fabricate one.

To finish, the minimal next step is:

```bash
cd riemann-footprint/src/lean
lake build Main          # resume; ~2,855 jobs left at the stop point, but a very slow tail
# then:
LEAN=.../lean-env.sh python3 .../footprint.py src/Main.lean --target riemannHypothesis
```

Practical requirements for that run: a prebuilt olean cache for the *original*
archive (none published — the author serves only source), or roughly 15–20 hours
on 32 cores / multiple days on 8 cores plus 20–50 GB for `.lake`, per the
tamnd/riemann-lean `docs/BUILD.md` estimate (5–10 h at 64 cores; 2–4 days at 8
cores) and the 13.4 h/32-core independent build. Disk: 59 GB was free at start;
the full build needs 20–50 GB for `.lake`.

---

## 5. Caveats that matter for reading any future output

1. **Lexical, not semantic.** `footprint.py` parses one file, matches identifiers
   in proof bodies textually, and closes that graph. Imports are not edges: the
   closure of `riemannHypothesis` in `Main.lean` would be ~12 declarations, not the
   ~1.48M-declaration cone that a real dependency analysis must produce. A small
   closure here is a property of the tool's scope, not evidence of modularity.
2. **`#print axioms` is Lean's answer** and is authoritative for the axiom set of
   each declaration it is asked about; the lexical graph and the axiom union over
   it are the tool's construction, and the tool itself says it is triage.
3. Notation, macros, instance arguments and local names can be missed or
   over-reported; comments/strings can be over-reported.
4. Nothing here asserts that the Riemann proof is correct. The only correctness
   claim in play is the public one: the Lean FRO / Mathlib Initiative joint
   statement of 21 Nov 2026 (four criteria: Mathlib statement, compiles, statement
   isolation/comparators, kernel + `con-leche`/`con-ron`/third-party checkers on
   an inert export) says they have full confidence. This attempt neither reproduced
   nor contradicted it — it did not build the proof, and it did not re-run any
   checker.

---

## 6. Prebuilt cache, selective restore, and the public audit

A second attempt looked for a prebuilt environment instead of rebuilding. The
preservation repo `homeowmorphism/riemann-hypothesis-original` documents a
community cache: 175,187 per-module `.ltar` archives, 4.94 GB compressed, about
105 GB unpacked, served from `https://rh-cache.taucetiproject.org`, with a
pinned `modules.jsonl.gz` manifest (13 MB) and SHA-256 checksums. The published
export is 61,570,595,788 bytes (61.6 GB).

What worked:

- Downloaded the manifest and parsed it.
- Asked Lake for missing modules with `lake build +Main --no-build`: 5,042 were
  missing at that point; an earlier `Main`/facet check had produced 6,204.
- Downloaded and SHA-256-verified 11,133 unique archives (251 MB) — the 6,204
  plus 4,929 new from the second set, with 113 already cached.
- Restored 11,246 module jobs with `leantar` into `.lake/build`: 11,481
  `.olean` files, 7.6 GB.

What did not work:

- Lake still reports a ~176,000-job plan with almost everything out-of-date.
  The restored oleans are not being accepted as up-to-date; the cache's
  per-file olean hashes can depend on the absolute build path, and the
  repository/rev cache registration did not resolve in this checkout
  (`outputs not found for revision e50d0981…`). `Main.olean` was not produced.
- The full cache needs ~105 GB and the export ~61.6 GB; this laptop has ~39 GB
  free. Filling the disk to complete the build was not acceptable, so the run
  stopped. A five-minute `lake build +Main` attempt was stopped; no build
  process is left running.

So a single `/home` disk could restore only a fraction of the environment, not
the whole dependency cone of `Main` (the audit says 186,200 imported modules and
2,701,132 constants). Moving the build to `/dev/sdb1` removed that constraint;
see §8.

### Public audit (not produced on this machine)

Sutherland's MIT audit log records the actual `#print axioms` result for the five
theorems:

```
'riemannHypothesis' depends on axioms: [propext, Classical.choice, Quot.sound]
'riemannZeta_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_ne_zero_of_half_lt_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re' depends on axioms: [propext, Classical.choice, Quot.sound]
'LFunction_eq_zero_re_of_isPrimitive' depends on axioms: [propext, Classical.choice, Quot.sound]
```

The same audit reports 186,200 modules imported, 2,701,132 constants, 2,084,256
theorems, and 15 axioms in the environment (all in `Init`, including `sorryAx`).
That is the Layer 0 fact the local build was supposed to produce; it is
independently recorded, and I did not reproduce it locally.

### Bottom line

The source, cache, and tooling are real; the limiting factor is disk/bandwidth,
not the idea. A machine with ~105 GB free (or a cloud VM/CI with that much
storage) could restore the full cache and run `footprint.py` on `Main.lean`.
This laptop cannot do that without endangering its own disk, so the honest
result is: partial environment restored, full build not run, public audit used
for the axiom closure.

---

## 7. Files

```
riemann-footprint/
  report.md                     this file
  lean-env.sh                   wrapper so footprint.py can use `lake env lean`
  footprint-statements.md       real extractor output, Statements.lean
  footprint-statements.json     same, machine-readable
  build-main.log                 capped 300 s run (reached 8845/11902)
  build-main2.log                uncapped run, stopped at 9017/11872
  cache-get.log                  `lake exe cache get` output
  audit.log                      MIT Sutherland `#print axioms` audit (2,062 bytes)
  selective/
    filter_manifest.py           select manifest rows for a missing-module list
    restore_selected.py          restore a filtered manifest with leantar
    fetch-artifacts.py           upstream cache downloader
    restore-cache.py             upstream restore logic (jobs/hashes)
    rh_filtered.jsonl.gz         5,042 selected manifest rows
    rh_mapping.jsonl             downloader mapping
    rh_digests.json              artifact SHA-256 map
    rh_missing_plus_modules.txt  the 5,042 missing-module list
  src/lean.tar.gz               239,275,554-byte archive, SHA-256 as above
  src/lean/                     extracted project (175,187 .lean files, unmodified)
  ```

  ---

  ## 8. Full cache restore on /dev/sdb1

  `/dev/sdb1` (mounted at `/media/whateveryousayman/DATA`, 804 GB free) was used
  for the full cache. `lake exe cache get` for the pinned revision downloaded the
  4.94 GB project cache (two archives failed SHA-256 on the first pass and were
  re-downloaded successfully), then restored 175,187 modules with stock `leantar`
  (24 workers). Result: 175,188 `.olean` files, `Main.olean` (7,872 bytes), and
  about 85 GB of new build data on disk (697 GB free afterward). The log is at
  `/media/whateveryousayman/DATA/rh/cache-get.log` (`EXIT:0`).

  The local `#print axioms` query and the `tools/Deps.lean` cone computation were
  run against the restored `Main.olean` with an explicit 4.33.1 `LEAN_PATH`
  (Lake's own `--no-build` plan scan was slow on NTFS, over five minutes). Three
  attempts have been made: the first was killed (`EXIT:143`), the second timed
  out at 30 minutes (`EXIT:124`), and the third at two hours (`EXIT:124`); none
  wrote output. The local cone size is therefore not computed, and is not
  inferred. The public audit in §6 remains the independent record of the five
  theorems' axiom closure.

  A free streaming route exists: `lean4export` NDJSON (format 3.1.0) plus
  `lean-export-stream`/`con-ron-stream` can process the export in one pass with
  bounded memory, but the full export is ~61.6 GB and the public challenge
  export (sha256 `bd484ac9…b2b9`) is the missing input. I did not attempt that
  transfer/processing; the public audit is accepted for the axiom closure.