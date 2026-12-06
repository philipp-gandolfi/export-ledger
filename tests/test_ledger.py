from dataclasses import replace
from pathlib import Path

import pytest

from export_ledger.cli import main
from export_ledger.ledger import Record, compare, notes_for, read, share

BASE = Record(
    "A", "metro", 2025, 100.0, "goods", "exporter address", "v1", "nominal", True, "s", True
)


def codes(notes: list[object]) -> list[str]:
    return [n.code for n in notes]  # type: ignore[attr-defined]


def test_metro_goods_figure_carries_all_caveats() -> None:
    assert codes(notes_for(BASE)) == ["EL-00", "EL-03", "EL-02", "EL-05"]


def test_comparison_flags_each_difference() -> None:
    other = replace(
        BASE,
        year=2024,
        vintage="v2",
        coverage="goods+services",
        attribution="origin",
        includes_reexports=False,
    )
    assert codes(compare(BASE, other)) == ["EL-01", "EL-02", "EL-03", "EL-04", "EL-05"]


def test_like_for_like_has_no_comparison_notes() -> None:
    assert compare(BASE, replace(BASE, value_usd_millions=200.0)) == []


def test_share_and_zero_guard() -> None:
    s, notes = share(BASE, replace(BASE, value_usd_millions=400.0))
    assert s == 0.25 and notes == []
    with pytest.raises(ValueError):
        share(BASE, replace(BASE, value_usd_millions=0.0))


def test_bundled_national_figures_match_the_source() -> None:
    path = Path(__file__).parents[1] / "src/export_ledger/examples/ledger.csv"
    goods, services, *_ = read(path)
    assert goods.value_usd_millions == 2_191_920 and services.value_usd_millions == 1_237_893
    assert not goods.model and not services.model


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    assert "36.1%" in capsys.readouterr().out
