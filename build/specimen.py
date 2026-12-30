"""Draw the built fonts to a picture, to check them by eye."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FONTS = HERE.parent / "bundles" / "miyu" / "font-pack" / "fonts"
img = Image.new("RGB", (1700, 1500), "#150F13")
d = ImageDraw.Draw(img)
y = 20
for text, name, size in (
    ("Miyu", "Bold", 230),
    ("Wait, my Mimi just won 1,250 coins!", "Bold", 64),
    ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "Regular", 56),
    ("abcdefghijklmnopqrstuvwxyz", "Regular", 56),
    ("0123456789 !?&@#$%*()[]{}<>/ .,:;'\"-_+=", "Medium", 50),
    ("The quick brown fox jumps over the lazy dog, twice.", "Medium", 50),
    ("hey guys, is Miyu down? nvm it's my wifi lol", "Regular", 34),
    ("hey guys, is Miyu down? nvm it's my wifi lol", "Italic", 34),
    ("Voice Connected / Miyu Support", "BoldItalic", 50),
    ("ùúûü ÿý ìíîï ij Ŵ Ẃ Ṃ fi ffi ị Ǌ ǉ ñ ç ß Ł ğ ş ą ę į", "Medium", 50),
):
    f = ImageFont.truetype(str(FONTS / f"Miyu-{name}.ttf"), size)
    d.text((40, y), text, font=f, fill="#FFE9EE")
    y += round(size * 1.42)
img.save(sys.argv[1])
