"""Recolour already-generated city-3d.svg / fish.svg / tools.svg to the portfolio theme, keeping the
data and drawing exactly as they are. (city.py / fish.py in this folder draw the same theme directly;
this is for SVGs generated with the original colours.)

Usage: python scripts/retheme.py <city|fish|skills> <in.svg> <out.svg>
"""
import os
import re
import sys

ACCENT = "#4fdbc8"          # site primary (teal)
HUE_FROM, HUE_SPAN = 172, 179  # building gradient: teal -> blue -> violet -> coral (351)


def mix(accent, base, t):
    a = [int(accent[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(b + (x - b) * t):02x}" for x, b in zip(a, base))


def remap_hue(m):
    h = int(m.group(1))
    raw = h if h <= 110 else h - 360          # original: hue = (110 - t*260) mod 360
    t = (110 - raw) / 260
    return f"hsl({round(HUE_FROM + t * HUE_SPAN) % 360},"


def sub_all(s, table):
    for old, new in table:
        s = re.sub(re.escape(old), new, s, flags=re.I)
    return s


def city(s):
    s = re.sub(r"hsl\((\d+),", remap_hue, s)
    return sub_all(s, [
        ("#1a1f48", "#17292d"), ("#0a0b1f", "#0d1518"), ("#03030a", "#070f12"),  # sky
        ("#f2f2f2", ACCENT), ("#0f0f16", "#070f12"),                              # accent, tooltip
        ("#a9adc6", "#bbcac6"), ("#6d7190", "#859490"), ("#e8e8ef", "#dbe4e8"), ("#5b6078", "#859490"),
    ])


def fish(s):
    base = (13, 21, 24)
    old_cells = [mix("#f2f2f2", (11, 18, 48), t) for t in (.22, .42, .68)]
    new_cells = [mix(ACCENT, base, t) for t in (.22, .42, .68)]
    s = sub_all(s, list(zip(old_cells, new_cells)))
    return sub_all(s, [
        ("#121a46", "#17292d"), ("#0a1230", "#0d1518"), ("#05141c", "#070f12"),  # tank
        ("#f2f2f2", ACCENT),
        ("#ff8a3d", "#fb7185"), ("#ffb347", "#ffb2b9"), ("#ff6a3d", "#f43f5e"),  # coral fish
        ("#0b1630", "#070f12"), ("#8f9bc4", "#bbcac6"), ("#5d6890", "#859490"),
    ])


def skills(s):
    """The ~/tools card: brand icons keep their own colours; panel, chips and text move to the theme."""
    return sub_all(s, [
        ("#2b2d35", "#17292d"), ("#17181d", "#0d1518"), ("#0a0a0c", "#070f12"),  # panel
        ("#f2f2f2", ACCENT), ("#9aa0c4", "#bbcac6"), ("#e8ebff", "#dbe4e8"),
    ])


if __name__ == "__main__":
    kind, src, out = sys.argv[1:4]
    fn = {"city": city, "fish": fish, "skills": skills}[kind]
    with open(src, encoding="utf-8") as f:
        data = fn(f.read())
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
    print("wrote", out)
