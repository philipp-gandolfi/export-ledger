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
    goods, services, m24, m25 = recs
    print(show(goods))
    print(show(services))
    total = goods.value_usd_millions + services.value_usd_millions
    print(f"Services share of 2025 exports: {services.value_usd_millions / total:.1%}")
    print()
    print(show(m25))
    s, issues = share(m25, goods)
    print(f"Metro A (MODEL) as a share of U.S. goods exports: {s:.2%}")
    for i in issues:
        print(f"   {i.code} {i.message}")
    growth = m25.value_usd_millions / m24.value_usd_millions - 1
    print(f"Metro A (MODEL) growth 2024 to 2025: {growth:.1%}")
    for i in compare(m24, m25):
        print(f"   {i.code} {i.message}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
