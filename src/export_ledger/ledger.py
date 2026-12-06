"""Records of export figures and the checks that keep a comparison honest."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

COVERAGE = {"goods", "services", "goods+services"}
AREA_TYPES = {"nation", "state", "metro"}
PRICE = {"nominal", "real"}


@dataclass(frozen=True)
class Record:
    area: str
    area_type: str
    year: int
    value_usd_millions: float
    coverage: str
    attribution: str  # e.g. "exporter address", "origin of movement", "residency"
    vintage: str  # release or revision, e.g. "BEA 2026-06-09"
    price_basis: str
    includes_reexports: bool | None  # None: the source does not say
    source: str
    model: bool  # True for invented example data


@dataclass(frozen=True)
class Note:
    code: str
    message: str


def read(path: Path) -> list[Record]:
    out = []
    with path.open(newline="") as handle:
        for i, r in enumerate(csv.DictReader(handle), start=2):
            rec = Record(
                area=r["area"].strip(),
                area_type=r["area_type"].strip(),
                year=int(r["year"]),
                value_usd_millions=float(r["value_usd_millions"]),
                coverage=r["coverage"].strip(),
                attribution=r["attribution"].strip(),
                vintage=r["vintage"].strip(),
                price_basis=r["price_basis"].strip(),
                includes_reexports={"true": True, "false": False}.get(
                    r["includes_reexports"].strip().lower()
                ),
                source=r["source"].strip(),
                model=r.get("model", "").strip().lower() == "true",
            )
            if rec.coverage not in COVERAGE or rec.area_type not in AREA_TYPES:
                raise ValueError(f"line {i}: bad coverage or area_type")
            if rec.price_basis not in PRICE:
                raise ValueError(f"line {i}: price_basis must be nominal or real")
            out.append(rec)
    return out


def notes_for(rec: Record) -> list[Note]:
    """What a single figure is not."""
    notes = [Note("EL-00", "A gross export value: not domestic value added, profit or wages.")]
    if rec.area_type == "metro" and "exporter" in rec.attribution:
        notes.append(
            Note(
                "EL-03",
                "Assigned by the exporter's address, which need not be where the goods were made.",
            )
        )
    if rec.coverage == "goods":
        notes.append(Note("EL-02", "Goods only: services exports are not in this figure."))
    if rec.includes_reexports is None:
        notes.append(Note("EL-05", "The source does not say whether re-exports are included."))
    elif rec.includes_reexports:
        notes.append(
            Note("EL-05", "Includes re-exports of foreign goods, which were not produced here.")
        )
    return notes


def compare(a: Record, b: Record) -> list[Note]:
    """Reasons a comparison between two figures may mislead."""
    out = []
    if a.vintage != b.vintage:
        out.append(Note("EL-01", f"Different releases ({a.vintage} vs {b.vintage})."))
    if a.coverage != b.coverage:
        out.append(Note("EL-02", f"Different coverage ({a.coverage} vs {b.coverage})."))
    if a.attribution != b.attribution:
        out.append(Note("EL-03", f"Different attribution ({a.attribution} vs {b.attribution})."))
    if a.year != b.year and "nominal" in {a.price_basis, b.price_basis}:
        out.append(Note("EL-04", "Years compared in nominal dollars: price changes are included."))
    if a.includes_reexports is None and b.includes_reexports is None:
        out.append(Note("EL-05", "Unknown for both figures whether re-exports are included."))
    elif None in (a.includes_reexports, b.includes_reexports):
        out.append(Note("EL-05", "Unknown for one figure whether re-exports are included."))
    elif a.includes_reexports != b.includes_reexports:
        out.append(Note("EL-05", "One figure includes re-exports and the other does not."))
    return out


def share(part: Record, whole: Record) -> tuple[float, list[Note]]:
    """Part as a share of a whole, with the reasons the share may mislead."""
    if whole.value_usd_millions <= 0:
        raise ValueError("the whole must be positive")
    return part.value_usd_millions / whole.value_usd_millions, compare(part, whole)
