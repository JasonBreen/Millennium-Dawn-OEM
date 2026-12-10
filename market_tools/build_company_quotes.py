"""Compile bundled company sessions into the historical trading calendar."""

import csv
from collections import defaultdict
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
START = date(2000, 1, 3)
END = date(2000, 2, 29)
VENUES = {"BSE": 0, "NSE": 1, "Nasdaq": 3, "London": 4, "Tokyo": 5}


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def catalogue():
    companies = read_rows("companies.csv")
    assets = [int(c["asset_id"]) for c in companies]
    if assets != [2, *range(6, len(companies) + 5)]:
        raise ValueError(
            "Company asset IDs must follow the existing basket and Infosys slots"
        )
    return companies


def listings(companies):
    rows = [(0, 0), (1, 1), (2, 0), (2, 1), (3, 3), (4, 4), (5, 5)]
    for company in companies[1:]:
        rows.extend(
            (int(company["asset_id"]), VENUES[v]) for v in company["venues"].split("|")
        )
    return rows


def quote(row, field, venue):
    value = Decimal(row[field])
    rate = Decimal(row["fx_rate"])
    if venue == "London":
        value = value * rate / 100
    elif venue != "Nasdaq":
        value /= rate
    return value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def block(name, items):
    lines = [name + " = {"]
    for item in items:
        lines.extend("\t" + line if line else "" for line in item.splitlines())
    return "\n".join([*lines, "}"])


def branches(name, cases, key):
    return block(
        name,
        [
            block(
                "if" if i == 0 else "else_if",
                [
                    "limit = { check_variable = { " + key + " = " + str(value) + " } }",
                    *body,
                ],
            )
            for i, (value, body) in enumerate(sorted(cases.items()))
        ],
    )


def assignment(array, idx, value):
    return f"set_variable = {{ {array}^{idx} = {value} }}"


def compile_market():
    companies = catalogue()
    all_sessions = defaultdict(dict)
    for row in read_rows("company_sessions.csv"):
        day = date.fromisoformat(row["session"])
        dates = all_sessions[row["symbol"]]
        if (
            day in dates
            or min(Decimal(row[k]) for k in ("open_local", "close_local", "fx_rate"))
            <= 0
        ):
            raise ValueError(f"Invalid observation for {row['symbol']} on {day}")
        dates[day] = row
    opens, closes, changes = (defaultdict(list) for _ in range(3))
    for company in companies:
        asset = int(company["asset_id"])
        venue = company["venues"].split("|")[-1]
        sessions = all_sessions[company["symbol"]]
        baseline = sessions[max(d for d in sessions if d < START)]
        prior = Decimal(baseline["close_local"])
        for week in range(9):
            monday = START + timedelta(weeks=week)
            friday = monday + timedelta(days=4)
            dates = sorted(d for d in sessions if monday <= d <= min(END, friday))
            if not dates:
                raise ValueError(f"Missing week for {company['name']} on {monday}")
            first, last = dates[0], dates[-1]
            close = Decimal(sessions[last]["close_local"])
            # NSE's January 27 Infosys quotation is on the new two-for-one basis.
            if asset == 2 and monday == date(2000, 1, 24):
                prior /= 2
            gain = ((close / prior - 1) * 100).quantize(
                Decimal(".001"), rounding=ROUND_HALF_UP
            )
            if week < 8:
                changes[week + 1].append(assignment("world_heat_changes", asset, gain))
            if asset != 2:
                if not week and first != monday:
                    opens[0].append(
                        assignment(
                            "global.indian_market_quotes",
                            asset,
                            quote(baseline, "close_local", venue),
                        )
                    )
                opens[(first - START).days].append(
                    assignment(
                        "global.indian_market_quotes",
                        asset,
                        quote(sessions[first], "open_local", venue),
                    )
                )
                day = (friday - START).days if week < 8 else (END - START).days
                book = closes if week < 8 else opens
                book[day].extend(
                    [
                        assignment(
                            "global.indian_market_quotes",
                            asset,
                            quote(sessions[last], "close_local", venue),
                        ),
                        assignment("global.world_market_change", asset, gain),
                    ]
                )
            prior = close
    count = len(companies) + 5
    setup = [
        f"resize_array = {{ array = global.indian_market_quotes size = {count} value = 0 }}",
        f"resize_array = {{ array = global.world_market_change size = {count} value = 0 }}",
        f"resize_array = {{ array = global.world_market_held size = {count} value = 0 }}",
    ]
    for asset, venue in listings(companies):
        setup.extend(
            [
                f"add_to_array = {{ global.world_market_assets = {asset} }}",
                f"add_to_array = {{ global.world_market_venues = {venue} }}",
            ]
        )
    history = [
        f"resize_array = {{ array = world_heat_changes size = {count} value = 0 }}",
        f"resize_array = {{ array = world_heat_colors size = {count} value = 1 }}",
        "world_heat_weekly_returns = yes",
        block(
            "for_each_loop",
            [
                "array = world_heat_changes",
                "value = market_gain",
                "index = market_asset",
                "set_temp_variable = { market_color = 1 }",
                *[
                    block(
                        "if" if i == 0 else "else_if",
                        [
                            "limit = { check_variable = { market_gain "
                            + op
                            + " "
                            + str(limit)
                            + " } }",
                            "set_temp_variable = { market_color = " + str(frame) + " }",
                        ],
                    )
                    for i, (op, limit, frame) in enumerate(
                        [
                            ("<", -8, 2),
                            ("<", -4, 3),
                            ("<", -1.5, 4),
                            ("<", 0, 5),
                            (">", 8, 9),
                            (">", 4, 8),
                            (">", 1.5, 7),
                            (">", 0, 6),
                        ]
                    )
                ],
                assignment("world_heat_colors", "market_asset", "market_color"),
                assignment(
                    "world_heat_changes",
                    "market_asset",
                    "{ value = market_gain multiply = 100 round = yes divide = 100 }",
                ),
            ],
        ),
    ]
    body = [
        block("world_company_setup", setup),
        branches("world_company_open_quotes", opens, "global.world_market_day"),
        branches("world_company_close_quotes", closes, "global.world_market_day"),
        branches("world_heat_weekly_returns", changes, "world_heat_week"),
        block("world_heat_refresh", history),
    ]
    (ROOT / "common/scripted_effects/01_company_market_data.txt").write_text(
        "\n\n".join(body) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    compile_market()
