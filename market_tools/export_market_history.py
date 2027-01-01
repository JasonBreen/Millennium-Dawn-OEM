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
    "13": "Frankfurt Stock Exchange basket",
    "15": "Paris Bourse basket",
    "17": "Stock Exchange of Hong Kong basket",
    "19": "Korea Stock Exchange basket",
    "21": "Toronto Stock Exchange basket",
    "23": "Sao Paulo Stock Exchange basket",
    "25": "Shanghai Stock Exchange basket",
    "27": "Taiwan Stock Exchange basket",
    "29": "New York Stock Exchange basket",
}
FIELDS = ("week", "week_ending", "asset", "close_usd", "weekly_return_pct")
ROW = re.compile(
    r"MD_MARKET_(ROW|SHARE)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|END"
)
NUMBER = re.compile(r"[+-]?\d+(?:\.\d+)?")


def archive_rows(source: Path) -> list[tuple[int, str, str, str, str]]:
    """Read a complete snapshot. Reject partial weeks before replacing an existing CSV."""
    rows = []
    assets = ASSETS
    companies = {}
    final_basket = 3
    last_share = 0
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
                    final_basket = int(max(WORLD_ASSETS, key=int))
                began = True
            elif "MD_MARKET_END" in line:
                if not began or ended:
                    raise ValueError("Unexpected market snapshot end marker.")
                ended = True
            elif "MD_MARKET_ROW|" in line or "MD_MARKET_SHARE|" in line:
                match = ROW.search(line)
                if not began or ended or not match:
                    raise ValueError(
                        "Malformed market record. Export again from the market terminal."
                    )
                kind, week_text, date, pair_text, close, change = (
                    field.strip() for field in match.groups()
                )
                week = int(week_text)
                if kind == "SHARE" and not companies:
                    with (
                        Path(__file__)
                        .with_name("companies.csv")
                        .open(encoding="utf-8", newline="") as catalog
                    ):
                        companies = {
                            r["asset_id"]: r["name"]
                            for r in csv.DictReader(catalog)
                            if r["asset_id"] != "2"
                        }
                names = companies if kind == "SHARE" else assets
                if (
                    pair_text not in names
                    or not date
                    or not all(NUMBER.fullmatch(n) for n in (close, change))
                ):
                    raise ValueError(f"Invalid market record in week {week}.")
                pair = int(pair_text)
                if kind == "SHARE":
                    if (
                        assets is not WORLD_ASSETS
                        or week != last_week
                        or date != last_date
                        or last_pair < final_basket
                        or pair <= last_share
                    ):
                        raise ValueError(
                            f"Unexpected held share or date in week {week}."
                        )
                    last_share = pair
                elif pair == 1:
                    last_share = 0
                    # The game keeps the last eight weeks, so the first may be any week.
                    if week < 1 or (
                        last_week
                        and (week != last_week + 1 or last_pair < final_basket)
                    ):
                        raise ValueError(
                            f"Missing or duplicate market records before week {week}."
                        )
                elif (
                    last_share
                    or week != last_week
                    or date != last_date
                    or pair != last_pair + 2
                ):
                    raise ValueError(f"Unexpected asset or date in week {week}.")
                if Decimal(close) <= 0:
                    raise ValueError(f"Invalid closing quote in week {week}.")
                rows.append((week, date, names[pair_text], close, change))
                if kind == "ROW":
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
