#!/usr/bin/env python3
"""footprint.py — a first-pass Layer 1 footprint extractor for Lean 4.

It answers a narrow, useful question: for a declaration, what does it depend on
locally, and which axioms does the result rest on?

Usage:
    python3 footprint.py FILE.lean
    python3 footprint.py FILE.lean --target NAME
    python3 footprint.py FILE.lean --json

How it works (v0.1):
  1. Parses top-level declarations from the source.
  2. Copies the file, appends #print axioms / #print commands, and runs Lean.
  3. Uses lexical matching to find local identifiers mentioned in each proof body.
  4. Reports the axiom closure and a dependency graph, with caveats.

This is deliberately a *triage* tool, not a replacement for Lean's elaborator.
Lexical matching can miss references introduced by notation, macros, or instance
arguments, and can over-report names that merely appear in comments or strings.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from typing import Iterable

LEAN_CMD = shlex.split(
    os.path.expanduser(os.environ.get("LEAN", "") or shutil.which("lean") or "~/.elan/bin/lean")
)

DECL_RE = re.compile(
    r"^(?:private\s+)?(theorem|lemma|def|abbrev|axiom|inductive|structure|class)"
    r"\s+([A-Za-z_][\w']*(?:\.[A-Za-z_][\w']*)*)"
)
KEYWORDS = {
    "by", "exact", "apply", "intro", "intros", "have", "show", "from", "obtain",
    "rcases", "cases", "constructor", "left", "right", "simp", "unfold", "rewrite",
    "rw", "calc", "let", "fun", "if", "then", "else", "match", "return", "sorry",
    "do", "for", "in", "to", "some", "none", "true", "false", "not", "and", "or",
    "forall", "exists", "example", "theorem", "lemma", "def", "abbrev", "axiom",
    "inductive", "structure", "class", "namespace", "end", "section", "variable",
    "variables", "open", "import", "mutual", "where", "deriving", "instance",
    "lemma", "theorem", "def",
}
IDENT_RE = re.compile(r"[A-Za-z_][\w']*")


@dataclass
class Decl:
    name: str
    kind: str
    start_line: int
    end_line: int
    signature: str
    body: str

    @property
    def short(self) -> str:
        return self.name.split(".")[-1]


@dataclass
class Report:
    file: str
    targets: list[dict] = field(default_factory=list)
    caveats: list[str] = field(default_factory=list)


def parse_decls(text: str) -> list[Decl]:
    lines = text.splitlines()
    decls: list[Decl] = []
    i = 0
    n = len(lines)
    while i < n:
        m = DECL_RE.match(lines[i])
        if not m:
            i += 1
            continue
        kind, name = m.group(1), m.group(2)
        start = i
        # A declaration block ends at the next top-level declaration or at a
        # top-level `end`/`namespace`. This is a heuristic for v0.1.
        j = i + 1
        while j < n:
            s = lines[j]
            if re.match(r"^(?:private\s+)?(?:theorem|lemma|def|abbrev|axiom|inductive|structure|class)\s", s) \
               or re.match(r"^(?:end|namespace|section)\b", s):
                break
            j += 1
        block = lines[start:j]
        # Signature: text before the first top-level `:=` in the block.
        sig_lines: list[str] = []
        body_lines: list[str] = []
        seen_colon_eq = False
        for k, line in enumerate(block):
            if not seen_colon_eq and ":=" in line:
                # Keep the signature part before := on this line.
                before = line.split(":=", 1)[0]
                if before.strip():
                    sig_lines.append(before)
                seen_colon_eq = True
                rest = line.split(":=", 1)[1]
                if rest.strip():
                    body_lines.append(rest)
            elif seen_colon_eq:
                body_lines.append(line)
            else:
                sig_lines.append(line)
        decls.append(
            Decl(
                name=name,
                kind=kind,
                start_line=start + 1,
                end_line=j,
                signature=" ".join(x.strip() for x in sig_lines).strip(),
                body="\n".join(body_lines),
            )
        )
        i = j
    return decls


def find_target(decls: list[Decl], target: str | None) -> list[Decl]:
    if target:
        matches = [d for d in decls if d.name == target or d.short == target]
        if not matches:
            sys.exit(f"target not found: {target}")
        return matches
    return [d for d in decls if d.kind in {"theorem", "lemma", "def"}]


def run_lean_report(src: str, queries: Iterable[str], timeout: int = 180) -> tuple[dict[str, list[str]], str, bool]:
    """Run a temp copy of src with #print axioms commands; return name -> axioms, output, ok."""
    d = os.path.dirname(os.path.abspath(src))
    fd, tmp = tempfile.mkstemp(suffix=".lean", prefix=".footprint_", dir=d)
    os.close(fd)
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(open(src, encoding="utf-8").read())
            f.write("\n-- footprint tool queries --\n")
            for q in queries:
                f.write(f"#print axioms {q}\n")
        proc = subprocess.run(
            [*LEAN_CMD, tmp],
            cwd=d,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = proc.stdout + "\n" + proc.stderr
        if proc.returncode != 0:
            # Lean may still print partial results; surface errors instead.
            return {}, out, False
        axioms: dict[str, list[str]] = {}
        for line in out.splitlines():
            m = re.match(r"^'([^']+)' depends on axioms: \[(.*)\]$", line.strip())
            if m:
                names = [x.strip().strip("'") for x in m.group(2).split(",") if x.strip()]
                axioms[m.group(1)] = names
                continue
            m = re.match(r"^'([^']+)' does not depend on any axioms$", line.strip())
            if m:
                axioms[m.group(1)] = []
        return axioms, out, True
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def lexical_deps(decl: Decl, all_decls: list[Decl]) -> list[Decl]:
    names = {d.name: d for d in all_decls}
    shorts = {d.short: d for d in all_decls if d.short != d.name}
    found: list[Decl] = []
    for tok in IDENT_RE.findall(decl.body):
        if tok in KEYWORDS:
            continue
        if tok == decl.name or tok == decl.short:
            continue
        hit = names.get(tok)
        if hit is None:
            # Allow Namespace.local references.
            hit = shorts.get(tok.split(".")[-1])
        if hit is not None and hit not in found:
            found.append(hit)
    return found


def closure_edges(decls: list[Decl]) -> dict[str, list[str]]:
    return {d.name: [x.name for x in lexical_deps(d, decls)] for d in decls}


def reachable(start: str, edges: dict[str, list[str]]) -> list[str]:
    """Dependencies first (postorder), then the start declaration."""
    seen: set[str] = set()
    order: list[str] = []

    def visit(n: str) -> None:
        if n in seen:
            return
        seen.add(n)
        for d in edges.get(n, []):
            visit(d)
        order.append(n)

    visit(start)
    return order


def build_report(src: str, target: str | None) -> Report:
    text = open(src, encoding="utf-8").read()
    decls = parse_decls(text)
    if not decls:
        sys.exit("no declarations found")
    targets = find_target(decls, target)
    edges = closure_edges(decls)
    axioms, raw, ok = run_lean_report(src, [d.name for d in decls])
    report = Report(file=os.path.abspath(src))

    if not ok:
        print("Lean reported errors; no footprint produced.\n", file=sys.stderr)
        print(raw[:4000], file=sys.stderr)
        sys.exit(1)

    for t in targets:
        deps = [d for d in lexical_deps(t, decls) if d.name != t.name]
        closure = reachable(t.name, edges)
        closure_ax: set[str] = set()
        for dname in closure:
            closure_ax.update(axioms.get(dname, []))
        report.targets.append(
            {
                "name": t.name,
                "kind": t.kind,
                "lines": [t.start_line, t.end_line],
                "signature": t.signature,
                "axioms": axioms.get(t.name, []),
                "dependencies": [
                    {
                        "name": d.name,
                        "lines": [d.start_line, d.end_line],
                        "axioms": axioms.get(d.name, []),
                    }
                    for d in deps
                ],
                "closure": closure,
                "closure_axioms": sorted(closure_ax),
            }
        )
    report.caveats.extend(
        [
            "Lexical matching is a first pass: it can miss notation/macros/instance arguments and can over-report names in comments or strings.",
            "Axioms are those reported by Lean's #print axioms for each declaration; the closure is the union over the lexical graph.",
            "This is triage, not a proof of semantic dependence. For a rigorous footprint, use the elaborator or a dedicated dependency analysis.",
        ]
    )
    return report


def render_md(report: Report) -> str:
    out: list[str] = [f"# Layer 1 footprint: `{os.path.basename(report.file)}`", ""]
    for t in report.targets:
        out.append(f"## `{t['name']}` ({t['kind']})")
        out.append("")
        out.append(f"- **Lines:** {t['lines'][0]}–{t['lines'][1]}")
        out.append(f"- **Statement (source):** `{t['signature']}`")
        out.append(f"- **Direct axioms:** {', '.join(f'`{a}`' for a in t['axioms']) if t['axioms'] else 'none'}")
        out.append("")
        out.append("**Lexical dependencies:**")
        if t["dependencies"]:
            out.append("")
            out.append("| declaration | lines | axioms |")
            out.append("|---|---|---|")
            for d in t["dependencies"]:
                ax = ", ".join(d["axioms"]) if d["axioms"] else "—"
                out.append(f"| `{d['name']}` | {d['lines'][0]}–{d['lines'][1]} | {ax} |")
        else:
            out.append("")
            out.append("_none found by lexical matching._")
        out.append("")
        out.append(f"**Closure:** {len(t['closure'])} declaration{'s' if len(t['closure']) != 1 else ''}; axioms: {', '.join(f'`{a}`' for a in t['closure_axioms']) if t['closure_axioms'] else 'none'}")
        out.append("")
        out.append("```")
        for name in t["closure"]:
            out.append(name)
        out.append("```")
        out.append("")
    if report.caveats:
        out.append("## Caveats")
        out.append("")
        for c in report.caveats:
            out.append(f"- {c}")
        out.append("")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="First-pass Lean footprint extractor")
    ap.add_argument("file")
    ap.add_argument("--target", help="declaration name (default: all theorems/lemmas/defs)")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of markdown")
    args = ap.parse_args()

    report = build_report(args.file, args.target)
    if args.json:
        print(json.dumps({"file": report.file, "targets": report.targets, "caveats": report.caveats}, indent=2))
    else:
        print(render_md(report))


if __name__ == "__main__":
    main()
