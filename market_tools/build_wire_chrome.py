"""Draw the MD Markets Wire window chrome and write its sprites and fonts."""

from build_company_quotes import ROOT, block
from PIL import Image, ImageDraw

ART = ROOT / "gfx/interface/world_market/wire"
FACE = "#D6D3CC"
LIGHT = "#FFFFFF"
SHADOW = "#808080"
DARK = "#404040"
# Window widths that carry a title bar: the Exchange desk and the heatmap.
TITLE_WIDTHS = (954, 1074)
BUTTONS = ((78, 24), (90, 24), (100, 24), (130, 24))
ROWS = ((576, 26), (576, 20), (280, 24), (924, 24), (340, 24))
FONTS = {
    "md_wire_16": (
        "hoi_16mbs",
        ["gfx/fonts/hoi_16mbs", "gfx/fonts/hoi_16mbs_cryllic"],
        [(["l_japanese"], ["gfx/fonts/japanese/hoi_16mbs"])],
    ),
    "md_wire_18": (
        "hoi_18mbs",
        ["gfx/fonts/hoi_18mbs", "gfx/fonts/hoi_18mbs_cryllic"],
        [(["l_japanese"], ["gfx/fonts/japanese/hoi_18mbs"])],
    ),
    "md_wire_24": (
        "hoi_24header",
        ["gfx/fonts/hoi_24header"],
        [
            (
                ["l_russian", "l_polish"],
                ["gfx/fonts/hoi_20bs", "gfx/fonts/hoi_20bs_cryllic"],
            ),
            (["l_japanese"], ["gfx/fonts/japanese/hoi_24header"]),
        ],
    ),
}
# Highlight codes remapped for black text on the gray face.
TEXT_COLORS = {
    "G": (0, 112, 32),
    "R": (176, 24, 24),
    "Y": (10, 36, 106),
    "H": (10, 36, 106),
    "O": (168, 84, 0),
    "T": (0, 0, 0),
    "W": (0, 0, 0),
    "g": (96, 96, 96),
}
SPRITES = []


def save(name, image):
    image.convert("RGBA").save(ART / (name + ".dds"), pixel_format="DXT1")
    return f"gfx/interface/world_market/wire/{name}.dds"


def sprite(name, image, frames=1, effect="buttonstate.lua"):
    fields = [f'name = "GFX_wire_{name}"', f'texturefile = "{save(name, image)}"']
    if frames > 1:
        fields.append(f"noOfFrames = {frames}")
    if effect:
        fields.append(f'effectFile = "gfx/FX/{effect}"')
    SPRITES.append(block("spriteType", fields))


def cornered(name, image, border):
    w, h = image.size
    SPRITES.append(
        block(
            "corneredTileSpriteType",
            [
                f'name = "GFX_wire_{name}"',
                f"size = {{ x = {w} y = {h} }}",
                f'textureFile = "{save(name, image)}"',
                f"borderSize = {{ x = {border} y = {border} }}",
                "tilingCenter = yes",
            ],
        )
    )


def bevel(draw, box, top_left, bottom_right):
    """Draw one 1 px bevel ring: top and left edges, then bottom and right."""
    x0, y0, x1, y1 = box
    draw.line((x0, y1, x0, y0, x1, y0), fill=top_left)
    draw.line((x0, y1, x1, y1, x1, y0), fill=bottom_right)


def raised(w, h, face=FACE):
    image = Image.new("RGB", (w, h), face)
    draw = ImageDraw.Draw(image)
    bevel(draw, (0, 0, w - 1, h - 1), FACE, DARK)
    bevel(draw, (1, 1, w - 2, h - 2), LIGHT, SHADOW)
    return image


def sunken(w, h, face):
    image = Image.new("RGB", (w, h), face)
    draw = ImageDraw.Draw(image)
    bevel(draw, (0, 0, w - 1, h - 1), SHADOW, LIGHT)
    bevel(draw, (1, 1, w - 2, h - 2), DARK, FACE)
    return image


def groupbox():
    image = Image.new("RGB", (32, 32), FACE)
    draw = ImageDraw.Draw(image)
    bevel(draw, (0, 0, 31, 31), SHADOW, LIGHT)
    bevel(draw, (1, 1, 30, 30), LIGHT, SHADOW)
    return image


def status_cell():
    image = Image.new("RGB", (32, 32), FACE)
    bevel(ImageDraw.Draw(image), (0, 0, 31, 31), SHADOW, LIGHT)
    return image


def title_bar(width):
    image = Image.new("RGB", (width, 22))
    draw = ImageDraw.Draw(image)
    start, end = (18, 58, 107), (127, 169, 214)
    for x in range(width):
        t = x / (width - 1)
        draw.line(
            (x, 0, x, 21),
            fill=tuple(round(a + (b - a) * t) for a, b in zip(start, end)),
        )
    return image


def close_box():
    image = raised(18, 16)
    draw = ImageDraw.Draw(image)
    for offset in (0, 1):
        draw.line((5 + offset, 4, 11 + offset, 10), fill="#000000")
        draw.line((11 + offset, 4, 5 + offset, 10), fill="#000000")
    return image


def tab(w, h, active):
    """The active tab stands 2 px taller and has no bottom edge, so it joins its page."""
    image = Image.new("RGB", (w, h), FACE)
    draw = ImageDraw.Draw(image)
    top = 0 if active else 2
    draw.line((0, h - 1, 0, top + 2, 2, top, w - 3, top), fill=LIGHT)
    draw.line((w - 2, top + 1, w - 1, top + 2, w - 1, h - 1), fill=DARK)
    draw.line((w - 2, top + 2, w - 2, h - 1), fill=SHADOW)
    if not active:
        draw.line((0, h - 1, w - 1, h - 1), fill=LIGHT)
    return image


def lamps(size):
    colors = ("#18B83A", "#E8A317", "#D22B2B")
    image = Image.new("RGB", (size * len(colors), size), FACE)
    draw = ImageDraw.Draw(image)
    for i, color in enumerate(colors):
        x = i * size
        draw.ellipse((x + 1, 1, x + size - 2, size - 2), fill=color, outline=DARK)
        draw.point((x + 4, 4), fill=LIGHT)
    return image


def font(name, base, files, overrides):
    colors = [f"{k} = {{ {r} {g} {b} }}" for k, (r, g, b) in TEXT_COLORS.items()]
    fields = [
        f'name = "{name}"',
        block("fontfiles", [f'"{f}"' for f in files]),
        "color = 0xff000000",
        block("textcolors", colors),
    ]
    if base == "hoi_24header":
        fields.insert(2, "cursor_offset = { 0 4 }")
    entries = [block("bitmapfont", fields)]
    for languages, override in overrides:
        entries.append(
            block(
                "bitmapfont_override",
                [
                    f'name = "{name}"',
                    block("fontfiles", [f'"{f}"' for f in override]),
                    "languages = { " + " ".join(f'"{x}"' for x in languages) + " }",
                ],
            )
        )
    return entries


def build():
    ART.mkdir(parents=True, exist_ok=True)
    cornered("window", raised(64, 64), 4)
    cornered("sunken", sunken(32, 32, LIGHT), 3)
    cornered("groupbox", groupbox(), 3)
    cornered("status", status_cell(), 2)
    for width in TITLE_WIDTHS:
        sprite(f"title_{width}", title_bar(width), effect=None)
    for w, h in BUTTONS:
        sprite(f"button_{w}x{h}", raised(w, h))
    sprite("close", close_box())
    sprite("tab_on", tab(110, 22, True), effect="buttonstate_nodowneffect.lua")
    sprite("tab_off", tab(110, 22, False), effect="buttonstate_nodowneffect.lua")
    for w, h in ROWS:
        sprite(
            f"row_{w}x{h}",
            Image.new("RGB", (w, h), LIGHT),
            effect="buttonstate_nodowneffect.lua",
        )
    sprite("select_576x26", Image.new("RGB", (576, 26), "#C3D5F0"), effect=None)
    sprite(
        "select_576x20",
        Image.new("RGB", (576, 20), "#C3D5F0"),
        effect="buttonstate_nodowneffect.lua",
    )
    sprite(
        "select_924x24",
        Image.new("RGB", (924, 24), "#C3D5F0"),
        effect="buttonstate_nodowneffect.lua",
    )
    sprite("lamp", lamps(14), frames=3, effect=None)
    fonts = [entry for name, spec in FONTS.items() for entry in font(name, *spec)]
    (ROOT / "interface/md_markets_wire.gfx").write_text(
        block("spriteTypes", SPRITES) + "\n\n" + block("bitmapfonts", fonts) + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    build()
