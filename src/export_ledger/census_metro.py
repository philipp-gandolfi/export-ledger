"""Census Bureau, U.S. Exports by Metropolitan Area: fetch the PDF, keep five metros.

The series assigns each export to the metro area of the exporter's address (the U.S.
Principal Party in Interest, USPPI, in the Origin of Movement ZIP-code series), not to the
plant that made the goods. It covers goods only; no sub-national series exists for services.
"""

from __future__ import annotations

import csv
import io
import re
import urllib.request
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

URL = "https://www.census.gov/foreign-trade/statistics/state/metro{quarter}.pdf"
UA = {"User-Agent": "export-ledger (+https://github.com/philipp-gandolfi/export-ledger)"}

# Short name -> how the metro area's name starts in the Census table (2023 delineations).
METROS = {
    "Chicago": "Chicago-Naperville-Elgin",
    "Houston": "Houston-Pasadena-The Woodlands",
    "Dallas": "Dallas-Fort Worth-Arlington",
    "Los Angeles": "Los Angeles-Long Beach-Anaheim",
    "San Francisco": "San Francisco-Oakland-Fremont",
    "Table total": "Total Exports",  # all metro and non-metro exports in the table
}
HEADER = re.compile(r"\d{4} (?:Q\d|Annual|YTD)")
RELEASE = re.compile(r"U\.S\. Exports by Metropolitan Area,\s+([A-Z][a-z]+ \d{1,2}, \d{4})")


@dataclass(frozen=True)
class MetroRow:
    short: str
    msa: str
    values: dict[str, int]  # column label -> millions of dollars


def parse(text: str) -> tuple[list[str], list[MetroRow], str | None]:
    """Column labels, rows for the five metros, and the release date printed in the table."""
    labels: list[str] = []
    rows: list[MetroRow] = []
    for raw in text.splitlines():
        line = re.sub(r"\(\d+\)", " ", raw).strip()
        if not labels and len(HEADER.findall(line)) >= 5:
            labels = HEADER.findall(line)
            continue
        for short, start in METROS.items():
            if not labels or not line.startswith(start) or short in {r.short for r in rows}:
                continue
            numbers = re.findall(r"\d{1,3}(?:,\d{3})+|\d+", line[len(start) :])
            numbers = [n for n in numbers if "," in n or len(n) <= 3][-len(labels) :]
            if len(numbers) == len(labels):
                msa = line[: line.index(numbers[0], len(start))].strip()
                values = [int(n.replace(",", "")) for n in numbers]
                rows.append(MetroRow(short, msa, dict(zip(labels, values, strict=True))))
    match = RELEASE.search(" ".join(text.split()))
    return labels, rows, match.group(1) if match else None


def write(labels: list[str], rows: list[MetroRow], path: Path) -> None:
    with path.open("w", newline="") as handle:
        w = csv.writer(handle)
        w.writerow(["metro", "msa", *labels])
        for r in rows:
            w.writerow([r.short, r.msa, *(r.values[x] for x in labels)])


def read(path: Path) -> tuple[list[str], list[MetroRow]]:
    with path.open(newline="") as handle:
        table = list(csv.reader(handle))
    labels = table[0][2:]
    rows = [
        MetroRow(t[0], t[1], dict(zip(labels, map(int, t[2:]), strict=True))) for t in table[1:]
    ]
    return labels, rows


def fetch(quarter: str, destination: Path) -> Path:  # pragma: no cover - network
    from pypdf import PdfReader  # optional: pip install pypdf

    url = URL.format(quarter=quarter)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        pdf = r.read()
    text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(pdf)).pages)
    labels, rows, release = parse(text)
    missing = set(METROS) - {r.short for r in rows}
    for line in text.splitlines():
        if any(line.strip().startswith(s) for s in METROS.values()) or HEADER.search(line):
            print("PDF line:", line)
    if missing:
        raise SystemExit(f"not found in {url}: {sorted(missing)}")
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / f"census_metro_exports_{quarter}.csv"
    write(labels, rows, path)
    stamp = datetime.now(UTC).strftime("%Y-%m-%d")
    (destination / f"census_metro_exports_{quarter}_SOURCE.txt").write_text(
        f"Retrieved {stamp} (UTC) from {url}\n"
        f"U.S. Census Bureau, U.S. Exports by Metropolitan Area, release of {release}.\n"
        "Millions of U.S. dollars, not seasonally adjusted, goods only.\n"
    )
    print(path.read_text())
    return path
