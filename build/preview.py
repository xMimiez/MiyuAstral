"""Write preview.html: a mock-up of a Discord chat with the theme's colours and the built fonts."""
import base64
import io
import tomllib
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).parent.parent
FONTS = ROOT / "bundles/miyu/font-pack/fonts"
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()


def woff(p):
    font, out = TTFont(p), io.BytesIO()
    font.flavor = "woff"
    font.save(out)
    return base64.b64encode(out.getvalue()).decode()


c = {k: "#" + v[2:] for k, v in tomllib.loads((ROOT / "bundles/miyu/theme.toml").read_text("utf-8"))["colors"].items()}
faces = "".join(f"@font-face{{font-family:Miyu;font-weight:{w};font-style:{s};src:url(data:font/woff;base64,{woff(FONTS / f)})}}"
                for w, s, f in ((400, "normal", "Miyu-Regular.ttf"), (500, "normal", "Miyu-Medium.ttf"),
                                (700, "normal", "Miyu-Bold.ttf"), (400, "italic", "Miyu-Italic.ttf")))
dark = dict(bg=c["FF1A1A1E"], bar=c["FF202024"], card=c["FF242429"], strong=c["FFFBFBFB"], text=c["FFEFEFF1"],
            muted=c["FF96979E"], link=c["FF4D96EE"], brand=c["FF5865F2"], mention=c["FFA9BBFF"], glow=.22)
light = dict(bg=c["FFFBFBFB"], bar=c["FFFBFBFB"], card="#FFFFFF", strong=c["FF28282D"], text=c["FF2E2E34"],
             muted=c["FF6C6D76"], link=c["FF006DD4"], brand=c["FF5865F2"], mention=c["FF2E3C88"], glow=.22)
MESSAGES = (
    ("mimi", "9:41 PM", "is <b>Miyu</b> up? i just did <i>/daily</i>", ""),
    ("Miyu", "9:41 PM", "You got <b>1,250 coins</b>. That is a 7 day streak!", "card"),
    ("juno", "9:42 PM", "<span class=at>@mimi</span> join us, link is <span class=ln>miyu.rocks</span>", ""),
    ("mimi", "9:43 PM", "omw, just fixing my wifi", ""),
)


def phone(k, label):
    rows = "".join(
        f"<div class=m><span class=av>{n[0].upper()}</span><div><div class=n>{n}<small>{t}</small></div>"
        + (f"<div class=card><p>{m}</p><span class=btn>Claim again tomorrow</span></div>" if card else f"<p>{m}</p>")
        + "</div></div>" for n, t, m, card in MESSAGES)
    style = ";".join(f"--{a}:{v}" for a, v in k.items())
    return (f"<figure><div class=ph style='{style}'><header># general</header><main>{rows}</main>"
            f"<footer><span>Message #general</span></footer></div><figcaption>{label}</figcaption></figure>")


html = f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Miyu for astral</title><style>{faces}
*{{box-sizing:border-box;margin:0}}body{{color:var(--foreground,#F6E4E9);font:400 16px/1.4 Miyu}}
.w{{max-width:820px;margin:auto}}h1{{font:700 clamp(80px,17vw,150px)/1.25 Miyu}}
.s{{font-size:clamp(17px,3.2vw,25px);color:var(--muted-foreground,#C9ABB7);margin-bottom:32px;overflow-wrap:anywhere}}.s b{{color:var(--foreground,#FFF1F4)}}
.p{{display:flex;flex-wrap:wrap;gap:28px;justify-content:center}}figure{{flex:0 1 370px;min-width:0}}figcaption{{text-align:center;color:var(--muted-foreground,#C9ABB7);margin-top:12px}}
.ph{{height:620px;border-radius:34px;overflow:hidden;display:flex;flex-direction:column;background:var(--bg);color:var(--text)}}
header{{background:var(--bar);color:var(--strong);font-weight:700;font-size:18px;padding:20px 22px 14px}}
main{{flex:1;padding:18px 16px;display:grid;gap:20px;align-content:end;background:url(data:image/png;base64,{b64(ROOT / "paws.png")}) center/cover,radial-gradient(circle at 80% 20%,rgb(220 154 166/var(--glow)),transparent 55%),radial-gradient(circle at 15% 75%,rgb(142 74 104/var(--glow)),transparent 50%)}}
.m{{display:flex;gap:12px}}.av{{flex:0 0 40px;height:40px;border-radius:50%;background:var(--brand);color:#fff;font-weight:700;display:grid;place-items:center}}
.n{{font-weight:700;color:var(--strong)}}small{{font-weight:400;color:var(--muted);margin-left:8px;font-size:12px}}
.card{{background:var(--card);border-radius:16px;padding:14px;margin-top:6px;display:grid;gap:12px}}.btn{{background:var(--brand);color:#fff;font-weight:700;border-radius:20px;padding:9px 16px;justify-self:start}}
.at{{background:rgb(220 154 166/.24);color:var(--mention);border-radius:5px;padding:0 4px;font-weight:500}}.ln{{color:var(--link)}}
footer{{background:var(--bar);padding:12px 16px 22px}}footer span{{display:block;background:var(--card);color:var(--muted);border-radius:22px;padding:10px 18px}}
</style><div class=w><h1>Miyu</h1><p class=s><b>Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz</b><br>0123456789 !?&amp;@#$% <i>just a little italic</i></p>
<div class=p>{phone(dark, "Discord's Dark theme")}{phone(light, "Discord's Light theme")}</div></div>"""
(Path(__file__).parent / "preview.html").write_text(html, "utf-8")