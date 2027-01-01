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
VENUES = {
    "BSE": 0,
    "NSE": 1,
    "Nasdaq": 3,
    "London": 4,
    "Tokyo": 5,
    "Frankfurt": 6,
    "Paris": 7,
    "Hong Kong": 8,
    "Seoul": 9,
    "Toronto": 10,
    "Sao Paulo": 11,
    "Shanghai": 12,
    "Taipei": 13,
    "New York": 14,
}
# Each exchange basket's asset ID is its venue index, so companies start after the venues.
FIRST_COMPANY = max(VENUES.values()) + 1
# Index 2 is the Infosys closure flag, shared by both Indian listings.
CLOSURES = {**VENUES, "Infosys": 2}
# Currencies quoted as US dollars per unit; the rest are units per US dollar.
USD_PER_LOCAL = {"Frankfurt", "Paris"}
# Local price units per benchmark point for each international basket. London is in pence.
BASKET_UNITS = {
    "Nasdaq": Decimal("0.01"),
    "London": Decimal("1"),
    "Tokyo": Decimal("1"),
    "Frankfurt": Decimal("0.01"),
    "Paris": Decimal("0.01"),
    "Hong Kong": Decimal("0.1"),
    "Seoul": Decimal("100"),
    "Toronto": Decimal("0.01"),
    "Sao Paulo": Decimal("0.01"),
    "Shanghai": Decimal("1"),
    "Taipei": Decimal("1"),
    "New York": Decimal("0.01"),
}
# Sector IDs start at 1, so 0 marks an exchange basket.
SECTORS = [
    "Technology",
    "Communication Services",
    "Consumer Discretionary",
    "Consumer Staples",
    "Energy",
    "Financials",
    "Health Care",
    "Industrials",
    "Materials",
    "Utilities",
]


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def catalogue():
    companies = read_rows("companies.csv")
    assets = [int(c["asset_id"]) for c in companies]
    if assets != [2, *range(FIRST_COMPANY, len(companies) + FIRST_COMPANY - 1)]:
        raise ValueError(
            f"Company asset IDs must be 2 for Infosys, then {FIRST_COMPANY} onward"
        )
    return companies


def listings(companies):
    # Each basket asset shares its venue index. Infosys (2) lists on BSE and NSE.
    rows = [(0, 0), (1, 1), (2, 0), (2, 1)]
    rows.extend((v, v) for v in range(3, FIRST_COMPANY))
    for company in companies[1:]:
        rows.extend(
            (int(company["asset_id"]), VENUES[v]) for v in company["venues"].split("|")
        )
    return rows


def to_usd(value, rate, venue):
    """Converts a local price to US dollars. London prices are in pence."""
    if venue == "London":
        value = value * rate / 100
    elif venue in USD_PER_LOCAL:
        value *= rate
    elif venue != "Nasdaq":
        value /= rate
    return value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def quote(row, field, venue):
    return to_usd(Decimal(row[field]), Decimal(row["fx_rate"]), venue)


def weekly_gain(close, prior):
    return ((close / prior - 1) * 100).quantize(Decimal(".001"), rounding=ROUND_HALF_UP)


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
        fields = [row["close_local"], row["fx_rate"], row["open_local"] or "1"]
        if day in dates or min(Decimal(value) for value in fields) <= 0:
            raise ValueError(f"Invalid observation for {row['symbol']} on {day}")
        dates[day] = row
    opens, closes = defaultdict(list), defaultdict(list)
    stakes = []
    for company in companies:
        asset = int(company["asset_id"])
        venue = company["venues"].split("|")[-1]
        sessions = all_sessions[company["symbol"]]
        baseline = sessions[max(d for d in sessions if d < START)]
        if company["state_stake"]:
            stakes.append(
                assignment(
                    "global.world_market_state_stake", asset, company["state_stake"]
                )
            )
        # Market cap in millions of US dollars per dollar of quote, from the 1999 close.
        per_quote = Decimal(company["cap_usd_millions"]) / quote(
            baseline, "close_local", venue
        )
        stakes.append(
            assignment(
                "global.world_market_cap_per_quote",
                asset,
                per_quote.quantize(Decimal(".001"), rounding=ROUND_HALF_UP),
            )
        )
        prior = Decimal(baseline["close_local"])
        for week in range(9):
            monday = START + timedelta(weeks=week)
            friday = monday + timedelta(days=4)
            dates = sorted(d for d in sessions if monday <= d <= min(END, friday))
            # A session with no sourced open shows the prior close until the next open.
            opened = [d for d in dates if sessions[d]["open_local"]]
            if not opened:
                raise ValueError(f"Missing week for {company['name']} on {monday}")
            first, last = opened[0], dates[-1]
            close = Decimal(sessions[last]["close_local"])
            # NSE's January 27 Infosys quotation is on the new two-for-one basis.
            if asset == 2 and monday == date(2000, 1, 24):
                prior /= 2
            gain = weekly_gain(close, prior)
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
    count = len(companies) + FIRST_COMPANY - 1
    setup = [
        f"resize_array = {{ array = global.indian_market_quotes size = {count} value = 0 }}",
        f"resize_array = {{ array = global.world_market_change size = {count} value = 0 }}",
        f"resize_array = {{ array = global.world_market_asset_venue size = {count} value = 0 }}",
        f"resize_array = {{ array = global.world_market_asset_sector size = {count} value = 0 }}",
        f"resize_array = {{ array = global.world_market_state_stake size = {count} value = 0 }}",
        f"resize_array = {{ array = global.world_market_cap_per_quote size = {count} value = 0 }}",
    ]
    home = {}
    for asset, venue in listings(companies):
        home[asset] = venue
        setup.extend(
            [
                f"add_to_array = {{ global.world_market_assets = {asset} }}",
                f"add_to_array = {{ global.world_market_venues = {venue} }}",
            ]
        )
    setup.extend(
        assignment("global.world_market_asset_venue", asset, venue)
        for asset, venue in sorted(home.items())
        if venue
    )
    setup.extend(
        assignment(
            "global.world_market_asset_sector",
            company["asset_id"],
            SECTORS.index(company["sector"]) + 1,
        )
        for company in companies
    )
    setup.extend(stakes)
    body = [
        block("world_company_setup", setup),
        branches("world_company_open_quotes", opens, "global.world_market_day"),
        branches("world_company_close_quotes", closes, "global.world_market_day"),
    ]
    (ROOT / "common/scripted_effects/01_company_market_data.txt").write_text(
        "\n\n".join(body) + "\n", encoding="utf8", newline="\n"
    )


def holidays():
    closed = defaultdict(set)
    for row in read_rows("exchange_holidays.csv"):
        closed[CLOSURES[row["venue"]]].add(date.fromisoformat(row["date"]))
    return closed


def compile_baskets():
    """Writes the international basket quotes and every venue's holiday closures.

    A venue closed on Monday stays closed until its first session of the week.
    A midweek closure lasts until the day after it. A week with no session keeps the
    last quote and archives no change. The February 29 close publishes at the first
    March tick, because HOI4 has no leap day.
    """
    closed = holidays()
    rows = defaultdict(dict)
    for row in read_rows("international_baskets.csv"):
        day = date.fromisoformat(row["local_trading_date"])
        rows[row["venue"]][(row["observation"], day)] = row
    opens, closes = defaultdict(list), defaultdict(list)
    leap_changes, leap_quotes = [], []

    def usd(venue, row):
        value = to_usd(
            Decimal(row["index_points"]) * BASKET_UNITS[venue],
            Decimal(row["fx_rate"]),
            venue,
        )
        if row["basket_usd"] and Decimal(row["basket_usd"]) != value:
            raise ValueError(f"{venue} {row['local_trading_date']} quote is {value}")
        return value

    def set_closed(day, venue, flag):
        opens[(day - START).days].append(
            assignment("global.world_market_closed", venue, flag)
        )

    for venue, idx in sorted(CLOSURES.items(), key=lambda item: item[1]):
        series = rows.get(venue)
        leading = set()
        if series:
            ((baseline_day, baseline),) = [
                (d, r) for (kind, d), r in series.items() if kind == "baseline"
            ]
            prior = Decimal(baseline["index_points"])
            for week in range(9):
                monday = START + timedelta(weeks=week)
                last = min(END, monday + timedelta(days=4))
                days = [
                    monday + timedelta(days=n) for n in range((last - monday).days + 1)
                ]
                if all(d in closed[idx] for d in days):
                    closes[(monday - START).days + 4].append(
                        assignment("global.world_market_change", idx, 0)
                    )
                    continue
                first = next(d for d in days if d not in closed[idx])
                open_row = series[("open", first)]
                book = opens[(monday - START).days]
                if first != monday:
                    if not week:
                        book.append(
                            assignment(
                                "global.indian_market_quotes", idx, usd(venue, baseline)
                            )
                        )
                    book.append(assignment("global.world_market_closed", idx, 1))
                    leading.update(d for d in days if d < first)
                    book = opens[(first - START).days]
                book.append(
                    assignment("global.indian_market_quotes", idx, usd(venue, open_row))
                )
                if first != monday:
                    book.append(assignment("global.world_market_closed", idx, 0))
                close_day = max(d for d in days if d not in closed[idx])
                close_row = series[("close", close_day)]
                close = Decimal(close_row["index_points"])
                quote_line = assignment(
                    "global.indian_market_quotes", idx, usd(venue, close_row)
                )
                gain_line = assignment(
                    "global.world_market_change", idx, weekly_gain(close, prior)
                )
                if week < 8:
                    closes[(monday - START).days + 4].extend([quote_line, gain_line])
                else:
                    leap_quotes.append(quote_line)
                    leap_changes.append(gain_line)
                prior = close
        for day in sorted(closed[idx] - leading):
            if day - timedelta(days=1) not in closed[idx]:
                set_closed(day, idx, 1)
            if day + timedelta(days=1) not in closed[idx]:
                set_closed(day + timedelta(days=1), idx, 0)
    opens[(END - START).days].extend(leap_changes + leap_quotes)

    def dated(cases):
        return {
            day: [
                "# "
                + (START + timedelta(days=day + (day >= 57))).strftime("%B %d, %Y"),
                *lines,
            ]
            for day, lines in cases.items()
        }

    body = [
        branches("world_market_open_quotes", dated(opens), "global.world_market_day"),
        branches("world_market_close_quotes", dated(closes), "global.world_market_day"),
    ]
    (ROOT / "common/scripted_effects/01_world_market_quotes.txt").write_text(
        "\n\n".join(body) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    compile_market()
    compile_baskets()
