#!/usr/bin/env python3
"""Valley Pawn motion samples: 1080x1920, 30 fps, brand palette (vp-brand-studio)."""
import math, random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
NAVY, GOLD, IVORY = (15, 26, 46), (176, 138, 62), (244, 237, 224)
GOLD_HI = (214, 176, 98)
HERE = os.path.dirname(os.path.abspath(__file__))
PF, IN = f"{HERE}/fonts/PlayfairDisplay.ttf", f"{HERE}/fonts/Inter.ttf"


def font(path, size, wght):
    f = ImageFont.truetype(path, size)
    axes = f.get_variation_axes()
    vals = []
    for a in axes:
        nm = a["name"]
        nm = nm.decode() if isinstance(nm, bytes) else nm
        if "eight" in nm:
            vals.append(wght)
        elif "ptical" in nm:
            vals.append(min(max(size, a["minimum"]), a["maximum"]))
        else:
            vals.append(a["default"])
    f.set_variation_by_axes(vals)
    return f


def text_layer(txt, f, color, tracking=0):
    w = int(sum(f.getlength(c) + tracking for c in txt)) + 8
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (max(w, 1), asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tracking == 0:
        d.text((4, 4), txt, font=f, fill=color + (255,))
    else:
        x = 4
        for c in txt:
            d.text((x, 4), c, font=f, fill=color + (255,))
            x += f.getlength(c) + tracking
    return im


def wrap(txt, f, maxw):
    lines, cur = [], ""
    for word in txt.split():
        t = (cur + " " + word).strip()
        if f.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def put(canvas, layer, x, y, a=1.0):
    if a <= 0.003:
        return
    if a < 0.997:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    canvas.alpha_composite(layer, (int(round(x)), int(round(y))))


# ---------- background + drifting lights ----------
def make_bg():
    im = Image.new("RGB", (W // 4, H // 4), NAVY)
    px = im.load()
    for y in range(H // 4):
        for x in range(W // 4):
            dx, dy = (x - W / 8) / (W / 8), (y - H * 0.105) / (H / 5)
            g = max(0.0, 1 - math.hypot(dx, dy) * 0.62)
            px[x, y] = tuple(int(c + (38 - c * 0.2) * g * 0.55) for c in NAVY)
    return im.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40)).convert("RGBA")


def glow_sprite(r, color):
    s = r * 6
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=color + (255,))
    halo = im.filter(ImageFilter.GaussianBlur(r * 0.9))
    halo.alpha_composite(im.filter(ImageFilter.GaussianBlur(max(1, r * 0.18))))
    return halo


class Lights:
    def __init__(self, seed, n=42):
        rnd = random.Random(seed)
        self.sprites = {r: glow_sprite(r, GOLD_HI) for r in (5, 8, 12, 18)}
        self.p = [dict(x=rnd.uniform(0, W), y=rnd.uniform(0, H), r=rnd.choice((5, 5, 8, 8, 12, 18)),
                       vy=rnd.uniform(10, 34), ph=rnd.uniform(0, 6.28), sp=rnd.uniform(0.6, 1.7),
                       sway=rnd.uniform(8, 26), base=rnd.uniform(0.10, 0.34)) for _ in range(n)]

    def draw(self, canvas, t):
        for p in self.p:
            y = (p["y"] - p["vy"] * t) % (H + 120) - 60
            x = p["x"] + math.sin(t * 0.5 + p["ph"]) * p["sway"]
            a = p["base"] * (0.55 + 0.45 * math.sin(t * p["sp"] + p["ph"]))
            sp = self.sprites[p["r"]]
            put(canvas, sp, x - sp.width / 2, y - sp.height / 2, max(0.0, a))


# ---------- line icons (drawn 4x, downsampled) ----------
def _icon(draw_fn, size=400):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im), S)
    return im.resize((size, size), Image.LANCZOS)


def icon_tree():
    def f(d, S):
        g, w = GOLD + (255,), int(S * 0.016)
        cx = S / 2
        for top, half, bot in ((0.16, 0.17, 0.40), (0.30, 0.25, 0.60), (0.46, 0.33, 0.82)):
            d.line([(cx, S * top), (cx - S * half, S * bot), (cx + S * half, S * bot), (cx, S * top)], fill=g, width=w, joint="curve")
        d.rectangle((cx - S * 0.035, S * 0.82, cx + S * 0.035, S * 0.93), outline=g, width=w)
        r = S * 0.05
        pts = [(cx + r * (1 if i % 2 == 0 else 0.42) * math.sin(i * math.pi / 5), S * 0.12 - r * (1 if i % 2 == 0 else 0.42) * math.cos(i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=GOLD_HI + (255,))
        for x, y in ((0.44, 0.34), (0.57, 0.50), (0.40, 0.55), (0.62, 0.72), (0.36, 0.74), (0.50, 0.68)):
            d.ellipse((S * x - S * 0.018, S * y - S * 0.018, S * x + S * 0.018, S * y + S * 0.018), fill=IVORY + (255,))
    return _icon(f)


def icon_luminary():
    def f(d, S):
        g, w = GOLD + (255,), int(S * 0.016)
        for cx, sc, yo in ((0.26, 0.72, 0.10), (0.74, 0.72, 0.10), (0.50, 1.0, 0.0)):
            bw, bh = S * 0.20 * sc, S * 0.46 * sc
            x0, y1 = S * cx - bw, S * (0.90 - yo * 0.4)
            y0 = y1 - bh
            d.rectangle((x0, y0, x0 + 2 * bw, y1), fill=NAVY + (255,), outline=g, width=w)
            zz = [(x0 + 2 * bw * i / 8, y0 - (S * 0.03 * sc if i % 2 else 0)) for i in range(9)]
            d.line(zz, fill=g, width=w, joint="curve")
            fx, fy = S * cx, y1 - bh * 0.30
            d.polygon([(fx, fy - bh * 0.38), (fx - bw * 0.36, fy), (fx, fy + bh * 0.16), (fx + bw * 0.36, fy)], fill=GOLD_HI + (255,))
            d.ellipse((fx - bw * 0.14, fy - bh * 0.06, fx + bw * 0.14, fy + bh * 0.12), fill=IVORY + (255,))
    return _icon(f)


def icon_lights():
    def f(d, S):
        g, w = GOLD + (255,), int(S * 0.014)
        for row, (ya, sag) in enumerate(((0.22, 0.16), (0.50, 0.18), (0.76, 0.14))):
            pts = [(S * (0.04 + 0.92 * i / 40), S * (ya + sag * math.sin(math.pi * i / 40))) for i in range(41)]
            d.line(pts, fill=g, width=w, joint="curve")
            for k in range(1, 8):
                i = k * 5
                x, y = pts[i]
                col = (GOLD_HI if (k + row) % 2 else IVORY) + (255,)
                d.line([(x, y), (x, y + S * 0.03)], fill=g, width=w)
                d.ellipse((x - S * 0.032, y + S * 0.03, x + S * 0.032, y + S * 0.11), fill=col)
    return _icon(f)


def icon_note():
    def f(d, S):
        g, w = GOLD + (255,), int(S * 0.022)
        d.line([(S*0.40, S*0.72), (S*0.40, S*0.24), (S*0.74, S*0.16), (S*0.74, S*0.64)], fill=g, width=w, joint="curve")
        d.line([(S*0.40, S*0.36), (S*0.74, S*0.28)], fill=g, width=w)
        for cx, cy in ((0.31, 0.74), (0.65, 0.66)):
            d.ellipse((S*(cx-0.10), S*(cy-0.075), S*(cx+0.10), S*(cy+0.075)), fill=GOLD_HI + (255,))
    return _icon(f)


def icon_gift():
    def f(d, S):
        g, w = GOLD + (255,), int(S * 0.018)
        d.rectangle((S*0.20, S*0.46, S*0.80, S*0.88), outline=g, width=w)
        d.rectangle((S*0.15, S*0.32, S*0.85, S*0.46), outline=g, width=w)
        d.rectangle((S*0.46, S*0.32, S*0.54, S*0.88), fill=GOLD_HI + (255,))
        for sx in (-1, 1):
            d.ellipse((S*(0.5+sx*0.02 - (0.17 if sx < 0 else 0)), S*0.14, S*(0.5+sx*0.02 + (0.17 if sx > 0 else 0)), S*0.32), outline=g, width=w)
    return _icon(f)


def icon_ball():
    def f(d, S):
        g, w = GOLD + (255,), int(S * 0.018)
        d.ellipse((S*0.16, S*0.16, S*0.84, S*0.84), outline=g, width=w)
        d.line([(S*0.16, S*0.5), (S*0.84, S*0.5)], fill=g, width=w)
        d.line([(S*0.5, S*0.16), (S*0.5, S*0.84)], fill=g, width=w)
        d.arc((S*-0.12, S*0.16, S*0.36, S*0.84), -62, 62, fill=g, width=w)
        d.arc((S*0.64, S*0.16, S*1.12, S*0.84), 118, 242, fill=g, width=w)
    return _icon(f)


def icon_pin():
    def f(d, S):
        g, w = GOLD + (255,), int(S * 0.018)
        d.arc((S*0.26, S*0.12, S*0.74, S*0.60), 150, 390, fill=g, width=w)
        d.line([(S*0.292, S*0.48), (S*0.5, S*0.88), (S*0.708, S*0.48)], fill=g, width=w, joint="curve")
        d.ellipse((S*0.42, S*0.28, S*0.58, S*0.44), fill=GOLD_HI + (255,))
    return _icon(f)


def icon_star():
    def f(d, S):
        r, cx, cy = S*0.36, S*0.5, S*0.52
        pts = [(cx + r*(1 if i % 2 == 0 else 0.42)*math.sin(i*math.pi/5), cy - r*(1 if i % 2 == 0 else 0.42)*math.cos(i*math.pi/5)) for i in range(10)]
        d.line(pts + [pts[0]], fill=GOLD + (255,), width=int(S*0.018), joint="curve")
        d.ellipse((cx - S*0.05, cy - S*0.05, cx + S*0.05, cy + S*0.05), fill=GOLD_HI + (255,))
    return _icon(f)


def logo_card(width=640):
    lg = Image.open(f"{HERE}/logo.png").convert("RGBA")
    lw = width - 150
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    card = Image.new("RGBA", (width * 2, (lg.height + 130) * 2), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=64, fill=IVORY + (255,))
    card = card.resize((width, lg.height + 130), Image.LANCZOS)
    card.alpha_composite(lg, (75, 65))
    return card


# ---------- scene building blocks ----------
class Scene:
    """A list of (layer, x, y, t_in) elements that rise in, plus an optional gold rule; fades out at the end."""
    def __init__(self, dur):
        self.dur, self.items, self.rules, self.extra = dur, [], [], None

    def add(self, layer, y, t_in, x=None, center=True):
        x = (W - layer.width) / 2 if x is None and center else (x if x is not None else 96)
        self.items.append((layer, x, y, t_in))
        return y + layer.height

    def rule(self, y, t_in, width=140, x=None):
        self.rules.append((y, t_in, width, x))

    def draw(self, canvas, t):
        out = 1 - ease((t - (self.dur - 0.45)) / 0.45) if t > self.dur - 0.45 else 1.0
        for y, t_in, width, x in self.rules:
            k = ease((t - t_in) / 0.6)
            if k > 0:
                w = width * k
                x0 = (W - w) / 2 if x is None else x
                bar = Image.new("RGBA", (max(1, int(w)), 4), GOLD + (255,))
                put(canvas, bar, x0, y, out)
        for layer, x, y, t_in in self.items:
            k = ease((t - t_in) / 0.7)
            put(canvas, layer, x, y + (1 - k) * 46, k * out)
        if self.extra:
            self.extra(canvas, t, out)


def dots(n, active):
    im = Image.new("RGBA", (n * 44 * 4, 24 * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(n):
        cx = (i * 44 + 22) * 4
        if i == active:
            d.rounded_rectangle((cx - 60, 28, cx + 60, 68), radius=20, fill=GOLD + (255,))
        else:
            d.ellipse((cx - 20, 28, cx + 20, 68), fill=IVORY + (90,))
    return im.resize((n * 44, 24), Image.LANCZOS)


def end_card(lines, dur=3.4):
    s = Scene(dur)
    card = logo_card()
    y = s.add(card, 520, 0.15) + 90
    s.rule(y, 0.7, 160)
    y += 60
    for i, (txt, f, col, tr) in enumerate(lines):
        y = s.add(text_layer(txt, f, col, tr), y, 0.9 + 0.25 * i) + 26
    s.dur_fade = False
    return s


def render(scenes, out, seed):
    bg, lights = make_bg(), Lights(seed)
    total = sum(s.dur for s in scenes)
    stills = [float(a) for a in sys.argv[2:]] if len(sys.argv) > 2 and sys.argv[1] == "stills" else None
    proc = None
    if stills is None:
        tmp = out.replace(".mp4", ".part.mp4")
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                 "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                                 "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    frames = [int(t * FPS) for t in stills] if stills else range(int(total * FPS))
    for n in frames:
        t = n / FPS
        canvas = bg.copy()
        lights.draw(canvas, t)
        acc = 0.0
        for i, s in enumerate(scenes):
            if acc <= t < acc + s.dur or (i == len(scenes) - 1 and t >= acc):
                lt = t - acc
                if i == len(scenes) - 1:
                    lt = min(lt, s.dur - 0.5)       # last card holds, no fade-out
                s.draw(canvas, lt)
                break
            acc += s.dur
        if stills:
            canvas.convert("RGB").save(out.replace(".mp4", f"_t{t:05.2f}.jpg"), quality=90)
        else:
            proc.stdin.write(canvas.convert("RGB").tobytes())
    if proc:
        proc.stdin.close()
        if proc.wait() == 0:
            os.replace(tmp, out)
    return total


# ---------- video 1: This week around <town> ----------
STORES = {
 "LEX": dict(town="Lexington", addr="125 Walker Street", events=[
    ("tree", "THROUGH DEC. 31", "Festival of Trees", ["Natural Bridge State Park", "10 a.m. to 5 p.m."]),
    ("luminary", "SATURDAY, DEC. 26", "Luminary Night", ["Natural Bridge State Park", "5 to 9 p.m."]),
    ("lights", "NIGHTLY THROUGH NEW YEAR'S DAY", "Drive-thru holiday lights", ["Glen Maury Park, Buena Vista", "Open until 11 p.m."])]),
 "WAY": dict(town="Waynesboro", addr="1321 West Broad Street", events=[
    ("tree", "MONDAY, DEC. 21", "Sing-along caroling", ["Wayne Theatre", "6:30 to 7:30 p.m."]),
    ("gift", "TUESDAY, DEC. 22", "Gift wrapping party", ["Waynesboro Public Library", "4 to 7 p.m."]),
    ("note", "SATURDAY, DEC. 26", "Bluegrass jam session", ["Shenandoah Valley Art Center", "3 to 5 p.m."])]),
 "HAR": dict(town="Harrisonburg", addr="1790 East Market Street, Suite 22", events=[
    ("ball", "TUESDAY, DEC. 22", "JMU men's basketball", ["Dukes vs. Coppin State, 3 p.m.", "Atlantic Union Bank Center"]),
    ("note", "WEDNESDAY, DEC. 23", "Honky Tonk for the Holidays", ["Rebecca Porter, 2 p.m.", "Central Library, free"]),
    ("pin", "SATURDAY, DEC. 26", "Farmers Market Winter Market", ["Turner Pavilion", "228 South Liberty Street"])]),
 "CUL": dict(town="Culpeper", addr="571 James Madison Highway", events=[
    ("star", "TUESDAY, DEC. 22", "Decoupage workshop", ["Culpeper Artisan Collective", "2 to 4 p.m."]),
    ("pin", "SAT. & SUN., DEC. 26 & 27", "Downtown history walking tour", ["Starts 11 a.m.", "111 Commerce Street"])]),
 "ROA": dict(town="Roanoke", addr="2362 Peters Creek Road, Suite C", events=[
    ("lights", "DEC. 21 TO 23, 26 & 27", "Illuminights", ["Winter Walk of Lights", "Explore Park"]),
    ("tree", "THROUGH JAN. 1", "Fashions for Evergreens", ["Decorated trees on display", "Hotel Roanoke"])]),
}
ICONS = dict(tree=icon_tree, luminary=icon_luminary, lights=icon_lights, note=icon_note, gift=icon_gift,
             ball=icon_ball, pin=icon_pin, star=icon_star)


def fit(txt, path, size, wght, maxw):
    f = font(path, size, wght)
    while f.getlength(txt) > maxw and size > 60:
        size -= 6
        f = font(path, size, wght)
    return f


def video_week(out, code="LEX"):
    st = STORES[code]
    town, events = st["town"], st["events"]
    kick = font(IN, 30, 600)
    title = Scene(3.2)
    y = title.add(text_layer("THIS WEEK AROUND", font(IN, 38, 600), GOLD, 10), 640, 0.15) + 30
    y = title.add(text_layer(town, fit(town, PF, 200, 700, 920), IVORY), y, 0.35) + 50
    title.rule(y, 0.8, 200)
    title.add(text_layer("December 21 \u2013 27", font(IN, 52, 500), IVORY, 2), y + 60, 1.0)
    scenes = [title]
    hf, bf, df = font(PF, 104, 700), font(IN, 48, 400), font(IN, 38, 700)
    for i, (ic, date, head, det) in enumerate(events):
        s = Scene(3.9)
        s.add(text_layer(f"THIS WEEK AROUND {town.upper()}", kick, GOLD, 7), 300, 0.0)
        s.add(ICONS[ic](), 420, 0.1)
        y = s.add(text_layer(date, df, GOLD_HI, 5), 900, 0.35) + 34
        s.rule(y, 0.5, 140)
        y += 44
        for ln in wrap(head, hf, W - 160):
            y = s.add(text_layer(ln, hf, IVORY), y, 0.55) - 6
        y += 46
        for j, ln in enumerate(det):
            y = s.add(text_layer(ln, bf, IVORY), y, 0.85 + 0.15 * j) + 10
        s.add(dots(len(events), i), 1630, 0.2)
        scenes.append(s)
    scenes.append(end_card([
        (f"Valley Pawn {town}", fit(f"Valley Pawn {town}", PF, 76, 700, 940), IVORY, 0),
        (st["addr"], font(IN, 46, 400), IVORY, 1),
        ("WHAT'S RIGHT IS RIGHT", font(IN, 32, 600), GOLD, 8),
    ]))
    return render(scenes, out, seed=7 + len(town))


# ---------- video 2: How a pawn loan works ----------
def video_loan(out):
    title = Scene(3.2)
    y = title.add(text_layer("HOW IT WORKS", font(IN, 38, 600), GOLD, 10), 600, 0.15) + 40
    tf = font(PF, 150, 700)
    for k, ln in enumerate(["A pawn loan,", "in four steps"]):
        y = title.add(text_layer(ln, tf, IVORY), y, 0.35 + 0.15 * k) - 10
    title.rule(y + 60, 0.9, 200)
    scenes = [title]
    steps = [
        ("Bring in something of value.", "Jewelry, tools, electronics, instruments."),
        ("We agree on a loan amount.", "Based on what your item is worth."),
        ("The terms are spelled out up front.", "How long you have, and what it costs to pay it back."),
        ("Pay it back. Take your item home.", "We hold your item while the loan is open."),
    ]
    nf, hf, bf = font(PF, 460, 700), font(PF, 92, 700), font(IN, 48, 400)
    kick = font(IN, 30, 600)
    for i, (head, body) in enumerate(steps):
        s = Scene(3.8)
        s.add(text_layer("HOW A PAWN LOAN WORKS", kick, GOLD, 7), 300, 0.0)
        s.add(text_layer(str(i + 1), nf, GOLD), 360, 0.1)
        y = 960
        s.rule(y, 0.45, 140)
        y += 50
        for ln in wrap(head, hf, W - 170):
            y = s.add(text_layer(ln, hf, IVORY), y, 0.55) - 4
        y += 44
        for j, ln in enumerate(wrap(body, bf, W - 220)):
            y = s.add(text_layer(ln, bf, IVORY), y, 0.9 + 0.12 * j) + 8
        s.add(dots(len(steps), i), 1630, 0.2)
        scenes.append(s)
    scenes.append(end_card([
        ("What's right is right.", font(PF, 84, 700), IVORY, 0),
        ("Family-owned since 2014", font(IN, 46, 400), IVORY, 1),
        ("FIVE VIRGINIA STORES", font(IN, 32, 600), GOLD, 8),
    ], dur=3.6))
    return render(scenes, out, seed=21)


if __name__ == "__main__":
    os.makedirs(f"{HERE}/out", exist_ok=True)
    which = os.environ.get("WHICH", "LEX,WAY,HAR,CUL,ROA")
    for code in which.split(","):
        if code == "loan":
            print("loan", video_loan(f"{HERE}/out/20261219_ALL_story_pawnloan_styleF_reel_v1.mp4"))
        else:
            print(code, video_week(f"{HERE}/out/20261221_{code}_story_thisweek_styleF_reel_v1.mp4", code))
