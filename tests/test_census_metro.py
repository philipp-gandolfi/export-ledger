from pathlib import Path

from export_ledger.census_metro import METROS, parse, read, write

# Layout of the Census table. Real lines for four metros (2025 Q4 release, public domain);
# the Chicago line is SYNTHETIC test input with invented numbers.
TEXT = """U.S. Exports by Metropolitan Area
in millions of U.S. dollars, not seasonally adjusted
2025 Q4 2025 Q3 2025 Q2 2025 Q1 2024 Q4 2025 Annual 2024 Annual
Total Exports 563,965 540,445 551,471 522,609 517,339 2,178,489 2,064,517
Houston-Pasadena-The Woodlands, TX 44,197 43,191 44,868 45,080 45,596 177,336 180,958
Dallas-Fort Worth-Arlington, TX 13,315 14,343 12,889 13,010 12,708 53,557 51,041
Chicago-Naperville-Elgin, IL-IN (2) 1,000 1,000 1,000 1,000 900 4,000 3,600
Los Angeles-Long Beach-Anaheim, CA 15,644 16,184 15,400 15,339 14,649 62,566 58,906
San Francisco-Oakland-Fremont, CA 7,437 6,297 6,737 7,382 6,385 27,853 23,832
Source: U.S. Census Bureau; U.S. Exports by Metropolitan Area, March 12, 2026.
"""


def test_parse_five_metros_labels_and_release() -> None:
    labels, rows, release = parse(TEXT)
    assert labels[-2:] == ["2025 Annual", "2024 Annual"] and len(labels) == 7
    assert {r.short for r in rows} == set(METROS)
    total = next(r for r in rows if r.short == "Table total")
    assert total.values["2025 Annual"] == 2178489
    houston = next(r for r in rows if r.short == "Houston")
    assert (
        houston.values["2025 Annual"] == 177336
        and houston.msa == "Houston-Pasadena-The Woodlands, TX"
    )
    chicago = next(r for r in rows if r.short == "Chicago")
    assert chicago.values["2025 Q4"] == 1000 and chicago.msa.startswith(
        "Chicago-Naperville-Elgin, IL-IN"
    )
    assert release == "March 12, 2026"


def test_write_and_read_round_trip(tmp_path: Path) -> None:
    labels, rows, _ = parse(TEXT)
    write(labels, rows, tmp_path / "x.csv")
    labels2, rows2 = read(tmp_path / "x.csv")
    assert labels2 == labels and rows2 == rows


def test_ytd_header() -> None:
    text = (
        "2026 Q2 2026 Q1 2025 Q4 2025 Q3 2025 Q2 2026 YTD 2025 YTD\n"
        "Dallas-Fort Worth-Arlington, TX 15,604 14,857 13,315 14,343 12,889 30,461 25,899\n"
    )
    labels, rows, _ = parse(text)
    assert labels[-1] == "2025 YTD" and rows[0].values["2026 YTD"] == 30461
