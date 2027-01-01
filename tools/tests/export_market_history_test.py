"""Coverage for complete, interrupted, and branched archive exports."""

import csv
from pathlib import Path

import pytest

from market_tools.export_market_history import export_csv

# Fourteen archive rows: five original baskets, Infosys, then eight more baskets.
WORLD_PAIRS = range(1, 29, 2)


def sample_week(week: int, day: str, include_share: bool = True) -> str:
    pairs = (1, 3, 5) if include_share else (1, 3)
    return "".join(
        f"MD_MARKET_ROW|{week}|{day}|{pair}|42.50|-1.25|END\n" for pair in pairs
    )


def test_repeat_export_replaces_campaign_history(tmp_path: Path):
    source, destination = tmp_path / "dump.log", tmp_path / "portfolio.csv"
    first = sample_week(1, "First Friday")
    second = sample_week(2, "Second Friday", include_share=False)
    for records, count in ((first + second, 5), (first, 3)):
        source.write_text(
            "MD_MARKET_BEGIN\n" + records + "MD_MARKET_END\n", encoding="utf-8"
        )
        assert export_csv(source, destination) == count
        with destination.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) == count
        assert (rows[-1]["close_usd"], rows[-1]["weekly_return_pct"]) == (
            "42.50",
            "-1.25",
        )
        assert rows[0]["week_ending"] == "First Friday"


@pytest.mark.parametrize(
    "failure", ["truncated", "duplicate", "missing_basket", "bad_number"]
)
def test_invalid_dump_preserves_previous_csv(tmp_path: Path, failure: str):
    source, destination = tmp_path / "dump.log", tmp_path / "report.csv"
    records = sample_week(1, "Friday")
    if failure == "duplicate":
        records += records
    elif failure == "missing_basket":
        records = records.splitlines(keepends=True)[0]
    elif failure == "bad_number":
        records = records.replace("42.50", "invalid", 1)
    end = "" if failure == "truncated" else "MD_MARKET_END\n"
    source.write_text("MD_MARKET_BEGIN\n" + records + end, encoding="utf-8")
    destination.write_text("previous export", encoding="utf-8")
    with pytest.raises(ValueError):
        export_csv(source, destination)
    assert destination.read_text(encoding="utf-8") == "previous export"


def test_rolling_archive_starts_at_oldest_retained_week(tmp_path: Path):
    source, destination = tmp_path / "dump.log", tmp_path / "rolling.csv"
    weeks = [
        f"MD_MARKET_ROW|{week}|Friday {week}|{pair}|30.20|0.125|END"
        for week in (40, 41)
        for pair in WORLD_PAIRS
    ]
    source.write_text("\n".join(["MD_MARKET_BEGIN_WORLD", *weeks, "MD_MARKET_END"]))
    assert export_csv(source, destination) == len(weeks)
    with destination.open(encoding="utf-8-sig") as stream:
        per_week = len(WORLD_PAIRS)
        assert [row["week"] for row in csv.DictReader(stream)][::per_week] == [
            "40",
            "41",
        ]
    for invalid in (
        weeks[:per_week] + weeks[:per_week],
        [w.replace("|40|", "|0|") for w in weeks[:per_week]],
    ):
        source.write_text(
            "\n".join(["MD_MARKET_BEGIN_WORLD", *invalid, "MD_MARKET_END"])
        )
        with pytest.raises(ValueError):
            export_csv(source, destination)


def test_world_archive_requires_all_baskets(tmp_path: Path):
    source, dest = tmp_path / "world.log", tmp_path / "world.csv"
    records = [f"MD_MARKET_ROW|1|Friday|{pair}|30.20|0.125|END" for pair in WORLD_PAIRS]
    source.write_text("\n".join(["MD_MARKET_BEGIN_WORLD", *records, "MD_MARKET_END"]))
    assert export_csv(source, dest) == len(records)
    previous = dest.read_bytes()
    source.write_text(
        "\n".join(["MD_MARKET_BEGIN_WORLD", *records[:4], "MD_MARKET_END"])
    )
    with pytest.raises(ValueError, match="Incomplete"):
        export_csv(source, dest)
    gap = [r for r in records if "|11|" not in r]
    source.write_text("\n".join(["MD_MARKET_BEGIN_WORLD", *gap, "MD_MARKET_END"]))
    with pytest.raises(ValueError):
        export_csv(source, dest)
    assert dest.read_bytes() == previous


def test_world_archive_with_held_companies(tmp_path: Path, monkeypatch):
    from market_tools import export_market_history

    monkeypatch.setattr(
        export_market_history, "__file__", str(tmp_path / "converter.py")
    )
    (tmp_path / "companies.csv").write_text(
        "asset_id,name\n10,Example Motors\n11,Example Software\n"
    )
    source, destination = tmp_path / "dump.log", tmp_path / "market.csv"
    baskets = [f"MD_MARKET_ROW|1|Friday|{pair}|25|0|END" for pair in WORLD_PAIRS]
    share = "MD_MARKET_SHARE|1|Friday|10|52.50|-2.125|END"

    def dump(records):
        source.write_text(
            "\n".join(["MD_MARKET_BEGIN_WORLD", *records, "MD_MARKET_END"])
        )

    dump(baskets + [share])
    assert export_csv(source, destination) == len(baskets) + 1
    with destination.open(encoding="utf-8-sig") as stream:
        assert list(csv.DictReader(stream))[-1]["asset"] == "Example Motors"
    previous = destination.read_bytes()
    for invalid in [
        baskets[:-1] + [share],
        baskets + [share, share],
        baskets + [share.replace("Friday", "Thursday")],
        baskets + [share.replace("|10|", "|9|")],
        baskets + [share, "MD_MARKET_ROW|1|Friday|19|35|1|END"],
    ]:
        dump(invalid)
        with pytest.raises(ValueError):
            export_csv(source, destination)
        assert destination.read_bytes() == previous
