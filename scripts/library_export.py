#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export selected sheets of the bundled statistics workbook to UTF-8 TSV files
for targeted inspection.

Example:
    python scripts/library_export.py --out .tmp_library --sheets 02_术语库,05_搭配库,06_句型模板
"""
import argparse
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_XLSX = SKILL_ROOT / "assets" / "中文句型搭配与术语统计库.xlsx"
KEY_SHEETS = [
    "00_使用说明", "02_术语库", "03_术语变体与统一",
    "05_搭配库", "06_句型模板", "08_用词统计", "18_参考论文优先榜",
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--xlsx", default=str(DEFAULT_XLSX))
    ap.add_argument("--out", required=True)
    ap.add_argument("--sheets", help="comma-separated sheet names; default = key sheets")
    ap.add_argument("--list", action="store_true", help="only list sheet names")
    args = ap.parse_args()

    try:
        import openpyxl
    except ImportError:
        print("openpyxl is required: pip install openpyxl", file=sys.stderr)
        return 2

    wb = openpyxl.load_workbook(args.xlsx, read_only=True, data_only=True)
    if args.list:
        for name in wb.sheetnames:
            print(name)
        return 0

    sheets = [s.strip() for s in args.sheets.split(",")] if args.sheets else KEY_SHEETS
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in sheets:
        if name not in wb.sheetnames:
            print(f"skip missing sheet: {name}", file=sys.stderr)
            continue
        ws = wb[name]
        rows = []
        for row in ws.iter_rows(values_only=True):
            rows.append("\t".join("" if v is None else str(v).replace("\n", " ").replace("\t", " ") for v in row))
        path = out / f"{name}.tsv"
        path.write_text("\n".join(rows), encoding="utf-8")
        print(f"{name}: {len(rows)} rows -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
