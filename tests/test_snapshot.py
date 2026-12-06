"""The metro figures in the bundled ledger must equal the checked-in Census extract."""

import csv
from pathlib import Path

import pytest

from export_ledger.ledger import read

ROOT = Path(__file__).parents[1]
EXTRACT = ROOT / "data/census_metro_exports_q42025.csv"


@pytest.mark.skipif(not EXTRACT.exists(), reason="extract not present")
def test_ledger_matches_the_census_extract() -> None:
    with EXTRACT.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    ledger = read(ROOT / "src/export_ledger/examples/ledger.csv")
    by = {(r.area, r.year): r.value_usd_millions for r in ledger}
    for r in rows:
        area = "United States (metro table total)" if r["metro"] == "Table total" else r["msa"]
        for year in (2024, 2025):
            assert by[(area, year)] == float(r[f"{year} Annual"])
    assert len([r for r in ledger if r.area_type == "metro"]) == 10
