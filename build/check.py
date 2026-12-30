"""Check the bundle against astral's rules, and its text for contrast in all four Discord looks.

python check.py path/to/AstralDesignDocs
"""
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).parent.parent
BUNDLE = ROOT / "bundles" / "miyu"
load = lambda p: tomllib.loads(p.read_text("utf-8"))
theme, bundle, font, icon, shader = (load(BUNDLE / p) for p in ("theme.toml", "manifest.toml", *(f"{p}/manifest.toml" for p in ("font-pack", "icon-pack", "shader"))))
entry = load(ROOT / "index.toml")["bundles"][0]

assert theme["id"] == bundle["id"] == font["id"] == icon["id"] == shader["id"] == entry["id"] == BUNDLE.name
for key in ("name", "version", "description"):
    assert bundle[key] == entry[key], key
fonts = {p.name for p in (BUNDLE / "font-pack" / "fonts").iterdir()}
assert set(font["faces"].values()) == fonts, "a face without a file, or a file without a face"
allowed = {"theme.toml", "manifest.toml", "font-pack/manifest.toml", "icon-pack/manifest.toml", "shader/manifest.toml", "shader/shader.wgsl", *(f"font-pack/fonts/{f}" for f in fonts)}
found = {p.relative_to(BUNDLE).as_posix() for p in BUNDLE.rglob("*") if p.is_file()}
icons = {p for p in found if re.fullmatch(r"icon-pack/icons/ic_\w+@3x\.png", p)}
assert icons
found -= {"signature"} | icons
assert found == allowed, found ^ allowed

# The same steps as astral's theme_style(): each dark swap also covers the matching colour in the other looks.
rows = re.findall(r"^\| `(\w+)` \| `(\w+)` \| `(\w+)` \| `(\w+)` \| `(\w+)` \|", (Path(sys.argv[1]) / "docs/reference/colour-tokens.md").read_text("utf-8"), re.M)
assert len(rows) > 400
tokens = {name: dict(zip(("dark", "ash", "onyx", "light"), values)) for name, *values in rows}
own = theme["colors"]
swaps = dict(own)
for looks in tokens.values():
    if looks["dark"] in own:
        for look in ("ash", "onyx", "light"):
            swaps.setdefault(looks[look], own[looks["dark"]])
assert len(swaps) <= 1024
print(len(own), "swaps written,", len(swaps), "after astral adds the other looks")


def light(argb):
    part = [int(argb[i:i + 2], 16) / 255 for i in (2, 4, 6)]
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in part)
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    a, b = sorted((light(a), light(b)))
    return (b + .05) / (a + .05)


bad = 0
for look in ("dark", "ash", "onyx", "light"):
    shown = lambda name: swaps.get(tokens[name][look], tokens[name][look])
    pairs = [(t, b, 4.5) for t in ("TEXT_STRONG", "TEXT_DEFAULT", "TEXT_SUBTLE", "TEXT_MUTED", "TEXT_LINK", "TEXT_BRAND",
                                   "CHANNELS_DEFAULT", "INPUT_PLACEHOLDER_TEXT_DEFAULT", "MENTION_FOREGROUND")
             for b in ("BACKGROUND_BASE_LOWEST", "BACKGROUND_BASE_LOWER", "BACKGROUND_BASE_LOW", "CARD_BACKGROUND_DEFAULT",
                       "MOBILE_CHATINPUT_BACKGROUND_DEFAULT", "MODAL_BACKGROUND")]
    pairs.append(("CONTROL_PRIMARY_TEXT_DEFAULT", "CONTROL_PRIMARY_BACKGROUND_DEFAULT", 4.5))
    lowest = min((contrast(shown(t), shown(b)), t, b) for t, b, _ in pairs)
    print(f"{look:6}lowest contrast {lowest[0]:.2f}  {lowest[1]} on {lowest[2]}")
    for t, b, need in pairs:
        if contrast(shown(t), shown(b)) < need:
            bad += 1
            print("   too low:", t, shown(t), "on", b, shown(b), f"{contrast(shown(t), shown(b)):.2f}")
sys.exit(bad and f"{bad} pairs are hard to read")
