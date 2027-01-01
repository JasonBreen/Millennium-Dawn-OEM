"""Lay out sector and company rectangles using the catalogue's dated market caps."""

from collections import defaultdict
from datetime import date

from build_company_quotes import ROOT, VENUES, block, catalogue, listings
from PIL import Image, ImageDraw

ART = ROOT / "gfx/interface/world_market/heatmap"
COLORS = [
    "#405159",
    "#912f40",
    "#73303c",
    "#55313c",
    "#43313a",
    "#24483c",
    "#22583f",
    "#217245",
    "#29894d",
]
VIEWS = (
    "Global",
    "Nasdaq",
    "New York",
    "London",
    "Frankfurt",
    "Paris",
    "Tokyo",
    "Hong Kong",
    "Seoul",
    "BSE",
    "NSE",
)
# Exchange baskets share the asset index space with companies.
BASKETS = {
    0: ("SENSEX", "Mumbai basket"),
    1: ("NIFTY", "NSE basket"),
    3: ("NASDAQ", "Nasdaq basket"),
    4: ("FTSE 100", "London basket"),
    5: ("NIKKEI 225", "Tokyo basket"),
    6: ("DAX", "Frankfurt basket"),
    7: ("CAC 40", "Paris basket"),
    8: ("HANG SENG", "Hong Kong basket"),
    9: ("KOSPI", "Seoul basket"),
    10: ("TSE 300", "Toronto basket"),
    11: ("IBOVESPA", "Sao Paulo basket"),
    12: ("SSE COMP", "Shanghai basket"),
    13: ("TAIEX", "Taipei basket"),
    14: ("DOW JONES", "New York basket"),
}
# Status bar lamps in wire order: venue index and label.
LAMPS = (
    (3, "NDQ"),
    (14, "NYS"),
    (4, "LSE"),
    (6, "FWB"),
    (7, "PAR"),
    (5, "TSE"),
    (8, "HKG"),
    (9, "KSE"),
    (0, "BSE"),
    (1, "NSE"),
)
WIDTH, HEIGHT = 1080, 622
MAP = (15, 116, 770, 408)
GFX = {}
LOC = {}
EFFECTS = {}
TRIGGERS = {}
FRAMES = {}


# Glyph advances from the game fonts used for company labels and sector headings.
FONT_ADVANCES = {
    "hoi_36header": [
        (16, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 +-&.%")
    ],
    "hoi_26header": [
        (5, " ."),
        (6, "ijlI-"),
        (8, "frt"),
        (9, "cs"),
        (10, "yzJ"),
        (11, "aekvxFLS0123456789+"),
        (12, "bdghnopquEPTZ"),
        (13, "BCKRXY"),
        (14, "AGHUV&"),
        (15, "DN"),
        (16, "wOQ"),
        (17, "m"),
        (18, "M%"),
        (19, "W"),
    ],
    "hoi_18mbs": [
        (3, " "),
        (4, "ijlI"),
        (5, "."),
        (6, "fr-"),
        (7, "cstvyzJ"),
        (8, "abdeghknpquxEFLSTY0123456789+"),
        (9, "oABCPRVXZ"),
        (10, "DGHKNU&"),
        (11, "wOQ"),
        (12, "m"),
        (13, "MW%"),
    ],
    "hoi_16mbs": [
        (3, " ."),
        (4, "ijlI-"),
        (5, "fr"),
        (6, "cstz"),
        (7, "abdeghknopquvxEFJLSZ0123456789+"),
        (8, "yBCKPRTXY"),
        (9, "ADGHNUV&"),
        (10, "wOQ"),
        (11, "mM%"),
        (12, "W"),
    ],
}


def label_width(label, font):
    return sum(
        advance
        for letter in label
        for advance, glyphs in FONT_ADVANCES[font]
        if letter in glyphs
    )


def split_rectangles(entries, rect):
    """Partition along the longest side near half weight. Round only pixel boundaries."""
    x, y, w, h = rect
    if len(entries) == 1:
        return {entries[0][0]: rect}
    total = sum(value for _, value in entries)
    cumulative = 0
    candidates = []
    for i, (_, value) in enumerate(entries[:-1], 1):
        cumulative += value
        candidates.append((abs(total - 2 * cumulative), i, cumulative))
    _, boundary, weight = min(candidates)
    horizontal = w >= h
    length = w if horizontal else h
    cut = min(length - 1, max(1, round(length * weight / total)))
    left, right = (
        ((x, y, cut, h), (x + cut, y, w - cut, h))
        if horizontal
        else ((x, y, w, cut), (x, y + cut, w, h - cut))
    )
    return {
        **split_rectangles(entries[:boundary], left),
        **split_rectangles(entries[boundary:], right),
    }


def ranked(weights):
    return sorted(weights.items(), key=lambda item: (-item[1], item[0]))


def key(name, value):
    LOC[name] = value
    return name


def node(kind, name, contents):
    return block(kind, [f'name = "{name}"', *contents])


def pos(x, y):
    return f"position = {{ x = {x} y = {y} }}"


def size(w, h):
    return f"size = {{ width = {w} height = {h} }}"


def text(name, x, y, w, label, font="hoi_16mbs", align="left", h=22):
    return node(
        "instantTextBoxType",
        name,
        [
            pos(x, y),
            f'font = "{font}"',
            f'text = "{label}"',
            f"maxWidth = {w}",
            f"maxHeight = {h}",
            f"format = {align}",
            "fixedsize = yes",
            "alwaystransparent = yes",
        ],
    )


def button(name, x, y, sprite, label=None, tip=None, scale=1):
    props = [pos(x, y), f'quadTextureSprite = "GFX_{sprite}"']
    if scale != 1:
        props.append(f"scale = {scale}")
    if label:
        font = "md_wire_16" if sprite.startswith("wire_") else "hoi_16mbs"
        props += [f'buttonFont = "{font}"', f'buttonText = "{label}"']
    if tip:
        props += [f'pdx_tooltip = "{tip}"']
    return node("buttonType", name, [*props, "clicksound = click_default"])


def register(name, image, frames=1, clickable=False):
    image.convert("RGBA").save(ART / (name + ".dds"), pixel_format="DXT1")
    fields = [
        f'name = "GFX_company_{name}"',
        f'texturefile = "gfx/interface/world_market/heatmap/{name}.dds"',
    ]
    if frames > 1:
        fields.append(f"noOfFrames = {frames}")
    if clickable:
        fields.append('effectFile = "gfx/FX/buttonstate_nodowneffect.lua"')
    GFX[name] = block("spriteType", fields)


def tile_texture(w, h):
    name = f"tile_{w}x{h}"
    if name not in GFX:
        # Each frame is a single flat color. Keep rectangle geometry native and clickable.
        img = Image.new("RGB", (w * len(COLORS), h))
        d = ImageDraw.Draw(img)
        for i, c in enumerate(COLORS):
            d.rectangle((i * w, 0, (i + 1) * w - 1, h - 1), fill=c)
        register(name, img, len(COLORS), True)
    return "company_" + name


def desk_textures():
    register("tape_180x98", Image.new("RGB", (180, 98), COLORS[0]), clickable=True)
    cell = Image.new("RGB", (18 * len(COLORS), 18))
    d = ImageDraw.Draw(cell)
    for i, c in enumerate(COLORS):
        d.rectangle((i * 18, 0, i * 18 + 17, 17), fill=c)
    register("cell_18x18", cell, len(COLORS))


def panel(name, x, y, width, height, skin):
    return node(
        "containerWindowType",
        name,
        [
            pos(x, y),
            size(width, height),
            block(
                "background",
                ['name = "background"', f'quadTextureSprite = "GFX_{skin}"'],
            ),
        ],
    )


def icon(name, x, y, sprite):
    return node(
        "iconType",
        name,
        [pos(x, y), f'spriteType = "GFX_{sprite}"', "alwaystransparent = yes"],
    )


def legend():
    image = Image.new("RGB", (9 * 66, 23))
    draw = ImageDraw.Draw(image)
    for i, color in enumerate([*COLORS[1:5], COLORS[0], *COLORS[5:]]):
        draw.rectangle((66 * i, 0, 66 * (i + 1) - 2, 22), fill=color)
    register("legend", image)


def action(name, code):
    EFFECTS[name + "_click"] = code


def view_panel(index, view, companies, listing_ids):
    eligible = [
        c for c in companies if view == "Global" or view in c["venues"].split("|")
    ]
    groups = defaultdict(dict)
    by_id = {int(c["asset_id"]): c for c in eligible}
    for asset, c in by_id.items():
        groups[c["sector"]][asset] = int(c["cap_usd_millions"])
    areas = split_rectangles(
        ranked({s: sum(w.values()) for s, w in groups.items()}), MAP
    )
    panel = []
    selected = f"check_variable = {{ world_heat_filter = {index} }}"
    for sector, (x, y, w, h) in areas.items():
        caption = 18 if w >= 64 and h >= 46 else 0
        if caption:
            short = {
                "Consumer Discretionary": "Cons. discretionary",
                "Consumer Staples": "Cons. staples",
                "Communication Services": "Communication",
            }.get(sector, sector)
            if w < 145:
                short = {
                    "Cons. discretionary": "Consumer",
                    "Communication": "Telecom",
                    "Industrials": "Industry",
                    "Health Care": "Health",
                }.get(short, short)
            for candidate in (
                short,
                {
                    "Financials": "Finance",
                    "Technology": "Tech",
                    "Cons. staples": "Staples",
                    "Materials": "Matls.",
                    "Industrials": "Ind.",
                    "Utilities": "Util.",
                }.get(short),
            ):
                if candidate and label_width(candidate, "hoi_16mbs") <= w - 10:
                    short = candidate
                    break
            else:
                caption = 0
        if caption:
            sid = sector.replace(" ", "_").lower()
            heading = f"sector_{index}_{sid}"
            TRIGGERS[heading + "_visible"] = selected
            panel.append(
                text(
                    heading,
                    x + 4,
                    y,
                    w - 5,
                    key(
                        "heat_sector_"
                        + short.lower().replace(".", "").replace(" ", "_"),
                        short,
                    ),
                    "md_wire_16",
                    h=18,
                )
            )
        boxes = split_rectangles(
            ranked(groups[sector]), (x, y + caption, w, h - caption)
        )
        for asset, (bx, by, bw, bh) in boxes.items():
            c = by_id[asset]
            tw = max(1, bw - 2)
            th = max(1, bh - 2)
            name = f"heat_{index}_asset_{asset}"
            symbol = c["symbol"]
            venue = view if view != "Global" else c["venues"].split("|")[-1]
            listing = listing_ids.index((asset, VENUES[venue]))
            panel.append(
                button(
                    name, bx + 1, by + 1, tile_texture(tw, th), tip=f"heat_tip_{asset}"
                )
            )
            action(
                name,
                f"set_variable = {{ indian_market_listing = {listing} }}\nworld_heat_select = yes",
            )
            TRIGGERS[name + "_visible"] = selected
            FRAMES[name] = f"world_heat_colors^{asset}"
            # Zoomed venue views retain the labels that cannot fit in a global tile.
            label = symbol
            if tw >= 185 and th >= 105 and c["symbol"].isdigit():
                label = c["name"].split(" ")[0]
            choices = [
                ("hoi_36header", 40),
                ("hoi_26header", 32),
                ("hoi_18mbs", 21),
                ("hoi_16mbs", 18),
            ]
            for header, height in choices:
                if th >= height + 5 and label_width(label, header) <= tw - 10:
                    break
            else:
                continue
            ret_font = "hoi_18mbs" if tw >= 115 else "hoi_16mbs"
            has_return = (
                th >= height + 26 and tw >= label_width("+100.00%", ret_font) + 8
            )
            top = by + max(2, (th - height - (21 if has_return else 0)) // 2)
            TRIGGERS[name + "_symbol_visible"] = selected
            panel.append(
                text(
                    name + "_symbol",
                    bx + 2,
                    top,
                    bw - 4,
                    key(
                        "heat_tile_" + str(asset) + "_" + str(label != symbol).lower(),
                        label,
                    ),
                    header,
                    "center",
                    height,
                )
            )
            if has_return:
                field = name + "_change"
                panel.append(
                    text(
                        field,
                        bx + 2,
                        top + height,
                        bw - 4,
                        key(
                            "heat_gain_" + str(asset),
                            "[?world_heat_changes^" + str(asset) + "|=W.2]%",
                        ),
                        ret_font,
                        "center",
                    )
                )
                TRIGGERS[field + "_visible"] = (
                    selected + "\ncheck_variable = { world_heat_week > 0 }"
                )
    first = max(eligible, key=lambda c: int(c["cap_usd_millions"]))
    venue = view if view != "Global" else first["venues"].split("|")[-1]
    action(
        "heat_filter_" + str(index),
        f"set_variable = {{ world_heat_filter = {index} }}\nset_variable = {{ indian_market_listing = {listing_ids.index((int(first['asset_id']), VENUES[venue]))} }}\nworld_heat_select = yes",
    )
    return panel


def status_bar(y, width):
    """Sunken status cells: clock, session, venue lamps and the account."""
    lamps_w = len(LAMPS) * 46 + 6
    cells = [
        ("status_clock", 4, 134, "wire_status_date"),
        ("status_session", 140, 240, "wire_status_session"),
        ("status_lamps", 382, lamps_w, None),
        ("status_account", 384 + lamps_w, width - 388 - lamps_w, "wire_status_account"),
    ]
    items = []
    for name, x, w, label in cells:
        items.append(panel(name + "_cell", x, y, w, 22, "wire_status"))
        if label:
            align = "right" if name == "status_account" else "left"
            items.append(
                text(name, x + 6, y + 2, w - 12, label, "md_wire_16", align, 18)
            )
    for i, (venue, _) in enumerate(LAMPS):
        lamp = f"status_lamp_{venue}"
        items.append(icon(lamp, 388 + i * 46, y + 4, "wire_lamp"))
        FRAMES[lamp] = f"global.world_wire_lamp^{venue}"
        items.append(
            text(
                lamp + "_label",
                403 + i * 46,
                y + 2,
                30,
                f"wire_lamp_{venue}",
                "md_wire_16",
                h=18,
            )
        )
    return items


def defined(name, var, values):
    parts = []
    for idx, loc in values[1:]:
        parts.append(
            block(
                "text",
                [
                    f"trigger = {{ check_variable = {{ {var} = {idx} }} }}",
                    "localization_key = " + loc,
                ],
            )
        )
    parts.append(block("text", ["localization_key = " + values[0][1]]))
    return block("defined_text", ["name = " + name, *parts])


def build():
    ART.mkdir(parents=True, exist_ok=True)
    companies = catalogue()
    listing_ids = listings(companies)
    legend()
    desk_textures()
    board = [
        block(
            "background",
            [
                'name = "heat_background"',
                'quadTextureSprite = "GFX_wire_window"',
            ],
        )
    ]

    board.extend(
        [
            icon("title_bar", 3, 3, "wire_title_1074"),
            panel("map_frame", 10, 89, 781, 444, "wire_sunken"),
            panel("ticket_frame", 794, 89, 275, 444, "wire_groupbox"),
            panel("ticket_identity", 801, 96, 260, 101, "wire_sunken"),
            icon("return_scale", 18, 548, "company_legend"),
        ]
    )

    def line(name, x, y, w, val, font="md_wire_16", align="left", h=22):
        board.append(text(name, x, y, w, key(name, val), font, align, h))

    line(
        "heat_title",
        10,
        5,
        600,
        "MD Markets Wire   -   Equity heatmap",
        "hoi_16mbs",
        h=18,
    )
    board.append(
        button(
            "heat_desk",
            942,
            30,
            "wire_button_130x24",
            key("heat_desk", "Exchange desk"),
        )
    )
    board.append(button("heat_close", 1053, 6, "wire_close"))
    line(
        "heat_account",
        12,
        61,
        400,
        "Treasury   §Y$$[?treasury|.3] bn§!",
    )
    action(
        "heat_close",
        "clr_country_flag = world_market_terminal_open\nclr_country_flag = world_heat_open",
    )
    action("heat_desk", "clr_country_flag = world_heat_open")
    for idx, view in enumerate(VIEWS):
        board.append(
            button(
                "heat_filter_" + str(idx),
                8 + idx * 82,
                30,
                "wire_button_78x24",
                key("heat_region_" + str(idx), view),
            )
        )
    line(
        "heat_portfolio",
        560,
        61,
        510,
        "Portfolio §Y$$[?world_market_portfolio_m|.1] M§!   P/L [?world_market_portfolio_pnl_m|+.1]",
        align="right",
    )
    line(
        "heat_universe",
        21,
        96,
        390,
        "§Y[GetWorldHeatUniverse]§!   by sector, area from December 1999 caps",
    )
    line("heat_asof", 372, 96, 405, "[GetWorldHeatAsOf]", align="right")
    for idx, view in enumerate(VIEWS):
        board.extend(view_panel(idx, view, companies, listing_ids))
    line("heat_ticket", 811, 104, 150, "§YCompany order§!")
    board.append(
        button(
            "heat_quote_page",
            966,
            101,
            "wire_button_90x24",
            key("heat_quote_page", "Quote page"),
        )
    )
    action(
        "heat_quote_page",
        "set_variable = { world_wire_tab = 1 }\nclr_country_flag = world_heat_open",
    )
    line("heat_ticker", 811, 132, 238, "[GetWorldHeatSymbol]", "md_wire_24", h=29)
    line("heat_name", 812, 161, 242, "[GetWorldHeatName]", h=34)
    line("heat_venue", 812, 204, 242, "[GetWorldHeatVenue]   /   [GetWorldHeatSector]")
    line(
        "heat_cap", 812, 232, 241, "Cap   §Y[GetWorldHeatCap]§!   [GetWorldHeatCapDate]"
    )
    line(
        "heat_holding",
        812,
        254,
        241,
        "Holding   §Y$$[?world_market_value_m^world_heat_asset|.1] M§!   [?indian_market_positions^world_heat_asset|.3]k sh",
    )
    line(
        "heat_two_values",
        812,
        279,
        243,
        "Week   [GetWorldHeatGain]     P/L   [?world_market_pnl_m^world_heat_asset|+.1] M",
    )
    line(
        "heat_quote",
        812,
        314,
        244,
        "USD    §Y[?global.indian_market_quotes^world_heat_asset|.2]§!",
        "md_wire_24",
        h=30,
    )
    line("heat_session", 812, 345, 241, "[GetWorldMarketOrderSession]")
    line("heat_quantity", 812, 370, 241, "Order size   §Y[GetIndianMarketSize]§!")
    for i, (tag, amount) in enumerate([("small", 10), ("medium", 50), ("large", 250)]):
        name = "heat_size_" + tag
        board.append(
            button(
                name,
                812 + i * 82,
                392,
                "wire_button_78x24",
                "world_market_qty_" + tag,
            )
        )
        action(name, f"set_variable = {{ world_market_order_m = {amount} }}")
    for x, tag, val in [(812, "buy", "1"), (894, "sell", "-1")]:
        name = "heat_" + tag
        board.append(button(name, x, 428, "wire_button_78x24", "world_market_" + tag))
        action(
            name,
            "set_temp_variable = { market_order_m = { value = world_market_order_m max = 10 multiply = "
            + val
            + " } }\nindian_market_order = yes",
        )
    board.append(
        button(
            "heat_sell_all",
            976,
            428,
            "wire_button_78x24",
            "world_market_sell_all",
        )
    )
    action(
        "heat_sell_all",
        "set_temp_variable = { market_order_m = -1 }\nindian_market_order = yes",
    )
    line("heat_result", 812, 466, 239, "[GetIndianMarketResult]", h=37)
    line(
        "heat_pending",
        812,
        505,
        240,
        "Queued   [?indian_market_queue_orders^num|.0]     Spread 0.5%",
    )
    for i, label in enumerate(
        [
            "< -8%",
            "-8 to -4",
            "-4 to -1.5",
            "-1.5 to 0",
            "0%",
            "0 to 1.5",
            "1.5 to 4",
            "4 to 8",
            "> 8%",
        ]
    ):
        line(
            "heat_scale_" + str(i),
            18 + i * 66,
            551,
            63,
            label,
            "hoi_16mbs",
            align="center",
        )
    line("heat_archived", 18, 575, 720, "[GetWorldHeatArchived]", h=17)
    for i, (name, label) in enumerate(
        [
            ("prev", "indian_market_prev"),
            ("latest", "indian_market_latest"),
            ("next", "indian_market_next"),
        ]
    ):
        board.append(
            button("heat_" + name, 745 + i * 108, 546, "wire_button_100x24", label)
        )
        action(
            "heat_" + name,
            {
                "prev": "subtract_from_variable = { indian_market_view_week = 1 }",
                "next": "add_to_variable = { indian_market_view_week = 1 }",
                "latest": "set_variable = { indian_market_view_week = global.indian_market_weeks }",
            }[name]
            + "\nindian_market_show_week = yes",
        )
    board.extend(status_bar(HEIGHT - 26, WIDTH))
    TRIGGERS.update(
        heat_prev_click_enabled="check_variable = { indian_market_view_week > global.world_market_oldest_week }",
        heat_latest_click_enabled="check_variable = { global.indian_market_weeks > 0 }",
        heat_next_click_enabled="check_variable = { indian_market_view_week < global.indian_market_weeks }",
        heat_sell_all_click_enabled="check_variable = { indian_market_positions^world_heat_asset > 0 }",
    )
    key("world_heat_tab", "Company heatmap")
    key("world_heat_name", "[GetWorldHeatName]")
    key("world_heat_price", "$$[?global.indian_market_quotes^world_heat_asset|.2]")
    # Reuse one set of strings in the tooltip and ticket.
    definitions = []
    for field, title in [
        ("symbol", "Symbol"),
        ("name", "Name"),
        ("sector", "Sector"),
        ("cap_usd_millions", "Cap"),
        ("cap_date", "CapDate"),
    ]:
        values = []
        for c in companies:
            value = c[field]
            if title == "Cap":
                value = "$$" + format(int(value) / 1000, ",.2f") + " bn"
            if title == "CapDate":
                value = date.fromisoformat(value).strftime("%d %b %Y")
            values.append(
                (
                    int(c["asset_id"]),
                    key("heat_data_" + field + "_" + c["asset_id"], value),
                )
            )
        for asset, (symbol, name) in BASKETS.items():
            value = {"Symbol": symbol, "Name": name, "Sector": "Exchange basket"}
            values.append(
                (
                    asset,
                    key(f"heat_data_{field}_{asset}", value.get(title, "n/a")),
                )
            )
        definitions.append(defined("GetWorldHeat" + title, "world_heat_asset", values))
        if title in ("Symbol", "Name"):
            # Wire, movers and desk-log rows pass the asset as the gridbox value.
            definitions.append(defined("GetWire" + title, "v", values))
        if title == "Name":
            # Stake review events name the company under review.
            definitions.append(
                defined("GetWorldMarketReviewName", "world_market_review_asset", values)
            )
    for c in companies:
        a = c["asset_id"]
        key(
            "heat_tip_" + a,
            c["name"]
            + "   ("
            + c["symbol"]
            + ")\\n"
            + c["sector"]
            + "   /   "
            + c["venues"].replace("|", " + ")
            + "\\nHistorical cap   "
            + LOC["heat_data_cap_usd_millions_" + a].replace("$$", "USD ")
            + "   /   "
            + LOC["heat_data_cap_date_" + a]
            + "\\nSelect to view the quote and trade.",
        )
    definitions.extend(
        [
            defined(
                "GetWorldHeatUniverse",
                "world_heat_filter",
                [
                    (i, key("heat_universe_" + str(i), v + " equities"))
                    for i, v in enumerate(VIEWS)
                ],
            ),
            defined(
                "GetWorldHeatVenue",
                "world_heat_venue",
                [(idx, key("heat_mic_" + str(idx), v)) for v, idx in VENUES.items()],
            ),
        ]
    )
    definitions.append(
        block(
            "defined_text",
            [
                "name = GetWorldHeatAsOf",
                block(
                    "text",
                    [
                        "trigger = { check_variable = { world_heat_week > 0 } }",
                        "localization_key = "
                        + key(
                            "heat_week_date", "Week ending [GetIndianMarketHistoryDate]"
                        ),
                    ],
                ),
                block(
                    "text",
                    [
                        "localization_key = "
                        + key(
                            "heat_week_base", "First weekly returns on 8 January 2000"
                        )
                    ],
                ),
            ],
        )
    )
    definitions.append(
        block(
            "defined_text",
            [
                "name = GetWorldHeatGain",
                block(
                    "text",
                    [
                        "trigger = { check_variable = { world_heat_week > 0 } }",
                        "localization_key = "
                        + key(
                            "heat_selected_gain",
                            "[?world_heat_changes^world_heat_asset|=W.2]%",
                        ),
                    ],
                ),
                block("text", ["localization_key = indian_market_dash"]),
            ],
        )
    )
    definitions.append(
        block(
            "defined_text",
            [
                "name = GetWorldHeatArchived",
                block(
                    "text",
                    [
                        "trigger = { check_variable = { world_heat_archived_quote > 0 } }",
                        "localization_key = "
                        + key(
                            "heat_held_close",
                            "Weekly close    [GetWorldHeatSymbol]    $$[?world_heat_archived_quote|.2]",
                        ),
                    ],
                ),
                block(
                    "text",
                    [
                        "localization_key = "
                        + key(
                            "heat_no_position",
                            "Weekly close    No completed week yet.",
                        )
                    ],
                ),
            ],
        )
    )
    window = node(
        "containerWindowType",
        "world_company_heatmap",
        [
            pos(-WIDTH // 2, -HEIGHT // 2),
            size(WIDTH, HEIGHT),
            "orientation = center",
            "moveable = yes",
            "click_to_front = yes",
            *board,
        ],
    )
    sg = block(
        "world_company_heatmap_gui",
        [
            "context_type = player_context",
            'window_name = "world_company_heatmap"',
            block(
                "visible",
                [
                    "has_country_flag = world_market_terminal_open",
                    "has_country_flag = world_heat_open",
                ],
            ),
            block("effects", [block(k, v.splitlines()) for k, v in EFFECTS.items()]),
            block("triggers", [block(k, v.splitlines()) for k, v in TRIGGERS.items()]),
            block(
                "properties",
                [f"{n} = {{ frame = {var} }}" for n, var in FRAMES.items()],
            ),
            "ai_enabled = { always = no }",
        ],
    )
    for path, data in [
        ("interface/company_heatmap.gui", block("guiTypes", [window])),
        ("interface/company_heatmap.gfx", block("spriteTypes", GFX.values())),
        ("common/scripted_guis/01_company_heatmap.txt", block("scripted_gui", [sg])),
        (
            "common/scripted_localisation/01_company_heatmap.txt",
            "\n\n".join(definitions),
        ),
    ]:
        (ROOT / path).write_text(data + "\n", encoding="utf8", newline="\n")
    (ROOT / "localisation/english/MD_company_heatmap_l_english.yml").write_text(
        "l_english:\n" + "".join(f' {k}: "{v}"\n' for k, v in LOC.items()),
        encoding="utf-8-sig",
        newline="\n",
    )


if __name__ == "__main__":
    build()
