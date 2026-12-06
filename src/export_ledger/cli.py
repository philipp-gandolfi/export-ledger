"""Command line: export-ledger demo | notes FILE.csv."""

from __future__ import annotations

import argparse
from importlib import resources
from pathlib import Path

from export_ledger import __version__, census_metro
from export_ledger.ledger import Record, compare, notes_for, read, share


def show(rec: Record) -> str:
    tag = " (MODEL)" if rec.model else ""
    lines = [f"{rec.area}{tag}, {rec.year}, {rec.coverage}: ${rec.value_usd_millions:,.0f} million"]
    lines += [f"   {n.code} {n.message}" for n in notes_for(rec)]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="export-ledger")
    parser.add_argument("--version", action="version", version=f"export-ledger {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="annotate the bundled records")
    n = sub.add_parser("notes", help="annotate every record in your CSV")
    n.add_argument("path", type=Path)
    fm = sub.add_parser("fetch-metros", help="download the Census metro export table (needs pypdf)")
    fm.add_argument("--quarter", required=True, help="e.g. q42025")
    fm.add_argument("--destination", type=Path, default=Path("fetched"))
    args = parser.parse_args(argv)
    if args.command == "fetch-metros":
        census_metro.fetch(args.quarter, args.destination)
        return 0
    if args.command == "notes":
        for rec in read(args.path):
            print(show(rec))
        return 0
    with resources.as_file(resources.files("export_ledger").joinpath("examples/ledger.csv")) as p:
        recs = read(p)
    goods, services = recs[0], recs[1]
    table = {r.year: r for r in recs if r.area.endswith("(metro table total)")}
    metros = [r for r in recs if r.area_type == "metro"]
    print(show(goods))
    print(show(services))
    total = goods.value_usd_millions + services.value_usd_millions
    print(f"Services share of 2025 U.S. exports: {services.value_usd_millions / total:.1%}")
    print()
    print("Goods exports by metro area, millions of dollars (Census, release of March 12, 2026):")
    print(f"{'Metro area':<38}{'2024':>9}{'2025':>9}{'Change':>8}{'Share 2025':>12}")
    by_area: dict[str, dict[int, Record]] = {}
    for r in metros:
        by_area.setdefault(r.area, {})[r.year] = r
    for area, years in by_area.items():
        a, b = years[2024], years[2025]
        change = b.value_usd_millions / a.value_usd_millions - 1
        s, _ = share(b, table[2025])
        print(
            f"{area[:37]:<38}{a.value_usd_millions:>9,.0f}{b.value_usd_millions:>9,.0f}"
            f"{change:>8.1%}{s:>12.2%}"
        )
    print(f"Share: of the table's own 2025 total, ${table[2025].value_usd_millions:,.0f} million.")
    print("Every metro figure:")
    for note in notes_for(metros[1]):
        print(f"   {note.code} {note.message}")
    print("Every change from 2024 to 2025:")
    for i in compare(metros[0], metros[1]):
        print(f"   {i.code} {i.message}")
    print(
        f"The table total (${table[2025].value_usd_millions:,.0f} million) is not the "
        f"national goods figure (${goods.value_usd_millions:,.0f} million):"
    )
    for i in compare(table[2025], goods):
        print(f"   {i.code} {i.message}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
