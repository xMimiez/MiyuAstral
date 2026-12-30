"""Draw the Miyu icons: round pink lines like the font, with hearts, paws and cat ears.

python icons.py path/to/astral-design-docs [sheet.png]
"""
import io
import re
import sys
from pathlib import Path

import resvg_py
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent.parent
PACK = ROOT / "bundles" / "miyu" / "icon-pack"
SIZE = 72
W = 2.1  # line width, in the 24 x 24 grid all icons are drawn on

line = lambda d, w=W: f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
fill = lambda d: f'<path d="{d}" fill="url(#g)"/>'
dot = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#g)"/>'
ring = lambda x, y, r, w=W: f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="url(#g)" stroke-width="{w}"/>'
box = lambda x, y, w, h, r: line(f"M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r}a{r} {r} 0 0 1 -{r} {r}h-{w - 2 * r}a{r} {r} 0 0 1 -{r} -{r}v-{h - 2 * r}a{r} {r} 0 0 1 {r} -{r}z")


def heart_path(x, y, s):
    """A heart s wide with its middle at x, y."""
    p = lambda a, b: f"{x + a * s:.2f} {y + b * s:.2f}"
    return (f"M{p(0, .45)}C{p(-.12, .3)} {p(-.5, .1)} {p(-.5, -.17)}C{p(-.5, -.34)} {p(-.38, -.45)} {p(-.24, -.45)}"
            f"C{p(-.13, -.45)} {p(-.04, -.39)} {p(0, -.28)}C{p(.04, -.39)} {p(.13, -.45)} {p(.24, -.45)}"
            f"C{p(.38, -.45)} {p(.5, -.34)} {p(.5, -.17)}C{p(.5, .1)} {p(.12, .3)} {p(0, .45)}Z")


heart = lambda x, y, s: fill(heart_path(x, y, s))


def paw(x, y, s):
    toe = lambda a, b, r, t: (f'<ellipse cx="{x + a * s:.2f}" cy="{y + b * s:.2f}" rx="{.105 * s * r:.2f}" ry="{.15 * s * r:.2f}" '
                              f'transform="rotate({t} {x + a * s:.2f} {y + b * s:.2f})" fill="url(#g)"/>')
    p = lambda a, b: f"{x + a * s:.2f} {y + b * s:.2f}"
    pad = (f"M{p(0, -.03)}C{p(.17, -.03)} {p(.2, .13)} {p(.28, .22)}C{p(.38, .33)} {p(.28, .47)} {p(.15, .44)}"
           f"C{p(.05, .41)} {p(-.05, .41)} {p(-.15, .44)}C{p(-.28, .47)} {p(-.38, .33)} {p(-.28, .22)}C{p(-.2, .13)} {p(-.17, -.03)} {p(0, -.03)}Z")
    return fill(pad) + toe(-.16, -.3, 1, -8) + toe(.16, -.3, 1, 8) + toe(-.4, -.06, .92, -24) + toe(.4, -.06, .92, 24)


def cut(shape, hole):
    """The shape with a gap around whatever is drawn over it."""
    return (f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24"><rect width="24" height="24" fill="#fff"/>'
            f'{hole}</mask><g mask="url(#m)">{shape}</g>')


def slash(shape):
    d = "M4 20.5L20 3.5"
    return cut(shape, f'<path d="{d}" stroke="#000" stroke-width="6" stroke-linecap="round"/>') + line(d)


def badge(shape, mark):
    return cut(shape, '<circle cx="18.6" cy="18.4" r="5.8" fill="#000"/>') + mark


PLUS = line("M18.6 15.2v6.4M15.4 18.4h6.4")
MINUS = line("M15.4 18.4h6.4")
CROSS = line("M16.4 16.2l4.4 4.4M20.8 16.2l-4.4 4.4")
CHECK = line("M15.4 18.6l2.3 2.3 4-4.6")
WARN = line("M18.6 14.8v3.6") + dot(18.6, 21.4, 1.2)
LOCK = fill("M16.2 17.6h4.8a1 1 0 0 1 1 1v2.6a1 1 0 0 1-1 1h-4.8a1 1 0 0 1-1-1v-2.6a1 1 0 0 1 1-1z") + line("M17 17.4v-1a1.6 1.6 0 0 1 3.2 0v1", 1.3)
CLOCK = ring(18.6, 18.4, 3.6, 1.7) + line("M18.6 16.8v1.7h1.2", 1.4)
STAR = "M12 3.2l2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.8z"
SPARK = lambda x, y, r: fill(f"M{x} {y - r}q{r * .18} {r * .82} {r} {r}q-{r * .82} {r * .18} -{r} {r}q-{r * .18} -{r * .82} -{r} -{r}q{r * .82} -{r * .18} {r} -{r}z")

bubble = line("M12 3.6c5 0 8.6 3.4 8.6 7.9s-3.6 7.9-8.6 7.9c-1.4 0-2.7-.3-3.9-.8-1.2.9-2.9 1.6-4.6 1.6.8-1 1.3-2.2 1.4-3.4-1-1.4-1.5-3.2-1.5-5.3 0-4.5 3.6-7.9 8.6-7.9z")
bell = line("M12 3.4c-3.6 0-5.8 2.7-5.8 6.2 0 4-1.2 5.2-2 6.4-.5.8 0 1.6.9 1.6h13.8c.9 0 1.4-.8.9-1.6-.8-1.2-2-2.4-2-6.4 0-3.5-2.2-6.2-5.8-6.2z")
mic = box(8.7, 2.8, 6.6, 11.4, 3.3) + line("M5.2 11.4a6.8 6.8 0 0 0 13.6 0M12 18.2v3M9 21.2h6")
# Cat ears on the band.
phones = line("M4 15.4v-2.6a8 8 0 0 1 16 0v2.6") + line("M5.2 8.4L5 3.4l4 2M18.8 8.4L19 3.4l-4 2") + fill("M3 14.6a1.6 1.6 0 0 1 1.6-1.6h1.2A1.7 1.7 0 0 1 7.5 14.700v4.600A1.700 1.700 0 0 1 5.800 21h-.3A2.500 2.500 0 0 1 3 18.500z") + fill("M21 14.6a1.6 1.6 0 0 0-1.600-1.600h-1.200a1.700 1.700 0 0 0-1.700 1.700v4.600a1.700 1.700 0 0 0 1.700 1.700h.3A2.500 2.500 0 0 0 21 18.500z")
video = box(2.8, 6, 12.4, 12, 3.2) + line("M15.4 10.800l4.200-2.600a1 1 0 0 1 1.500.9v5.800a1 1 0 0 1-1.500.9l-4.200-2.600")
speaker = line("M12.400 5.200v13.600a.8.8 0 0 1-1.300.6L6.800 15.800H4.600a1.500 1.500 0 0 1-1.500-1.500V9.700a1.500 1.500 0 0 1 1.500-1.500h2.200l4.300-3.600a.8.8 0 0 1 1.300.6z")
waves = line("M16 9.200a4 4 0 0 1 0 5.600M18.800 6.400a8 8 0 0 1 0 11.200")
hash_ = line("M9.600 4L7.400 20M16.600 4l-2.200 16M4.600 9h15.600M3.800 15h15.600")
person = ring(12, 7.6, 4.1) + line("M4.400 20.400c.4-4.200 3.400-6.400 7.600-6.400s7.200 2.200 7.600 6.400")
horn = line("M19 4.200v13.600L8.400 14.600H5.600A2.200 2.200 0 0 1 3.400 12.400V9.600a2.200 2.200 0 0 1 2.200-2.200h2.800zM7.400 15v3.200a2.200 2.200 0 0 0 4.400 0v-2.400")
talk = line("M9.600 3.600c3.600 0 6.200 2.300 6.200 5.400s-2.600 5.400-6.200 5.400c-.8 0-1.500-.1-2.200-.3-1 .7-2.200 1.200-3.600 1.200.6-.8 1-1.700 1.100-2.600C3.900 11.700 3.400 10.500 3.400 9c0-3.100 2.600-5.400 6.200-5.400z") + line("M18.600 10.400c1.300.9 2 2.200 2 3.900 0 1.200-.4 2.200-1.200 3.100.1.800.5 1.600 1 2.300-1.200 0-2.300-.4-3.200-1-2.300.6-4.900.1-6.400-1.300")
reel = line("M7.200 5.200h9.600M7.200 18.800h9.600M8.600 5.400c-.6 4 .6 9 0 13.200M15.400 5.400c.6 4-.6 9 0 13.200M8.800 9.600l6.400-1.200M8.900 12.900l6.300-1.200M8.900 16.100l6.300-1.200")
picture = box(3.4, 3.8, 17.2, 16.4, 4) + heart(8.6, 9.2, 4.2) + line("M4 17.200l4.400-3.600 3 2.400 4-4.200 4.800 4.800")
clip = line("M19.600 11.200l-7.700 7.700a5 5 0 0 1-7.100-7.100l8.100-8.100a3.400 3.400 0 0 1 4.800 4.800l-8 8a1.700 1.700 0 0 1-2.400-2.400l7.200-7.200")
chain = line("M10 14a4 4 0 0 0 5.700 0l3.600-3.600a4 4 0 0 0-5.700-5.700l-1.400 1.400M14 10a4 4 0 0 0-5.700 0l-3.600 3.600a4 4 0 0 0 5.700 5.700l1.400-1.400")
mark = line("M7.600 3.600h8.800a2 2 0 0 1 2 2v14.200l-6.400-4.200-6.400 4.200V5.600a2 2 0 0 1 2-2z")
eye = line("M2.800 12c2-3.900 5.300-6 9.200-6s7.200 2.100 9.200 6c-2 3.900-5.300 6-9.200 6s-7.200-2.100-9.200-6z")
date = box(3.6, 5, 16.8, 15.400, 4) + line("M8 3v3.600M16 3v3.600M4 9.800h16")
folder = line("M3.400 7a2.400 2.400 0 0 1 2.400-2.400h3.400l2.400 2.600h6.600A2.400 2.400 0 0 1 20.600 9.600v7.600a2.400 2.400 0 0 1-2.400 2.400H5.800a2.400 2.400 0 0 1-2.400-2.400z")
shield = line("M12 3.200l7.400 2.600v5.600c0 4.400-3 7.600-7.400 9.400-4.400-1.800-7.400-5-7.400-9.400V5.800z")
cat = line("M4.600 11.600V4.800L9 7c1-.3 2-.4 3-.4s2 .1 3 .4l4.400-2.200v6.800c.4.700.6 1.500.6 2.300 0 3.900-3.500 6.500-8 6.500s-8-2.600-8-6.500c0-.8.2-1.600.6-2.300z") + dot(8.7, 12.600, 1.25) + dot(15.3, 12.600, 1.25) + line("M9.400 15.600c.8 1 2 1 2.600 0 .6 1 1.800 1 2.600 0", 1.5)
house = line("M4.400 10.800L12 4l7.600 6.800v7.400a2.200 2.200 0 0 1-2.200 2.200H6.600a2.200 2.200 0 0 1-2.200-2.200z")
padlock = box(4.8, 10.4, 14.4, 10, 3.2) + heart(12, 15.5, 4.6)
screen = box(3, 4, 18, 12.400, 3.4) + line("M12 16.600v3.800M8.400 20.400h7.200")
pencil = line("M15.600 4.800a2.500 2.500 0 0 1 3.600 3.600L8.200 19.400 3.800 20.200l.8-4.400zM13.400 7l3.600 3.600")
tray = box(3.6, 3.8, 16.8, 16.400, 4) + line("M4 13h3.800c.8 0 1.200.5 1.500 1.200.5 1 1.300 1.600 2.700 1.600s2.200-.6 2.700-1.600c.3-.7.7-1.200 1.500-1.200H20")
sheet = line("M7 3.400h6.600l5 5V18a2.600 2.600 0 0 1-2.600 2.600H7.800A2.600 2.600 0 0 1 5.200 18V5.200A1.800 1.800 0 0 1 7 3.400zM13.400 3.800v3a2 2 0 0 0 2 2h3")
party = line("M8.200 9.600l6.200 6.200-8.600 4.200a1.300 1.300 0 0 1-1.800-1.800zM12.400 7.600c.8-1.400.8-2.800 0-4.200M16.400 11.600c1.400-.8 2.800-.8 4.200 0") + heart(17.6, 6.200, 4.6)
stage = dot(12, 11.6, 2.5) + line("M7.6 20.4c.3-2.600 1.900-4 4.400-4s4.100 1.400 4.400 4M7.400 15a6 6 0 1 1 9.200 0M4.400 17.4a9.600 9.600 0 1 1 15.200 0")
gear = line("M12 2.900c1.500 0 1.700 1.700 2.900 2.200s2.500-.6 3.600.4-.1 2.400.4 3.600 2.200 1.400 2.200 2.900-1.700 1.700-2.200 2.900.6 2.500-.4 3.600-2.400-.1-3.600.4-1.400 2.200-2.900 2.200-1.700-1.700-2.900-2.200-2.500.6-3.600-.4.1-2.400-.4-3.600S2.900 13.500 2.900 12s1.700-1.700 2.200-2.900-.6-2.500.4-3.600 2.400.1 3.600-.4 1.400-2.200 2.900-2.200z")
stub = line("M4 7.400A1.800 1.800 0 0 1 5.800 5.600h12.400A1.800 1.800 0 0 1 20 7.400v2.400a2.300 2.300 0 0 0 0 4.500v2.300a1.800 1.800 0 0 1-1.800 1.800H5.800A1.800 1.800 0 0 1 4 16.600v-2.300a2.300 2.300 0 0 0 0-4.500z")

ICONS = {
    "activities": line("M9 14.800c-1.600-1.600 1-6.600 3.400-9C15 3.400 18.400 3.200 20.600 3.400c.2 2.200 0 5.600-2.400 8.200-2.400 2.400-7.600 4.800-9.200 3.200zM9.400 9.400H6L3.800 12.200l4 .8M14.600 14.600V18l-2.800 2.200-.8-4M6.400 16.400c-1.600.4-2 2-2.200 3.400 1.400-.2 3-.6 3.400-2.200") + heart(15.400, 8.8, 3.8),
    "announcements": horn + heart(14.2, 11, 3.8),
    "apps": box(3.6, 3.6, 7, 7, 2.4) + heart(16.900, 7.200, 8.200) + box(3.6, 13.4, 7, 7, 2.4) + ring(16.900, 16.900, 3.500),
    "attachment": clip,
    "at": ring(12, 12, 3.7) + line("M15.700 8.400v4.400a2.500 2.500 0 0 0 5 0V12a8.700 8.700 0 1 0-3.500 7"),
    "bell": bell + heart(12, 20.6, 4.4),
    "bell_slash": slash(bell + heart(12, 20.6, 4.4)),
    "bookmark": mark + heart(12, 9.200, 5.4), "bookmark_outline": mark,
    "boost_gem": line("M12 2.800l6 4.800v8.800l-6 4.800-6-4.800V7.600z") + heart(12, 12.200, 6),
    "calendar": date + heart(12, 15.2, 5.4), "calendar_plus": badge(date, PLUS), "calendar_minus": badge(date, MINUS),
    "camera": line("M8.400 6.200l1.200-1.800h4.800l1.200 1.800h2.200a3 3 0 0 1 3 3v7.600a3 3 0 0 1-3 3H6.200a3 3 0 0 1-3-3V9.200a3 3 0 0 1 3-3z") + ring(12, 13, 3.5),
    "chat": bubble + heart(12, 11.8, 7), "chat_dots": bubble + dot(8, 11.6, 1.3) + dot(12, 11.6, 1.3) + dot(16, 11.6, 1.3),
    "chat_plus": badge(bubble, PLUS), "chat_check": badge(bubble, CHECK), "chat_x": badge(bubble, CROSS), "chat_warning": badge(bubble, WARN),
    "chat_smile": bubble + dot(9, 9.800, 1.2) + dot(15, 9.800, 1.2) + line("M8.600 13.400c1.800 2 5 2 6.800 0", 1.7),
    "clock": ring(12, 12, 8.700) + line("M12 7v5.200l3.400 2"),
    "compass": ring(12, 12, 8.700) + line("M15.600 8.400l-2 5.200-5.200 2 2-5.200z"),
    "copy": box(8, 8, 12.4, 12.4, 3.4) + line("M4.600 15.200A2.600 2.600 0 0 1 3.600 13V6.800a3.200 3.200 0 0 1 3.200-3.200H13c.9 0 1.700.4 2.200 1"),
    "crown": line("M4.400 16.600L3 8l5 3.600L12 5l4 6.600L21 8l-1.400 8.600zM5.600 20.200h12.800"),
    "door_exit": line("M13.400 20.400H7A2.400 2.400 0 0 1 4.600 18V6A2.400 2.400 0 0 1 7 3.600h6.400M10.600 12h9.800M17 8.400l3.600 3.600-3.600 3.600"),
    "download": line("M12 3.600v11M7.600 10.600L12 15l4.400-4.400M4 17.400v.8a2.400 2.400 0 0 0 2.400 2.400h11.200a2.400 2.400 0 0 0 2.400-2.400v-.8"),
    "envelope": box(3, 5, 18, 14, 3.4) + line("M4 7.200l6.400 5.200a2.600 2.600 0 0 0 3.200 0L20 7.200"),
    "eye": eye + heart(12, 12.200, 6), "eye_slash": slash(eye + heart(12, 12.200, 6)),
    "file": sheet + heart(11.900, 14.4, 5.6),
    "folder": folder + heart(12, 13.6, 5.4), "folder_plus": badge(folder, PLUS),
    "forum": talk, "forum_lock": badge(talk, LOCK), "forum_warning": badge(talk, WARN),
    "friends": ring(9, 8.2, 3.6) + line("M2.600 19.800c.3-3.800 2.800-5.800 6.400-5.800s6.100 2 6.400 5.800") + heart(18.4, 8.200, 6),
    "game_controller": line("M7.600 6.400h8.800c2.800 0 4 2 4.600 5l.6 4.400c.3 2.600-2.700 3.600-4.200 1.600l-1.600-2.200H8.200l-1.600 2.200c-1.500 2-4.500 1-4.200-1.600l.6-4.400c.6-3 1.800-5 4.600-5zM8 9.200v3.400M6.300 10.900h3.400") + heart(15.900, 10.900, 4.2),
    "gif": box(3, 5, 18, 14, 4) + line("M9.400 10.200a2.200 2.200 0 1 0 .2 3.400v-1.200H8.400M12.600 9.800v4.600M15.400 14.400V9.800h2.600M15.400 12.200h2.200", 1.6),
    "gift": line("M5 12v6a2.400 2.400 0 0 0 2.400 2.400h9.200A2.400 2.400 0 0 0 19 18v-6M4.600 8.200h14.800a1.200 1.200 0 0 1 1.200 1.200v1.400a1.200 1.200 0 0 1-1.200 1.200H4.600a1.200 1.200 0 0 1-1.200-1.200V9.400a1.200 1.200 0 0 1 1.200-1.200zM12 8.200v12") + line("M12 8c-.4-1.200-4.800-1.600-4.800-3.600 0-2 3.600-2.200 4.800.6 1.200-2.800 4.800-2.600 4.800-.6 0 2-4.400 2.400-4.800 3.600z", 1.9),
    "globe_earth": ring(12, 12, 8.700) + line("M3.600 12h16.800M12 3.400c-4.400 4.800-4.400 12.400 0 17.200 4.400-4.800 4.400-12.400 0-17.200z"),
    "group": ring(9, 8.2, 3.6) + line("M2.600 19.800c.3-3.800 2.800-5.800 6.400-5.800s6.100 2 6.400 5.800M15.600 4.900a3.600 3.600 0 0 1 0 6.600M18 14.600c2.100.8 3.300 2.600 3.500 5.200"),
    "hashmark": hash_, "text": hash_, "text_lock": badge(hash_, LOCK), "text_warning": badge(hash_, WARN),
    "headphones": phones, "headphones_slash": slash(phones), "headphones_deny": slash(phones),
    "heart": heart(12, 12.600, 19), "heart_outline": line(heart_path(12, 12.600, 17.400)),
    "home": house + heart(12, 14.400, 6.4),
    "id_card": box(3, 5, 18, 14, 3.4) + heart(8.400, 12, 5.4) + line("M14 10h3.800M14 14h3.800"),
    "image": picture, "images": box(6.6, 3.4, 14, 13.4, 3.6) + heart(11, 7.800, 3.6) + line("M7.400 14.400l3.400-2.800 2.600 2 3-3.200 3.600 3.400M3.400 8.400V17a3.600 3.600 0 0 0 3.600 3.600h9.400"),
    "image_plus": badge(picture, PLUS), "image_lock": badge(picture, LOCK), "image_warning": badge(picture, WARN),
    "inbox": tray,
    "key": ring(8, 16, 4.400) + line("M11.200 12.800l8.600-8.600M16 8l3 3"),
    "lightbulb": line("M9.200 17.400c0-2.400-3.200-3.800-3.200-7.800a6 6 0 0 1 12 0c0 4-3.200 5.400-3.200 7.800zM10 20.800h4") + heart(12, 9.800, 5),
    "link": chain, "link_plus": badge(chain, PLUS),
    "lock": padlock + line("M8 10.200V7.600a4 4 0 0 1 8 0v2.600"), "lock_unlocked": padlock + line("M8 10.200V7.600a4 4 0 0 1 7.600-1.700"),
    "magnifying_glass": ring(10.6, 10.6, 6.900) + line("M15.800 15.800l4.600 4.600") + heart(10.6, 10.900, 5.4),
    "microphone": mic, "microphone_slash": slash(mic), "microphone_deny": slash(mic),
    "more_horizontal": dot(5, 12, 2.1) + dot(12, 12, 2.1) + dot(19, 12, 2.1),
    "more_vertical": dot(12, 5, 2.1) + dot(12, 12, 2.1) + dot(12, 19, 2.1),
    "music": line("M9 17.400V6l10-2.400v11.400") + dot(6.700, 17.600, 3.100) + dot(16.700, 15.200, 3.100),
    "nature": paw(12, 12, 20), "paw_print": paw(12, 12, 20),
    "nitro_wheel": ring(14, 12, 6.600) + heart(14, 12.300, 5.600) + line("M2.800 6.200h6.400M3.600 10.200h2.800M5 14.200h1.800"),
    "paint_palette": line("M12 3.400c-5 0-8.800 3.800-8.800 8.600s3.800 8.600 8.400 8.600c1.500 0 2.200-1 2-2.200-.3-1.700.6-2.800 2.200-2.800h2.200c1.700 0 2.800-1.300 2.800-3.200 0-5-3.800-9-8.800-9z") + dot(7.600, 12, 1.4) + dot(10, 7.800, 1.4) + dot(14.8, 7.800, 1.4),
    "pencil": pencil,
    "phone": line("M7.200 3.800l2.200 4.400-2 2c1 2.800 3.600 5.400 6.400 6.400l2-2 4.400 2.200c.2 2.400-1.600 4-3.800 3.800C9.600 20 4 14.400 3.400 7.600 3.200 5.400 4.800 3.600 7.200 3.800z"),
    "pin": line("M14.400 3.600l6 6-2 .8-3 3c.4 2-.2 3.600-1.400 4.800L5.800 10c1.200-1.200 2.800-1.800 4.800-1.400l3-3zM9.800 14.200l-6 6"),
    "polls": line("M4.600 5.600h14.800M4.600 12h8M4.600 18.400h11.400", 3.4),
    "puzzle_piece": line("M9 5.800a2.400 2.400 0 1 1 4.800 0h3.600a1.600 1.600 0 0 1 1.600 1.600V11a2.400 2.400 0 1 0 0 4.800v3a1.600 1.600 0 0 1-1.600 1.600H5.600A1.600 1.600 0 0 1 4 18.800V7.400a1.600 1.600 0 0 1 1.600-1.600z"),
    "quests": ring(12, 9.200, 6) + heart(12, 9.500, 5.6) + line("M8.400 14.400L7 21l5-2.400 5 2.400-1.400-6.600"),
    "reaction": cat, "sticker": line("M13.600 20.400H7.400a3.800 3.800 0 0 1-3.800-3.800V7.400a3.800 3.800 0 0 1 3.800-3.800h9.200a3.800 3.800 0 0 1 3.800 3.800v6.200zM13.600 20.200v-3.400a3.200 3.200 0 0 1 3.200-3.200h3.400") + dot(9, 9, 1.25) + dot(15, 9, 1.25) + line("M8.400 12.400c.8 1 1.800 1.500 3 1.600", 1.6),
    "super_reaction": cut(cat, '<circle cx="19.600" cy="4.600" r="5.200" fill="#000"/>') + SPARK(19.6, 4.6, 4),
    "robot": box(4, 8, 16, 11.6, 4) + line("M12 7.800V4.800M2 13v2M22 13v2") + heart(12, 3.6, 3.6) + dot(9, 13.200, 1.4) + dot(15, 13.200, 1.4) + line("M10 16.400h4", 1.5),
    "screen": screen, "screen_stream": screen + heart(12, 10.400, 6), "screen_x": screen + line("M9.800 8l4.400 4.400M14.200 8l-4.400 4.400"), "screen_arrow": screen + line("M12 13V7.600M9.600 9.800L12 7.400l2.400 2.400"),
    "server": line("M3.600 11.600L9 7l5.400 4.600v8.800H3.600zM11.400 6.200V3.600h9v16.800h-3") + heart(9, 15.4, 4.6),
    "settings": gear + heart(12, 12.300, 6),
    "share": line("M12 14.600V3.800M7.800 7.800L12 3.600l4.200 4.200M4 13.400v4.200a2.800 2.800 0 0 0 2.800 2.800h10.400a2.800 2.800 0 0 0 2.800-2.800v-4.200"),
    "shield": shield + heart(12, 11.600, 6.600), "shield_lock": badge(shield, LOCK), "shield_user": shield + dot(12, 9.4, 2.1) + line("M8.600 15.200c.5-1.700 1.700-2.400 3.400-2.400s2.900.7 3.400 2.400", 1.7),
    "shop": line("M4.800 11.800V18a2.400 2.400 0 0 0 2.400 2.400h9.600a2.400 2.400 0 0 0 2.400-2.400v-6.200M5.600 3.800h12.800l2 4.800a2.800 2.800 0 0 1-5.600.4 2.800 2.800 0 0 1-5.600 0 2.800 2.800 0 0 1-5.600-.4z") + heart(12, 16, 5),
    "soundboard": party, "soundboard_slash": badge(party, CROSS),
    "sparkles": SPARK(9.600, 13.600, 7.400) + heart(18, 5.800, 6),
    "stage": stage, "stage_lock": badge(stage, LOCK),
    "star": line(STAR) + fill(STAR), "star_outline": line(STAR),
    "tag": line("M4 5.600A1.600 1.600 0 0 1 5.600 4h6l8.400 8.400a1.800 1.800 0 0 1 0 2.500l-5.100 5.100a1.800 1.800 0 0 1-2.500 0L4 11.600z") + heart(8.700, 8.900, 4),
    "thread": reel, "thread_lock": badge(reel, LOCK), "thread_plus": badge(reel, PLUS), "thread_minus": badge(reel, MINUS),
    "ticket": stub + heart(12, 12.200, 5.6),
    "trash": line("M4.600 6.800h14.800M9 6.600V5a1.600 1.600 0 0 1 1.600-1.600h2.800A1.600 1.600 0 0 1 15 5v1.600M6.200 7l.8 11.400a2.200 2.200 0 0 0 2.200 2h5.600a2.200 2.200 0 0 0 2.200-2L17.800 7") + heart(12, 13.600, 5),
    "trophy": line("M7.400 3.800h9.200v6.400a4.600 4.600 0 0 1-9.200 0zM7.200 5.600H3.800c0 3 1.200 5 3.800 5.400M16.800 5.600h3.400c0 3-1.200 5-3.800 5.400M12 15v5.200M8.400 20.400h7.200"),
    "user": person, "user_circle": ring(12, 12, 8.900) + ring(12, 9.800, 2.700) + line("M6.800 18.400c.8-2.600 2.700-3.800 5.200-3.800s4.400 1.200 5.200 3.800"),
    "user_plus": badge(person, PLUS), "user_minus": badge(person, MINUS), "user_check": badge(person, CHECK), "user_clock": badge(person, CLOCK),
    "video": video + heart(9, 12.200, 5), "video_slash": slash(video), "video_deny": slash(video),
    "voice_normal": speaker + waves, "voice_low": speaker + line("M16 9.200a4 4 0 0 1 0 5.600"),
    "voice_lock": badge(speaker + waves, LOCK), "voice_warning": badge(speaker + waves, WARN), "voice_x": speaker + line("M16.400 9.800l4.400 4.400M20.800 9.800l-4.400 4.400"),
    "wallet": line("M18.600 7.600V6A2.200 2.200 0 0 0 16.400 3.800H6a2.600 2.600 0 0 0 0 5.200h12.200a2.400 2.400 0 0 1 2.400 2.400v6.600a2.400 2.400 0 0 1-2.400 2.400H6A2.600 2.600 0 0 1 3.400 17.800V6.400") + heart(16, 14.800, 4),
    "waveform": line("M4 10v4M8 7v10M12 3.800v16.400M16 7v10M20 10v4"), "waveform_slash": slash(line("M4 10v4M8 7v10M12 3.800v16.400M16 7v10M20 10v4")),
    "widgets": box(3.6, 3.6, 7, 7, 2.4) + box(13.4, 3.6, 7, 7, 2.4) + box(3.6, 13.4, 7, 7, 2.4) + heart(16.900, 17.200, 8.200),
}

# Ticks and pluses often sit on the theme's rose buttons, where plain pink would vanish: pale with a dark edge shows anywhere.
lit = lambda d, w=W: (f'<path d="{d}" fill="none" stroke="#8A324D" stroke-width="{w + 1.6}" stroke-linecap="round" stroke-linejoin="round"/>'
                      f'<path d="{d}" fill="none" stroke="#FFDCE4" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
disc = lambda d, extra="": cut(dot(12, 12, 10.4), f'<g fill="none" stroke="#000" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="{d}"/></g>{extra}')
hole = lambda x, y, r=1.4: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#000"/>'
spin = lambda body, angle: f'<g transform="rotate({angle} 12 12)">{body}</g>'
TICK_L, TICK_S = "M3.600 12.600l5.400 5.200L20.400 6.400", "M6 12.400l3.900 3.800L18 8.200"
PLUS_L, PLUS_M, PLUS_S = "M12 3.600v16.800M3.600 12h16.800", "M12 5.400v13.200M5.400 12h13.200", "M12 6.600v10.800M6.600 12h10.800"
X_L, X_S = "M4.800 4.800l14.400 14.400M19.200 4.800L4.800 19.200", "M6.800 6.800l10.400 10.400M17.200 6.800L6.800 17.200"

for turn, side in enumerate(("up", "right", "down", "left")):
    ICONS[f"arrow_large_{side}"] = spin(line("M12 20V4.400M4.800 11.200L12 4l7.200 7.200"), turn * 90)
    ICONS[f"arrow_small_{side}"] = spin(line("M12 18.600V6.200M7 10.800l5-5 5 5"), turn * 90)
    ICONS[f"chevron_large_{side}"] = spin(line("M4.600 15.600L12 8.200l7.400 7.400"), turn * 90)
    ICONS[f"chevron_small_{side}"] = spin(line("M7 14.400l5-5 5 5"), turn * 90)
ICONS |= {
    "arrow_angle_left_up": line("M8 3.600L3.600 8 8 12.400M4 8h8.400a6.400 6.400 0 0 1 6.400 6.400v5.800"),
    "arrow_angle_right_up": line("M16 3.600L20.400 8 16 12.400M20 8h-8.400a6.400 6.400 0 0 0-6.400 6.400v5.800"),
    "arrows_left_right": line("M7.200 3.400L3.400 7.200 7.200 11M3.800 7.200h16.400M16.800 13l3.800 3.800-3.800 3.800M20.200 16.800H3.800"),
    "arrows_up_down": line("M3.400 7.200l3.800-3.800L11 7.200M7.200 3.800v16.400M13 16.800l3.800 3.800 3.800-3.800M16.800 20.200V3.800"),
    "double_chevron_small_right": line("M6 6.800l5.200 5.200L6 17.200M12.800 6.800L18 12l-5.200 5.200"),
    "link_external_medium": line("M5 19L18.600 5.400M9 5h10v10"), "link_external_small": line("M6 18L17.400 6.600M9.600 6.200h8.200v8.200"),
    "undo": line("M3.600 7v6.400H10M4 13c4-5.200 11.800-5.600 16.400 1.400"), "redo": line("M20.400 7v6.400H14M20 13C16 7.800 8.200 7.400 3.600 14.400"),
    "retry": line("M19.800 3.600v5.200h-5.200M19.400 8.600A8.400 8.400 0 1 0 20.400 12.600"),
    "refresh": line("M20 3.600v5h-5M4.200 10A8.200 8.200 0 0 1 19.600 8.400M4 20.400v-5h5M19.800 14A8.200 8.200 0 0 1 4.400 15.600"),
    "x_large": line(X_L), "x_large_bold": line(X_L, 3.2), "x_small": line(X_S), "x_small_bold": line(X_S, 3.2),
    "checkmark_large": lit(TICK_L), "checkmark_large_bold": lit(TICK_L, 2.9), "checkmark_small": lit(TICK_S), "checkmark_small_bold": lit(TICK_S, 2.9),
    "double_checkmark": lit("M2.800 13l3.800 3.800M8.600 13l3.800 3.800L21 8.200"),
    "plus_large": lit(PLUS_L), "plus_medium": lit(PLUS_M), "plus_small": lit(PLUS_S),
    "circle_check": disc("M7.400 12.400l3.200 3.100 6-6.300"), "circle_plus": disc("M12 7.400v9.200M7.400 12h9.200"), "circle_minus": disc("M7.400 12h9.200"),
    "circle_x": disc("M8.600 8.600l6.800 6.800M15.400 8.600l-6.800 6.800"), "circle_error": disc("M12 6.800v6", hole(12, 16.8)),
    "circle_information": disc("M12 11.400v5.800", hole(12, 7.4)), "circle_question": disc("M9.200 9.400a2.900 2.900 0 1 1 4.400 2.500c-1 .6-1.600 1.100-1.600 2.100", hole(12, 17.4)),
    "circle_play": cut(dot(12, 12, 10.4), '<path d="M10 8.400l5.800 3.600-5.800 3.600z" fill="#000" stroke="#000" stroke-width="1.6" stroke-linejoin="round"/>'),
}
ALIASES = {"bell_z": "bell", "announcements_lock": "announcements", "announcements_warning": "announcements",
           "pencil_sparkle": "pencil", "new_user_simple": "user", "shop_sparkle": "shop", "boost_gem_outline": "boost_gem"}


def svg(body, top="#E3879C", bottom="#C75F7B"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{SIZE}" height="{SIZE}"><defs>'
            f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="2" x2="0" y2="22"><stop stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs>{body}</svg>')


def main():
    known = set(re.findall(r"`ic_mana_(\w+)`", (Path(sys.argv[1]) / "docs/reference/icon-names.md").read_text("utf-8")))
    assert not (set(ICONS) | set(ALIASES)) - known, (set(ICONS) | set(ALIASES)) - known
    assert set(ALIASES.values()) <= set(ICONS) and not set(ALIASES) & set(ICONS)
    out = PACK / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    pictures = {}
    for name, body in ICONS.items():
        data = bytes(resvg_py.svg_to_bytes(svg_string=svg(body)))
        img = Image.open(io.BytesIO(data)).convert("RGBA")
        left, top, right, bottom = img.getbbox()
        assert img.size == (SIZE, SIZE) and min(left, top, SIZE - right, SIZE - bottom) >= 1, (name, img.getbbox())
        (out / f"ic_mana_{name}@3x.png").write_bytes(data)
        pictures[name] = img
    (PACK / "manifest.toml").write_text(
        'id = "miyu"\nname = "Miyu"\nversion = "0.0.3"\ndescription = "Round pink icons with hearts, paws and cat ears."\n\n'
        '[[authors]]\nname = "xMimiez"\nid = "0"\n\n[aliases]\n'
        + "".join(f'ic_mana_{a} = "ic_mana_{b}"\n' for a, b in ALIASES.items()), "utf-8", newline="\n")
    print(len(ICONS), "icons,", len(ALIASES), "aliases")

    if len(sys.argv) > 2:
        cols, cell = 14, 104
        rows = -(-len(pictures) // cols)
        sheet = Image.new("RGB", (cols * cell, rows * cell), "#150F13")
        d, f = ImageDraw.Draw(sheet), ImageFont.load_default(10)
        for i, (name, img) in enumerate(pictures.items()):
            x, y = i % cols * cell, i // cols * cell
            sheet.paste(img, (x + 16, y + 6), img)
            d.text((x + cell / 2, y + 86), name[:17], fill="#C9ABB7", font=f, anchor="mt")
        sheet.save(sys.argv[2])


if __name__ == "__main__":
    main()
