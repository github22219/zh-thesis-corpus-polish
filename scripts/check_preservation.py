#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check that a polished chapter preserves technical invariants.

Required: citation brackets, numeric tokens, LaTeX environment counts and
brace balance. Added numbers are reported as warnings unless --strict.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

CITE = re.compile(r"\[\s*\d+(?:\s*[,，–—-]\s*\d+)*\s*\]")
NUM = re.compile(r"\d+(?:\.\d+)?")
PUNCT = {
    "double_full_stop": r"。\s*。",
    "double_comma": r"，\s*，",
    "double_semicolon": r"；\s*；",
    "double_colon": r"：\s*：",
    "comma_then_stop": r"[，；：]\s*。",
    "empty_paren": r"（\s*）",
}
ENV_TOKENS = [
    "\\begin{figure}", "\\end{figure}",
    "\\begin{table}", "\\end{table}",
    "\\begin{equation}", "\\end{equation}",
    "\\label{", "\\tag{", "\\includegraphics",
    "\\textsuperscript{", "\\textsubscript{",
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--original", required=True)
    ap.add_argument("--revised", required=True)
    ap.add_argument("--strict", action="store_true", help="also fail when numeric tokens are added")
    args = ap.parse_args()

    o = Path(args.original).read_text(encoding="utf-8")
    n = Path(args.revised).read_text(encoding="utf-8")
    ok = True

    c1, c2 = collections.Counter(CITE.findall(o)), collections.Counter(CITE.findall(n))
    if c1 != c2:
        ok = False
        print("FAIL citation multiset changed")
        print("  removed:", c1 - c2)
        print("  added:  ", c2 - c1)
    else:
        print(f"PASS citations: {sum(c1.values())} occurrences unchanged")

    n1, n2 = collections.Counter(NUM.findall(o)), collections.Counter(NUM.findall(n))
    removed, added = n1 - n2, n2 - n1
    if removed:
        ok = False
        print("FAIL numeric tokens removed:", dict(removed))
    else:
        print("PASS numeric tokens: none removed")
    if added:
        msg = f"WARN numeric tokens added (check they are cross-references/legit): {dict(added)}"
        print(msg)
        if args.strict:
            ok = False

    for tok in ENV_TOKENS:
        if o.count(tok) != n.count(tok):
            ok = False
            print(f"FAIL env/token count changed: {tok} {o.count(tok)} -> {n.count(tok)}")
    if ok:
        print("PASS LaTeX environment/token counts unchanged")

    if o.count("{") != o.count("}") or n.count("{") != n.count("}"):
        ok = False
        print(f"FAIL brace balance: original {o.count('{')}/{o.count('}')} revised {n.count('{')}/{n.count('}')}")
    else:
        print(f"PASS brace balance: {n.count('{')}/{n.count('}')}")

    bad = []
    for name, pat in PUNCT.items():
        if re.search(pat, n):
            bad.append(name)
    if bad:
        ok = False
        print("FAIL punctuation lint:", ", ".join(bad))
    else:
        print("PASS punctuation lint")

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
