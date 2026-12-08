"""Convert the file written by the market terminal's Export history button to CSV."""

import argparse
import csv
import os
import re
import tempfile
from decimal import Decimal
from pathlib import Path

ASSETS = {
    "1": "Stock Exchange, Mumbai basket",
    "3": "National Stock Exchange of India basket",
    "5": "Infosys ordinary shares",
}
WORLD_ASSETS = {
    "1": ASSETS["1"],
    "3": ASSETS["3"],
    "5": "Nasdaq basket",
    "7": "London Stock Exchange basket",
    "9": "Tokyo Stock Exchange basket",
    "11": ASSETS["5"],
}
FIELDS = ("week", "week_ending", "asset", "close_usd", "weekly_return_pct")
ROW = re.compile(r"MD_MARKET_ROW\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|END")
NUMBER = re.compile(r"[+-]?\d+(?:\.\d+)?")


def archive_rows(source: Path) -> list[tuple[int, str, str, str, str]]:
    """Read a complete snapshot. Reject partial weeks before replacing an existing CSV."""
    rows = []
    assets = ASSETS
    final_basket = 3
    began = ended = False
    last_week = last_pair = 0
    last_date = ""
    with source.open(encoding="utf-8-sig") as stream:
        for line in stream:
            if "MD_MARKET_BEGIN" in line:
                if began:
                    raise ValueError(
                        "Multiple snapshots in the export. Export again from the desired save."
                    )
                if "MD_MARKET_BEGIN_WORLD" in line:
                    assets = WORLD_ASSETS
                    final_basket = 9
                began = True
            elif "MD_MARKET_END" in line:
                ended = True
                break
            elif "MD_MARKET_ROW|" in line:
                match = ROW.search(line)
                if not began or not match:
                    raise ValueError(
                        "Malformed market record. Export again from the market terminal."
                    )
                week_text, date, pair_text, close, change = (
                    field.strip() for field in match.groups()
                )
                week = int(week_text)
                if (
                    pair_text not in assets
                    or not date
                    or not all(NUMBER.fullmatch(n) for n in (close, change))
                ):
                    raise ValueError(f"Invalid market record in week {week}.")
                pair = int(pair_text)
                if pair == 1:
                    if week != last_week + 1 or (
                        last_week and last_pair < final_basket
                    ):
                        raise ValueError(
                            f"Missing or duplicate market records before week {week}."
                        )
                elif week != last_week or date != last_date or pair != last_pair + 2:
                    raise ValueError(f"Unexpected asset or date in week {week}.")
                if Decimal(close) <= 0:
                    raise ValueError(f"Invalid closing quote in week {week}.")
                rows.append((week, date, assets[pair_text], close, change))
                last_week, last_pair, last_date = week, pair, date
    if not (began and ended and rows and last_pair >= final_basket):
        raise ValueError(
            "Incomplete weekly archive. Export again after the weekend archive is available."
        )
    return rows


def export_csv(source: Path, destination: Path) -> int:
    """Write one row per archived asset and preserve the previous file on failure."""
    if source.resolve() == destination.resolve():
        raise ValueError("Choose a CSV path different from the game export.")
    rows = archive_rows(source)
    stream = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8-sig", newline="", dir=destination.parent, delete=False
    )
    temporary = Path(stream.name)
    try:
        with stream:
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            writer.writerows(rows)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="HOI4's md_indian_market export file")
    parser.add_argument(
        "destination",
        type=Path,
        nargs="?",
        help="CSV path (default: beside the source)",
    )
    args = parser.parse_args()
    destination = args.destination or args.source.with_suffix(".csv")
    try:
        count = export_csv(args.source, destination)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(f"Exported {count} weekly asset records to {destination}")


if __name__ == "__main__":
    main()
