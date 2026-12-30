"""Build the Miyu font: Quicksand (OFL) with letters redrawn after the Miyu logo.

python font.py   (needs fonttools and skia-pathops)
"""
import math
from pathlib import Path

import pathops
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
OUT = HERE.parent / "bundles" / "miyu" / "font-pack" / "fonts"
WEIGHTS = {"Regular": 500, "Medium": 600, "Bold": 700}
SLANT = math.tan(math.radians(9))
CAP, X, DESC = 700, 535, -215
SLOPE = 1.533  # of the logo's M


def stroke(width, *steps):
    p = pathops.Path()
    pen = p.getPen()
    for op, *pts in steps:
        getattr(pen, op)(*pts)
    pen.endPath()
    p.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    p.convertConicsToQuads()
    return p


def arc(cx, cy, r, start, end):
    """Cubic curves along a circle, angles in degrees."""
    n = math.ceil(abs(end - start) / 45)
    d = math.radians((end - start) / n)
    k = 4 / 3 * math.tan(d / 4) * r
    out = []
    for i in range(n):
        a = math.radians(start) + i * d
        b = a + d
        out.append(("curveTo",
                    (cx + r * math.cos(a) - k * math.sin(a), cy + r * math.sin(a) + k * math.cos(a)),
                    (cx + r * math.cos(b) + k * math.sin(b), cy + r * math.sin(b) - k * math.cos(b)),
                    (cx + r * math.cos(b), cy + r * math.sin(b))))
    return out


def rect(x0, y0, x1, y1):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((x0, y0))
    for pt in ((x0, y1), (x1, y1), (x1, y0)):
        pen.lineTo(pt)
    pen.closePath()
    return p


def join(*paths):
    out = pathops.Path()
    pathops.union([c for p in paths for c in p.contours], out.getPen())
    return out


def clip(a, b):
    return pathops.op(a, b, pathops.PathOp.INTERSECTION)


def glyph(path):
    pen = TTGlyphPen(None)
    path.draw(Cu2QuPen(pen, .5, reverse_direction=False))
    g = pen.glyph()
    g.coordinates.toInt()
    return g


def letter_m(s, left):
    """Two stems with flat tops, joined by the logo's soft belly."""
    w = 686
    mid, right, top = left + w / 2, left + w, 314 + 600
    reach = 113 + 600 / SLOPE
    belly = stroke(s, ("moveTo", (mid - reach, top)), ("lineTo", (mid - 113, 314)),
                   ("qCurveTo", (mid - 52, 220), (mid, 220)), ("qCurveTo", (mid + 52, 220), (mid + 113, 314)),
                   ("lineTo", (mid + reach, top)))
    stems = [stroke(s, ("moveTo", (x, s / 2)), ("lineTo", (x, CAP + 300))) for x in (left + s / 2, right - s / 2)]
    # Above the belly the stems are cut along the diagonal, which gives the logo's narrow tops.
    side = s / 2 / math.sin(math.atan(SLOPE))
    edge = lambda y: mid - 113 - (y - 314) / SLOPE + side
    inner = left + s
    low = 314 + (mid - 113 + side - inner) * SLOPE
    wedge = pathops.Path()
    pen = wedge.getPen()
    pen.moveTo((edge(CAP + 50), CAP + 50))
    for pt in ((inner + 1, low), (2 * mid - inner - 1, low), (2 * mid - edge(CAP + 50), CAP + 50)):
        pen.lineTo(pt)
    pen.closePath()
    body = pathops.op(join(belly, *stems), wedge, pathops.PathOp.DIFFERENCE)
    return clip(body, rect(left, -20, right, CAP)), w


def bowl(s, left, right):
    r = (right - left - s) / 2
    cx, cy = (left + right) / 2, -10 + s / 2 + r
    return stroke(s, ("moveTo", (left + s / 2, X - s / 2)), ("lineTo", (left + s / 2, cy)),
                  *arc(cx, cy, r, 180, 360), ("lineTo", (right - s / 2, X - s / 2)))


def letter_u(s, left, right):
    x = right - s / 2
    return join(bowl(s, left, right), stroke(s, ("moveTo", (x, X - s / 2)), ("lineTo", (x, s / 2))))


def letter_y(s, left, right):
    x, r = right - s / 2, 163
    cy = DESC + s / 2 + r
    tail = stroke(s, ("moveTo", (x, X - s / 2)), ("lineTo", (x, cy)), *arc(x - r, cy, r, 360, 195))
    return join(bowl(s, left, right), tail)


def heart(s):
    """The dot of the i, centred on x = 0. Its bottom tip sits just above the stem."""
    w = 96 + .72 * s
    h, y = w * .9, X + 62 - .3 * s
    p = pathops.Path()
    pen = p.getPen()
    at = lambda px, py: (px * w, y + py * h)
    pen.moveTo(at(0, 0))
    for a, b, c in (((.06, .13), (.2, .23), (.33, .36)), ((.44, .47), (.5, .58), (.5, .72)),
                    ((.5, .88), (.39, 1), (.25, 1)), ((.14, 1), (.05, .94), (0, .82))):
        pen.curveTo(at(*a), at(*b), at(*c))
    for a, b, c in (((-.05, .94), (-.14, 1), (-.25, 1)), ((-.39, 1), (-.5, .88), (-.5, .72)),
                    ((-.5, .58), (-.44, .47), (-.33, .36)), ((-.2, .23), (-.06, .13), (0, 0))):
        pen.curveTo(at(*a), at(*b), at(*c))
    pen.closePath()
    return p


def put(font, name, path, advance):
    glyf, hmtx = font["glyf"], font["hmtx"]
    glyf[name] = g = glyph(path)
    g.recalcBounds(glyf)
    hmtx[name] = (advance, g.xMin)


def drop_kerning(font, letters):
    """These letters have new sides, so their old kerning is wrong."""
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if not isinstance(sub, otTables.PairPos):
                continue
            keep = [i for i, n in enumerate(sub.Coverage.glyphs) if n not in letters]
            if sub.Format == 1:
                sub.PairSet = [sub.PairSet[i] for i in keep]
                for pairs in sub.PairSet:
                    pairs.PairValueRecord = [r for r in pairs.PairValueRecord if r.SecondGlyph not in letters]
                    pairs.PairValueCount = len(pairs.PairValueRecord)
                sub.PairSetCount = len(sub.PairSet)
            else:
                for n in letters:
                    sub.ClassDef1.classDefs.pop(n, None)
                    sub.ClassDef2.classDefs.pop(n, None)
            sub.Coverage.glyphs = [sub.Coverage.glyphs[i] for i in keep]


def redraw(font):
    glyf, hmtx, order = font["glyf"], font["hmtx"], font.getGlyphOrder()
    using = lambda *names: [n for n in order if glyf[n].isComposite()
                            and any(c.glyphName in names for c in glyf[n].components)]
    stem = glyf["dotlessi"].xMax - glyf["dotlessi"].xMin
    left, right = glyf["u"].xMin, glyf["u"].xMax

    put(font, "u", letter_u(stem, left, right), hmtx["u"][0])
    put(font, "y", letter_y(stem, left, right), hmtx["y"][0])

    old, side = hmtx["M"]
    path, width = letter_m(stem, side)
    put(font, "M", path, width + 2 * side)
    for other in using("M"):
        hmtx[other] = (hmtx["M"][0], hmtx[other][1])
        for c in glyf[other].components[1:]:
            c.x += round((hmtx["M"][0] - old) / 2)

    font.setGlyphOrder(order + ["heartdot"])
    put(font, "heartdot", heart(stem), 0)
    centre = {n: glyf[n].xMax - stem / 2 for n in ("dotlessi", "uni0237")}
    for name in using("dotlessi", "uni0237"):
        base = None
        for c in glyf[name].components:
            if c.glyphName in centre:
                base = c
            elif c.glyphName == "uni0307" and base is not None:
                c.glyphName, c.x, c.y = "heartdot", round(base.x + centre[base.glyphName]), 0

    changed = {"M", "y", *using("M", "y")}
    drop_kerning(font, changed)


def slant(font):
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.isComposite():
            for c in g.components:
                c.x += round(c.y * SLANT)
        elif g.numberOfContours > 0:
            g.coordinates = GlyphCoordinates([(x + y * SLANT, y) for x, y in g.coordinates])
            g.coordinates.toInt()

    seen = set()

    def walk(obj):
        if id(obj) in seen:
            return
        seen.add(id(obj))
        if isinstance(obj, otTables.Anchor):
            obj.XCoordinate += round(obj.YCoordinate * SLANT)
        elif isinstance(obj, (list, tuple)):
            for o in obj:
                walk(o)
        elif hasattr(obj, "__dict__"):
            for o in list(vars(obj).values()):
                walk(o)

    walk(font["GPOS"].table.LookupList)
    font["post"].italicAngle = -9
    font["hhea"].caretSlopeRise, font["hhea"].caretSlopeRun = 1000, round(1000 * SLANT)


def name_it(font, weight, italic):
    style = (weight if weight != "Regular" or not italic else "") + ("Italic" if italic else "")
    table, licence = font["name"], [font["name"].getDebugName(i) for i in (13, 14)]
    table.names = []
    linked = weight in ("Regular", "Bold")
    spaced = style.replace("Italic", " Italic").strip()
    names = {
        0: "Based on Quicksand, copyright 2011 The Quicksand Project Authors "
           "(https://github.com/andrew-paglinawan/QuicksandFamily). Miyu letters added 2026.",
        1: "Miyu" if linked else f"Miyu {weight}", 2: spaced if linked else ("Italic" if italic else "Regular"),
        3: f"1.0;Miyu-{style}", 4: f"Miyu {spaced}", 5: "Version 1.000", 6: f"Miyu-{style}",
        13: licence[0], 14: licence[1], 16: "Miyu", 17: spaced,
    }
    for i, text in names.items():
        table.setName(text, i, 3, 1, 0x409)
        table.setName(text, i, 1, 0, 0)
    os2 = font["OS/2"]
    os2.usWeightClass = {"Regular": 400, "Medium": 500, "Bold": 700}[weight]
    bold = weight == "Bold"
    os2.fsSelection = os2.fsSelection & ~0x61 | (1 if italic else 0) | (0x20 if bold else 0) | (0 if italic or bold else 0x40)
    font["head"].macStyle = (1 if bold else 0) | (2 if italic else 0)
    return f"Miyu-{style}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for weight, value in WEIGHTS.items():
        for italic in (False, True):
            font = TTFont(HERE / "quicksand" / "Quicksand.ttf")
            covered = set(font.getBestCmap())
            font = instantiateVariableFont(font, {"wght": value})
            redraw(font)
            if italic:
                slant(font)
            name = name_it(font, weight, italic)
            for tag in ("DSIG", "STAT"):
                if tag in font:
                    del font[tag]
            path = OUT / f"{name}.ttf"
            font.save(path)

            again = TTFont(path)
            assert set(again.getBestCmap()) == covered and path.stat().st_size < 1_000_000
            assert again["name"].getDebugName(6) == name
            assert "heartdot" in [c.glyphName for c in again["glyf"]["i"].components]
            print(name, path.stat().st_size)


if __name__ == "__main__":
    main()
