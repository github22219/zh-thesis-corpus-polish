#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Score a Chinese thesis chapter or plain-text draft against the bundled
中文句型搭配与术语统计库 catalog.

Typical usage:
    python scripts/library_usage.py --text draft.tex --json baseline.json
    python scripts/library_usage.py --text revised.tex --compare baseline.json
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATTERNS = SKILL_ROOT / "assets" / "library_patterns.json"
DEFAULT_TERMS = SKILL_ROOT / "assets" / "library_terms.json"


def strip_latex(text: str) -> str:
    t = re.sub(r"(?s)\\begin\{equation\}.*?\\end\{equation\}", " ", text)
    t = re.sub(r"(?s)\\begin\{table\}.*?\\end\{table\}", " ", t)
    t = re.sub(r"(?s)\\begin\{figure\}.*?\\end\{figure\}", " ", t)
    t = re.sub(
        r"\\(?:cite|label|ref|includegraphics|section|subsection|subsubsection|chapter)"
        r"(?:\[[^\]]*\])?\{[^}]*\}",
        " ",
        t,
    )
    t = re.sub(r"\$[^$]*\$", " ", t)
    t = re.sub(r"\\[a-zA-Z]+", " ", t)
    t = re.sub(r"[{}]", " ", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    return t


def load_patterns(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    seen, out = set(), []
    for it in items:
        key = it.get("template")
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


def load_terms(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["items"] if isinstance(data, dict) else data


def score(text: str, patterns, terms):
    body = strip_latex(text)
    sents = [s.strip() for s in re.split(r"(?<=[。！？])", body) if s.strip() and len(s.strip()) > 8]
    total_hits = 0
    items_used = 0
    rows = []
    for it in patterns:
        regex = it.get("regex", "")
        try:
            p = re.compile(regex)
        except re.error:
            continue
        hits = len(p.findall(body))
        sent_hits = sum(1 for s in sents if p.search(s)) if hits else 0
        total_hits += hits
        if hits:
            items_used += 1
        rows.append(
            {
                "kind": it.get("source") or it.get("kind", ""),
                "category": it.get("category", ""),
                "template": it.get("template", ""),
                "priority": it.get("priority", ""),
                "ref_body_occ": it.get("ref_body_occ", ""),
                "hits": hits,
                "sentence_hits": sent_hits,
            }
        )

    term_rows = []
    for it in terms:
        variants = it.get("variants") or [it.get("term", "")]
        count = 0
        for v in variants:
            if v:
                count += len(re.findall(re.escape(v), body, re.I))
        if count:
            term_rows.append(
                {
                    "term": it.get("term", ""),
                    "category": it.get("category", ""),
                    "priority": it.get("priority", ""),
                    "count": count,
                }
            )

    rows.sort(key=lambda r: (-r["hits"], r["template"]))
    term_rows.sort(key=lambda r: -r["count"])
    return {
        "prose_chars": len(re.sub(r"\s+", "", body)),
        "sentences": len(sents),
        "pattern_hits": total_hits,
        "pattern_items_total": len(patterns),
        "pattern_items_used": items_used,
        "pattern_coverage": round(items_used / len(patterns), 4) if patterns else 0,
        "rows": rows,
        "zero_hit_templates": [r["template"] for r in rows if r["hits"] == 0],
        "terms": term_rows,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", required=True, help="target .tex/.md/.txt file")
    ap.add_argument("--patterns", default=str(DEFAULT_PATTERNS))
    ap.add_argument("--terms", default=str(DEFAULT_TERMS))
    ap.add_argument("--json", help="write full scoring JSON here")
    ap.add_argument("--compare", help="baseline JSON produced by an earlier run")
    ap.add_argument("--top", type=int, default=12, help="show top patterns")
    args = ap.parse_args()

    text = Path(args.text).read_text(encoding="utf-8")
    patterns = load_patterns(Path(args.patterns))
    terms = load_terms(Path(args.terms))
    result = score(text, patterns, terms)

    print(
        f"{args.text}\n"
        f"  prose chars: {result['prose_chars']} | sentences: {result['sentences']}\n"
        f"  pattern hits: {result['pattern_hits']} | items used: "
        f"{result['pattern_items_used']}/{result['pattern_items_total']} "
        f"({result['pattern_coverage'] * 100:.1f}%)"
    )

    if args.compare:
        base = json.loads(Path(args.compare).read_text(encoding="utf-8"))
        b_hits = base.get("pattern_hits", 0)
        b_used = base.get("pattern_items_used", 0)
        b_total = base.get("pattern_items_total", result["pattern_items_total"])
        delta = result["pattern_hits"] - b_hits
        pct = (delta / b_hits * 100) if b_hits else 0
        print(
            f"  vs baseline: hits {b_hits} -> {result['pattern_hits']} "
            f"({delta:+d}, {pct:+.1f}%) | items {b_used}/{b_total} -> "
            f"{result['pattern_items_used']}/{result['pattern_items_total']}"
        )

    print("\nTop patterns:")
    for r in result["rows"][: args.top]:
        if r["hits"]:
            print(f"  {r['hits']:3d}  {r['template']}")

    print("\nTop terms:")
    for r in result["terms"][: args.top]:
        print(f"  {r['count']:3d}  {r['term']}")

    if args.json:
        Path(args.json).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\nJSON written: {args.json}")


if __name__ == "__main__":
    sys.exit(main())
