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
VIEWS = ("Global", "Nasdaq", "London", "Tokyo", "BSE", "NSE")
WIDTH, HEIGHT = 1080, 596
MAP = (15, 116, 770, 408)
GFX = {}
LOC = {}
EFFECTS = {}
TRIGGERS = {}
FRAMES = {}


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
            "alwaystransparent = yes",
        ],
    )


def button(name, x, y, sprite, label=None, tip=None):
    props = [pos(x, y), f'quadTextureSprite = "GFX_{sprite}"']
    if label:
        props += ['buttonFont = "hoi_16mbs"', f'buttonText = "{label}"']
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


def chrome():
    image = Image.new("RGB", (WIDTH, HEIGHT), "#0a131c")
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, WIDTH - 1, HEIGHT - 1), outline="#728597")
    d.rectangle((1, 1, WIDTH - 2, 44), fill="#122331")
    d.rectangle((1, 1, WIDTH - 2, 3), fill="#edb35f")
    for i, h in enumerate([7, 13, 20]):
        d.rectangle((18 + i * 6, 30 - h, 21 + i * 6, 30), fill="#ffc36e")
    d.rectangle((13, 92, 786, 527), fill="#0a1118", outline="#334b5b")
    d.rectangle((797, 92, 1066, 527), fill="#142430", outline="#3b5262")
    for y in (193, 305, 419):
        d.line((811, y, 1052, y), fill="#3b5262")
    d.line((14, 537, 1066, 537), fill="#385061")
    for i, c in enumerate([*COLORS[1:5], COLORS[0], *COLORS[5:]]):
        d.rectangle((18 + i * 66, 550, 82 + i * 66, 574), fill=c)
    register("board", image)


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
                        short.upper(),
                    ),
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
            if tw < len(label) * 7 + 6 or th < 16:
                continue
            header = (
                "hoi_36header"
                if tw > 175 and th > 82 and len(label) < 10
                else "hoi_26header"
                if tw > 110 and th > 51
                else "hoi_18mbs"
                if tw > 65
                else "hoi_16mbs"
            )
            has_return = tw >= 64 and th >= 45
            height = {
                "hoi_36header": 40,
                "hoi_26header": 32,
                "hoi_18mbs": 21,
                "hoi_16mbs": 18,
            }[header]
            if len(label) * (height * 0.56) > tw - 6:
                header, height = "hoi_16mbs", 18
            top = by + max(0, (th - height - (21 if has_return else 0)) // 2)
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
                        "hoi_18mbs" if tw > 115 else "hoi_16mbs",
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
    chrome()
    board = [
        block(
            "background",
            ['name = "heat_background"', 'quadTextureSprite = "GFX_company_board"'],
        )
    ]

    def line(name, x, y, w, val, font="hoi_16mbs", align="left", h=22):
        board.append(text(name, x, y, w, key(name, val), font, align, h))

    line("heat_title", 48, 9, 355, "EQUITY HEATMAP", "hoi_26header", h=32)
    board.append(
        button("heat_desk", 860, 11, "market_export", key("heat_desk", "Exchange desk"))
    )
    board.append(button("heat_close", 1026, 12, "market_close", "world_market_x"))
    line(
        "heat_account",
        410,
        16,
        432,
        "[This.GetName]    /    Treasury  $$[?treasury|.3] bn",
        align="right",
    )
    action(
        "heat_close",
        "clr_country_flag = world_market_terminal_open\nclr_country_flag = world_heat_open",
    )
    action("heat_desk", "clr_country_flag = world_heat_open")
    for idx, view in enumerate(VIEWS):
        x = 14 + idx * 103
        board.append(
            button(
                "heat_filter_" + str(idx),
                x,
                55,
                "market_nav",
                key("heat_region_" + str(idx), view.upper()),
            )
        )
    line(
        "heat_size_key",
        633,
        59,
        425,
        "Area   §YHistorical market cap§!     Color   §YWeekly return§!",
        align="right",
    )
    line("heat_universe", 21, 96, 390, "§Y[GetWorldHeatUniverse]§!  /  BY SECTOR")
    line("heat_asof", 372, 96, 405, "[GetWorldHeatAsOf]", align="right")
    for idx, view in enumerate(VIEWS):
        board.extend(view_panel(idx, view, companies, listing_ids))
    line("heat_ticket", 811, 104, 243, "§YCOMPANY TICKET§!")
    line("heat_ticker", 811, 132, 238, "[GetWorldHeatSymbol]", "hoi_30header", h=40)
    line("heat_name", 812, 166, 242, "[GetWorldHeatName]")
    line("heat_venue", 812, 204, 242, "[GetWorldHeatVenue]   /   [GetWorldHeatSector]")
    line("heat_cap", 812, 232, 241, "Historical cap   §Y[GetWorldHeatCap]§!")
    line("heat_cap_date", 812, 254, 241, "As of [GetWorldHeatCapDate]")
    line(
        "heat_two_values",
        812,
        279,
        243,
        "Week   [GetWorldHeatGain]     Lots held   [?indian_market_positions^world_heat_asset|.0]",
    )
    line(
        "heat_quote",
        812,
        314,
        244,
        "USD    §Y[?global.indian_market_quotes^world_heat_asset|.2]§!",
        "hoi_24header",
        h=30,
    )
    line("heat_session", 812, 345, 241, "[GetWorldMarketOrderSession]")
    line("heat_quantity", 812, 370, 241, "Order size   §Y[GetIndianMarketSize]§! units")
    for i, (tag, lots) in enumerate([("small", 1), ("medium", 2), ("large", 5)]):
        name = "heat_size_" + tag
        board.append(
            button(
                name, 812 + i * 80, 392, "company_order_size", "world_market_qty_" + tag
            )
        )
        action(name, f"set_variable = {{ indian_market_lots = {lots} }}")
    for x, tag, val in [(812, "buy", "1"), (937, "sell", "-1")]:
        name = "heat_" + tag
        board.append(button(name, x, 431, "company_" + tag, "world_market_" + tag))
        action(
            name,
            "set_temp_variable = { market_order_lots = { value = indian_market_lots max = 1 multiply = "
            + val
            + " } }\nindian_market_order = yes",
        )
    line("heat_result", 812, 465, 239, "[GetIndianMarketResult]", h=45)
    line("heat_pending", 812, 505, 240, "Queued   [?indian_market_queue_lots^num|.0]")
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
        line("heat_scale_" + str(i), 18 + i * 66, 554, 63, label, align="center")
    line("heat_archived", 18, 578, 700, "[GetWorldHeatArchived]", h=17)
    for i, (name, label) in enumerate(
        [
            ("prev", "indian_market_prev"),
            ("latest", "indian_market_latest"),
            ("next", "indian_market_next"),
        ]
    ):
        board.append(button("heat_" + name, 745 + i * 105, 549, "market_nav", label))
        action(
            "heat_" + name,
            {
                "prev": "subtract_from_variable = { indian_market_view_week = 1 }",
                "next": "add_to_variable = { indian_market_view_week = 1 }",
                "latest": "set_variable = { indian_market_view_week = { value = global.indian_market_weeks min = 8 } }",
            }[name]
            + "\nindian_market_show_week = yes",
        )
    TRIGGERS.update(
        heat_prev_click_enabled="check_variable = { indian_market_view_week > 1 }",
        heat_latest_click_enabled="check_variable = { global.indian_market_weeks > 0 }",
        heat_next_click_enabled="check_variable = { indian_market_view_week < global.indian_market_weeks }\ncheck_variable = { indian_market_view_week < 8 }",
    )
    for name, w, h, bg, edge in [
        ("order_size", 75, 24, "#203443", "#476078"),
        ("buy", 116, 29, "#17543f", "#428869"),
        ("sell", 116, 29, "#67353c", "#a06063"),
    ]:
        im = Image.new("RGB", (w, h), bg)
        ImageDraw.Draw(im).rectangle((0, 0, w - 1, h - 1), outline=edge)
        register(name, im, clickable=True)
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
        definitions.append(defined("GetWorldHeat" + title, "world_heat_asset", values))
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
            + LOC["heat_data_cap_usd_millions_" + a]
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
                    (i, key("heat_universe_" + str(i), v.upper() + " EQUITIES"))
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
                            "Portfolio archive    [GetWorldHeatSymbol]    $$[?world_heat_archived_quote|.2] at the weekly close",
                        ),
                    ],
                ),
                block(
                    "text",
                    [
                        "localization_key = "
                        + key(
                            "heat_no_position",
                            "Portfolio archive    No holding recorded for the selected company this week.",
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
