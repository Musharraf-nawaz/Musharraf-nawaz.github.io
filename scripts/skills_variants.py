"""Builds the phone and tablet versions of the skills card from assets/skills.svg (desktop).
compact (phones, 460px): the 8x2 icon strip becomes a 4x4 grid, chips re-flow into centred rows.
medium (tablets, 760px): the icon strip stays 8x2, chips re-flow into centred rows.
Fonts, icons, chip artwork and colours are reused exactly.

Usage: python scripts/skills_variants.py assets/skills.svg assets/skills-compact.svg [assets/skills-medium.svg]
"""
import base64
import re
import sys
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
PAD, GAP, ROW, ICON_TOP = 24, 10, 52, 66
LAYOUTS = {"compact": dict(W=460, icon_w=372, icon_h=372, regrid=True),
           "medium": dict(W=760, icon_w=600, icon_h=150, regrid=False)}
TRANSLATE = re.compile(r"translate\(\s*([-\d.]+)[ ,]+([-\d.]+)\s*\)")


def q(tag):
    return f"{{{NS}}}{tag}"


def regrid_icons(data_uri):
    """Re-lay the 16 icon tiles (300px pitch) as 4 columns instead of 8."""
    prefix, b64 = data_uri.split("base64,", 1)
    inner = base64.b64decode(b64).decode("utf-8")
    idx = [0]

    def move(m):
        # reading order on desktop: row-major over the 8-wide strip
        i = int(m.group(2)) // 300 * 8 + int(m.group(1)) // 300
        idx[0] += 1
        return f'<g transform="translate({(i % 4) * 300}, {(i // 4) * 300})">'

    inner = re.sub(r'<g transform="translate\((\d+), ?(\d+)\)">', move, inner)
    side = 4 * 300 - 44
    inner = re.sub(r'<svg width="[^"]+" height="[^"]+" viewBox="0 0 2356 556"',
                   f'<svg width="{side}" height="{side}" viewBox="0 0 {side} {side}"', inner, count=1)
    assert idx[0] == 16, idx[0]
    return prefix + "base64," + base64.b64encode(inner.encode("utf-8")).decode("ascii")


def main(src, out, layout="compact"):
    cfg = LAYOUTS[layout]
    W = cfg["W"]
    tree = ET.parse(src)
    root = tree.getroot()
    old_w, old_h = root.get("width"), root.get("height")
    clip_group = next(g for g in root.iter(q("g")) if g.get("clip-path") == "url(#pc)")

    chips = []
    for el in list(clip_group):
        if el.tag == q("image"):  # icon strip -> 4x4 grid, centred
            if cfg["regrid"]:
                el.set("href", regrid_icons(el.get("href")))
            el.set("x", str((W - cfg["icon_w"]) / 2))
            el.set("y", str(ICON_TOP))
            el.set("width", str(cfg["icon_w"]))
            el.set("height", str(cfg["icon_h"]))
        elif el.tag == q("text"):
            el.set("x", str(PAD) if el.get("text-anchor") != "end" else str(W - PAD))
        elif el.tag == q("g") and el.find(q("rect")) is not None:
            m = TRANSLATE.search(el.get("transform", ""))
            tx, ty = (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
            r = el.find(q("rect"))
            chips.append((el, tx, ty, tx + float(r.get("x", 0)), ty + float(r.get("y", 0)), float(r.get("width"))))

    # first-fit flow of the chips into rows no wider than the card
    rows = []
    for chip in chips:
        w = chip[5]
        for row in rows:
            if sum(c[5] for c in row) + GAP * len(row) + w <= W - 2 * PAD:
                row.append(chip)
                break
        else:
            rows.append([chip])
    y0 = ICON_TOP + cfg["icon_h"] + 18
    for ri, row in enumerate(rows):
        width = sum(c[5] for c in row) + GAP * (len(row) - 1)
        x = (W - width) / 2
        for el, tx, ty, ax, ay, w in row:
            el.set("transform", f"translate({tx + x - ax:.1f} {ty + y0 + ri * ROW - ay:.1f})")
            x += w + GAP
    H = y0 + len(rows) * ROW + 12

    # resize panel, clip, background and border to the new card
    for el in root.iter():
        if el.get("width") == old_w:
            el.set("width", str(W))
        if el.get("height") == old_h:
            el.set("height", str(H))
        if el.get("width") == str(float(old_w) - 1.5):
            el.set("width", str(W - 1.5))
        if el.get("height") == str(float(old_h) - 1.5):
            el.set("height", str(H - 1.5))
    root.set("width", str(W))
    root.set("height", str(H))
    root.set("viewBox", f"0 0 {W} {H}")
    tree.write(out, encoding="unicode", xml_declaration=False)
    print(f"wrote {out} ({W}x{H}, {len(rows)} chip rows)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "compact")
    if len(sys.argv) > 3:
        main(sys.argv[1], sys.argv[3], "medium")
