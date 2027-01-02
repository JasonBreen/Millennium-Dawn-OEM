"""Compile startups.csv into the venture funds' company picker, names and tokens."""

import re
from collections import defaultdict
from datetime import date

from build_company_quotes import ROOT, block, read_rows

LINES = [
    "automation",
    "software",
    "machinery",
    "internet",
    "biotech",
    "clean_energy",
    "defense",
]
# Four invented companies per line, used once a country has no real startup left to fund.
FICTIONAL = {
    "automation": [
        "Bracken Automation",
        "Larkfield Robotics",
        "Thornwick Controls",
        "Haldenmere Motion",
    ],
    "software": [
        "Merebridge Systems",
        "Quillmoor Software",
        "Fenwater Data",
        "Ashcombe Ledger",
    ],
    "machinery": [
        "Coldford Machinery",
        "Ironvale Tooling",
        "Strandmoor Turbines",
        "Castlemill Presses",
    ],
    "internet": [
        "Lanternwick Online",
        "Tradewold",
        "Parlorgate Networks",
        "Postbridge",
    ],
    "biotech": [
        "Corvane Biosciences",
        "Mirrorleaf Genomics",
        "Ellerbeck Vaccines",
        "Wexmoor Therapeutics",
    ],
    "clean_energy": [
        "Sunharrow Power",
        "Tidewright Energy",
        "Galefold Wind",
        "Embercell Storage",
    ],
    "defense": [
        "Falconmoor Systems",
        "Redoubt Sensors",
        "Stonewatch Autonomy",
        "Greyharbor Optics",
    ],
}
PER_LINE = 4
CAMPAIGN_START = 2000
TOKENS = ROOT / "common/synchronized_dynamic_tokens/MD_tokens.txt"
TOKEN_NOTE = "# Venture startups, written by market_tools/build_startups.py"
TOKEN = re.compile(r"[a-z0-9_]+")
# How a real company left private hands. Invented companies are 0.
KINDS = {"listed": 1, "acquired": 2, "bankrupt": 3, "private": 4}


def load():
    """Return (token, name) for every company, plus the real ones with their IDs."""
    names = [
        (f"venture_firm_{line}_{i}", f"{name} (fictional)")
        for line in LINES
        for i, name in enumerate(FICTIONAL[line])
    ]
    if len(names) != PER_LINE * len(LINES):
        raise ValueError(f"Each line needs {PER_LINE} fictional companies")
    real = []
    for row in read_rows("startups.csv"):
        until = date.fromisoformat(row["until"]) if row["until"] else None
        if not TOKEN.fullmatch(row["key"]) or not row["source"]:
            raise ValueError(f"Invalid startup row: {row['name']}")
        if row["until_kind"] not in KINDS or (row["until_kind"] == "private") == bool(until):
            raise ValueError(f"{row['name']} needs an end date, or none if still private")
        if until and until.year <= int(row["founded"]):
            raise ValueError(f"{row['name']} left private hands before it could be funded")
        real.append((len(names), row, until))
        names.append((f"venture_firm_{row['key']}", row["name"]))
    tokens = [token for token, _ in names]
    if len(set(tokens)) != len(tokens):
        raise ValueError("Startup keys must be unique")
    return names, real


def script_date(day):
    return f"{day.year}.{day.month}.{day.day}"


def candidate(company, row, until):
    checks = [f"check_variable = {{ venture_c = {LINES.index(row['line'])} }}"]
    founded = int(row["founded"])
    if founded >= CAMPAIGN_START:
        checks.append(f"date > {founded}.12.31")
    if until:
        checks.append(f"date < {script_date(until)}")
    checks.append(f"NOT = {{ is_in_array = {{ venture_used = {company} }} }}")
    return block(
        "if",
        [
            block("limit", checks),
            f"add_to_temp_array = {{ venture_options = {company} }}",
        ],
    )


def picker(real):
    by_country = defaultdict(list)
    for company, row, until in real:
        by_country[row["country"]].append(candidate(company, row, until))
    countries = [
        block(
            "if" if i == 0 else "else_if",
            [f"limit = {{ original_tag = {tag} }}", *by_country[tag]],
        )
        for i, tag in enumerate(sorted(by_country))
    ]
    choose = [
        block(
            "if",
            [
                "limit = { check_variable = { venture_options^num > 0 } }",
                "set_temp_variable_to_random = { var = venture_roll min = 0 max = venture_options^num integer = yes }",
                "set_temp_variable = { venture_pick = venture_options^venture_roll }",
            ],
        ),
        block(
            "else",
            [
                "set_temp_variable = { venture_pick = { value = venture_cohort^venture_c mod = "
                f"{PER_LINE} add = {{ value = venture_c multiply = {PER_LINE} }} }} }}"
            ],
        ),
    ]
    return block(
        "venture_pick_startup",
        ["clear_temp_array = venture_options", *countries, *choose],
    )


def write_tokens(tokens):
    text = TOKENS.read_text(encoding="utf-8")
    head, _, tail = text.partition("\n" + TOKEN_NOTE)
    # Other systems also append synchronized names. Preserve their relative IDs.
    current = set(tokens)
    retained = [
        line
        for line in tail.splitlines()
        if line and (not line.startswith("venture_firm_") or line in current)
    ]
    known = set(retained)
    retained.extend(token for token in tokens if token not in known)
    TOKENS.write_text(
        "\n".join([head.rstrip("\n"), TOKEN_NOTE, *retained]) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def build():
    names, real = load()
    kinds = [0] * len(names)
    for company, row, _ in real:
        kinds[company] = KINDS[row["until_kind"]]
    load_firms = block(
        "venture_load_firms",
        [
            f"add_to_array = {{ global.venture_firms = token:{token} }}"
            for token, _ in names
        ]
        + [f"add_to_array = {{ global.venture_firm_kind = {kind} }}" for kind in kinds],
    )
    header = "\n".join(
        [
            "# Written by market_tools/build_startups.py from startups.csv.",
            "",
            "# Effect: venture_pick_startup",
            "# Purpose: Picks a private company from the scoped country's own history, or an invented one.",
            "# Parameters:",
            "# - venture_c (set by venture_review_portfolio): company slot from 0 to 6.",
            "# Output: venture_pick is the company's index in global.venture_firms.",
        ]
    )
    (ROOT / "common/scripted_effects/01_venture_startups.txt").write_text(
        f"{header}\n{picker(real)}\n\n{load_firms}\n", encoding="utf-8", newline="\n"
    )
    entries = [f' {token}: "{name}"' for token, name in names]
    (ROOT / "localisation/english/MD_venture_startups_l_english.yml").write_text(
        "\n".join(["l_english:", *entries]) + "\n", encoding="utf-8-sig", newline="\n"
    )
    write_tokens([token for token, _ in names])


if __name__ == "__main__":
    build()
