"""Drawing kit for the Yunnélle social posts (works at 2x, export 1080x1350)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

K = 2                                   # supersampling factor
W, H = 1080 * K, 1350 * K
FD = '/tmp/claude-0/s/084113766317/scratchpad/fonts/'
SRC = '/root/.claude/uploads/f0f6c70f-9cc6-5c75-b3c0-2dccab6915c2/800d38db-image.jpg'

GOLD = (176, 128, 84)
GOLD_L = (224, 188, 140)
BURG = (128, 22, 36)
CREAM = (248, 238, 230)
PINE = [(28, 74, 52), (38, 92, 64), (52, 110, 76), (22, 60, 44), (70, 128, 90)]


def u(v):
    return int(round(v * K))


# ---------------- fonts ----------------
def font(name, size, weight=None):
    path = {'serif': 'CormorantGaramond[wght].ttf', 'serif-i': 'CormorantGaramond-Italic[wght].ttf',
            'script': 'GreatVibes-Regular.ttf', 'sans': 'Montserrat[wght].ttf'}[name]
    f = ImageFont.truetype(FD + path, u(size))
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def text_w(f, s, track=0):
    if not track:
        return f.getlength(s)
    return sum(f.getlength(c) for c in s) + track * (len(s) - 1)


def text(img, xy, s, f, fill, anchor='mt', track=0, features=None):
    """Draw text; x is the centre for anchor 'mt', left for 'lt'. Tracking in 1x px."""
    d = ImageDraw.Draw(img)
    x, y = u(xy[0]), u(xy[1])
    tr = u(track)
    if not tr:
        d.text((x, y), s, font=f, fill=fill, anchor=anchor, features=features)
        return
    asc, desc = f.getmetrics()
    y = y + asc if anchor[1] == 't' else y + (asc - desc) / 2
    tw = text_w(f, s, tr)
    if anchor[0] == 'm':
        x -= tw / 2
    for c in s:
        d.text((x, y), c, font=f, fill=fill, anchor='ls')
        x += f.getlength(c) + tr


# ---------------- backgrounds ----------------
def gradient(top, bottom, w=W, h=H):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top)[None, None, :] * (1 - t) + np.array(bottom)[None, None, :] * t
    a = np.repeat(a, w, axis=1)
    return Image.fromarray(a.astype(np.uint8), 'RGB').convert('RGBA')


def radial_glow(img, cx, cy, r, color, strength=0.5):
    yy, xx = np.mgrid[0:H, 0:W]
    dd = np.sqrt((xx - u(cx)) ** 2 + (yy - u(cy)) ** 2) / u(r)
    a = np.clip(1 - dd, 0, 1) ** 2 * strength
    lay = np.zeros((H, W, 4), np.uint8)
    lay[..., :3] = color
    lay[..., 3] = (a * 255).astype(np.uint8)
    return Image.alpha_composite(img, Image.fromarray(lay, 'RGBA'))


def light_stripes(img, alpha=18):
    """Soft diagonal window-light shadows like the brand's photos."""
    lay = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(lay)
    for i in range(-3, 9):
        x0 = u(i * 190)
        d.polygon([(x0, 0), (x0 + u(70), 0), (x0 + u(70) - u(900), H), (x0 - u(900), H)], fill=alpha)
    lay = lay.filter(ImageFilter.GaussianBlur(u(40)))
    dark = Image.new('RGBA', (W, H), (120, 80, 60, 0))
    dark.putalpha(lay)
    return Image.alpha_composite(img, dark)


def bokeh(img, n, color, area, rmin=6, rmax=26, amax=90, seed=1):
    rnd = random.Random(seed)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = area
    for _ in range(n):
        x, y = u(rnd.uniform(x0, x1)), u(rnd.uniform(y0, y1))
        r = u(rnd.uniform(rmin, rmax))
        d.ellipse((x - r, y - r, x + r, y + r), fill=color + (rnd.randint(25, amax),))
    lay = lay.filter(ImageFilter.GaussianBlur(u(3)))
    return Image.alpha_composite(img, lay)


# ---------------- logo from the user's profile picture ----------------
_logo_cache = None


def logo_alpha():
    global _logo_cache
    if _logo_cache is None:
        im = Image.open(SRC).convert('L')
        box = (247, 1003, 843, 1460)
        g = im.crop(box)
        bg = g.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(10))
        a = np.clip((np.asarray(bg, float) - np.asarray(g, float) - 13) * 5.0, 0, 255)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        inside = np.sqrt((xx + box[0] - 547) ** 2 + (yy + box[1] - 1230) ** 2) < 325
        a = a * inside
        _logo_cache = Image.fromarray(a.astype(np.uint8), 'L')
    return _logo_cache


def paste_logo(img, cx, y, width, color, part='full'):
    a = logo_alpha()
    if part == 'mono':
        a = a.crop((150, 0, 450, 230))
    elif part == 'word':
        a = a.crop((10, 235, 586, 325))
    s = u(width) / a.width
    a = a.resize((u(width), int(a.height * s)), Image.LANCZOS)
    col = Image.new('RGBA', a.size, color + (255,))
    col.putalpha(a)
    img.alpha_composite(col, (u(cx) - a.width // 2, u(y)))
    return a.height / K


# ---------------- shaded shapes ----------------
def rounded_mask(w, h, r_top, r_bot=None):
    r_bot = r_top if r_bot is None else r_bot
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=max(r_top, r_bot), fill=255)
    if r_top != r_bot:   # square off one end
        if r_top < r_bot:
            d.rounded_rectangle((0, 0, w - 1, h // 2), radius=r_top, fill=255)
        else:
            d.rounded_rectangle((0, h // 2, w - 1, h - 1), radius=r_bot, fill=255)
    return m


def cylinder(w, h, color, r_top=0, r_bot=None, spec=0.45, alpha=255, metal=False):
    w, h = u(w), u(h)
    x = np.linspace(-1, 1, w)
    shade = 0.62 + 0.42 * np.sqrt(np.clip(1 - x ** 2, 0, 1))
    if metal:
        shade = 0.55 + 0.35 * np.sqrt(np.clip(1 - x ** 2, 0, 1)) + 0.25 * np.cos(x * 6) ** 2 * 0.6
    hl = np.exp(-((x + 0.48) / 0.07) ** 2) * spec + np.exp(-((x - 0.62) / 0.05) ** 2) * spec * 0.35
    c = np.array(color, float)[None, :] * shade[:, None] + 255 * hl[:, None]
    c = np.clip(c, 0, 255)
    # subtle vertical falloff
    v = np.linspace(1.04, 0.94, h)[:, None, None]
    arr = np.clip(c[None, :, :] * v, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, 'RGB').convert('RGBA')
    m = rounded_mask(w, h, u(r_top), u(r_top if r_bot is None else r_bot))
    if alpha < 255:
        m = m.point(lambda p: p * alpha // 255)
    im.putalpha(m)
    return im


def ellipse_img(w, h, color, light=1.0):
    w, h = u(w), u(h)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, w - 1, h - 1), fill=tuple(int(min(255, c * light)) for c in color) + (255,))
    return im


def shadow(img, cx, cy, w, h, strength=110, blur=18):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((u(cx - w / 2), u(cy - h / 2), u(cx + w / 2), u(cy + h / 2)),
                                fill=(70, 40, 30, strength))
    lay = lay.filter(ImageFilter.GaussianBlur(u(blur)))
    img.alpha_composite(lay)


def put(img, part, cx, bottom):
    """Paste a part so its bottom centre sits at (cx, bottom) in 1x units."""
    img.alpha_composite(part, (u(cx) - part.width // 2, u(bottom) - part.height))


def label(img, cx, cy, w, h, title, sub='', bg=(250, 244, 238), fg=GOLD, alpha=235):
    lab = Image.new('RGBA', (u(w), u(h)), bg + (alpha,))
    d = ImageDraw.Draw(lab)
    d.rectangle((u(4), u(4), u(w) - u(4), u(h) - u(4)), outline=fg + (160,), width=max(1, u(0.8)))
    img.alpha_composite(lab, (u(cx - w / 2), u(cy - h / 2)))
    paste_logo(img, cx, cy - h / 2 + h * 0.10, w * 0.32, fg, part='mono')
    text(img, (cx, cy + h * 0.14), title, font('sans', max(6, h * 0.085), 600), fg, track=h * 0.025)
    if sub:
        text(img, (cx, cy + h * 0.29), sub, font('sans', max(5, h * 0.06), 400), fg + (200,), track=h * 0.02)


# ---------------- products ----------------
def serum(img, cx, base, s=1.0, glass=(208, 150, 140), name='SÉRUM'):
    shadow(img, cx + 10 * s, base, 160 * s, 30 * s)
    body = cylinder(130 * s, 210 * s, glass, r_top=42 * s, r_bot=14 * s, spec=0.55)
    put(img, body, cx, base)
    collar = cylinder(66 * s, 34 * s, GOLD, r_top=4 * s, spec=0.7, metal=True)
    put(img, collar, cx, base - 206 * s)
    bulb = cylinder(46 * s, 92 * s, (246, 236, 226), r_top=23 * s, r_bot=4 * s, spec=0.5)
    put(img, bulb, cx, base - 238 * s)
    label(img, cx, base - 92 * s, 92 * s, 96 * s, name, 'VISAGE')


def jar(img, cx, base, s=1.0, color=(240, 212, 204), name='CRÈME'):
    shadow(img, cx + 12 * s, base, 280 * s, 36 * s)
    body = cylinder(240 * s, 118 * s, color, r_top=10 * s, r_bot=22 * s, spec=0.35)
    put(img, body, cx, base)
    lid = cylinder(252 * s, 64 * s, GOLD, r_top=10 * s, r_bot=6 * s, spec=0.75, metal=True)
    put(img, lid, cx, base - 112 * s)
    text(img, (cx, base - 72 * s), name, font('sans', 13 * s, 600), GOLD, track=5 * s)
    paste_logo(img, cx, base - 48 * s, 70 * s, GOLD, part='word')


def pump(img, cx, base, s=1.0, color=(247, 240, 232), name='LOTION'):
    shadow(img, cx + 10 * s, base, 200 * s, 32 * s)
    body = cylinder(150 * s, 330 * s, color, r_top=34 * s, r_bot=16 * s, spec=0.4)
    put(img, body, cx, base)
    neck = cylinder(54 * s, 40 * s, GOLD, r_top=4 * s, spec=0.7, metal=True)
    put(img, neck, cx, base - 326 * s)
    stem = cylinder(18 * s, 34 * s, GOLD_L, spec=0.6, metal=True)
    put(img, stem, cx, base - 362 * s)
    head = cylinder(78 * s, 30 * s, GOLD, r_top=10 * s, r_bot=4 * s, spec=0.7, metal=True)
    put(img, head, cx, base - 392 * s)
    nozzle = cylinder(56 * s, 14 * s, GOLD, r_top=6 * s, spec=0.6, metal=True)
    img.alpha_composite(nozzle, (u(cx + 20 * s), u(base - 392 * s - 22 * s)))
    label(img, cx, base - 150 * s, 110 * s, 150 * s, name, 'CORPS')


def tube(img, cx, base, s=1.0, color=(236, 196, 190), name='MASQUE'):
    """Squeeze tube standing on its cap."""
    shadow(img, cx + 8 * s, base, 140 * s, 26 * s)
    cap = cylinder(80 * s, 52 * s, GOLD, r_top=4 * s, r_bot=10 * s, spec=0.7, metal=True)
    put(img, cap, cx, base)
    w, h = u(118 * s), u(250 * s)
    body = cylinder(118 * s, 250 * s, color, r_top=6 * s, r_bot=6 * s, spec=0.4)
    # taper towards the cap
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).polygon([(0, 0), (w, 0), (w * 0.84, h), (w * 0.16, h)], fill=255)
    body.putalpha(ImageChops.multiply(body.getchannel('A'), m))
    put(img, body, cx, base - 50 * s)
    ImageDraw.Draw(img).rectangle((u(cx - 59 * s), u(base - 300 * s), u(cx + 59 * s), u(base - 290 * s)),
                                  fill=tuple(int(c * 0.9) for c in color) + (255,))
    label(img, cx, base - 190 * s, 84 * s, 110 * s, name, 'VISAGE', bg=color, alpha=0)


def perfume(img, cx, base, s=1.0, glass=(232, 186, 170)):
    shadow(img, cx + 10 * s, base, 220 * s, 34 * s)
    body = cylinder(190 * s, 190 * s, glass, r_top=26 * s, spec=0.6, alpha=238)
    put(img, body, cx, base)
    # inner liquid line
    liq = cylinder(160 * s, 130 * s, tuple(int(c * 0.9) for c in glass), r_top=16 * s, spec=0.3, alpha=120)
    put(img, liq, cx, base - 16 * s)
    neck = cylinder(50 * s, 22 * s, GOLD, spec=0.6, metal=True)
    put(img, neck, cx, base - 188 * s)
    cap = cylinder(104 * s, 92 * s, GOLD, r_top=14 * s, r_bot=6 * s, spec=0.8, metal=True)
    put(img, cap, cx, base - 208 * s)
    paste_logo(img, cx, base - 132 * s, 120 * s, (255, 248, 240), part='word')


def lipstick(img, cx, base, s=1.0, red=(170, 30, 48)):
    shadow(img, cx + 6 * s, base, 90 * s, 20 * s)
    put(img, cylinder(62 * s, 120 * s, GOLD, r_top=4 * s, spec=0.8, metal=True), cx, base)
    put(img, cylinder(52 * s, 46 * s, GOLD_L, spec=0.6, metal=True), cx, base - 118 * s)
    bullet = cylinder(40 * s, 70 * s, red, r_top=4 * s, spec=0.5)
    m = Image.new('L', bullet.size, 0)
    bw, bh = bullet.size
    ImageDraw.Draw(m).polygon([(0, bh), (0, bh * 0.35), (bw, 0), (bw, bh)], fill=255)
    bullet.putalpha(ImageChops.multiply(bullet.getchannel('A'), m))
    put(img, bullet, cx, base - 162 * s)


def podium(img, cx, top, w, h, color=(238, 228, 220)):
    shadow(img, cx, top + h + 6, w * 1.05, h * 0.6, strength=90, blur=24)
    side = cylinder(w, h, tuple(int(c * 0.93) for c in color), spec=0.15)
    img.alpha_composite(side, (u(cx - w / 2), u(top)))
    t = ellipse_img(w, h * 0.55, color, 1.04)
    img.alpha_composite(t, (u(cx - w / 2), u(top - h * 0.27)))
    # marble veins
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(5)
    for _ in range(7):
        x = cx + rnd.uniform(-w * 0.45, w * 0.45)
        pts = [(u(x + rnd.uniform(-20, 20) + i * 9), u(top - h * 0.2 + i * h * 0.22)) for i in range(6)]
        d.line(pts, fill=(170, 150, 140, 60), width=u(1.2))
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((u(cx - w / 2), u(top - h * 0.27), u(cx + w / 2), u(top + h * 0.28)), fill=255)
    md.rectangle((u(cx - w / 2), u(top), u(cx + w / 2), u(top + h)), fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel('A'), mask))
    img.alpha_composite(lay)


def gift_box(img, cx, base, w, h, color=BURG, ribbon=GOLD):
    shadow(img, cx + 14, base, w * 1.2, 34)
    box = cylinder(w, h, color, spec=0.15)
    put(img, box, cx, base)
    lid = cylinder(w * 1.08, h * 0.22, tuple(int(c * 1.12) for c in color), r_top=4, spec=0.2)
    put(img, lid, cx, base - h + h * 0.06)
    put(img, cylinder(w * 0.14, h * 1.12, ribbon, spec=0.7, metal=True), cx, base)
    d = ImageDraw.Draw(img)
    by = base - h * 1.12
    for sgn in (-1, 1):
        d.ellipse((u(cx + sgn * w * 0.05 - (w * 0.24 if sgn < 0 else 0)), u(by - h * 0.22),
                   u(cx + sgn * w * 0.05 + (w * 0.24 if sgn > 0 else 0)), u(by + h * 0.04)),
                  outline=ribbon + (255,), width=u(w * 0.045))
    d.ellipse((u(cx - w * 0.06), u(by - h * 0.07), u(cx + w * 0.06), u(by + h * 0.06)), fill=ribbon + (255,))


# ---------------- Christmas decor ----------------
def pine_branch(img, pts, thick=40, density=1.0, seed=3, berries=True, ornaments=()):
    rnd = random.Random(seed)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    segs = list(zip(pts[:-1], pts[1:]))
    total = sum(math.dist(a, b) for a, b in segs)
    n = int(total * 6 * density)
    for _ in range(n):
        t = rnd.random() * total
        for a, b in segs:
            L = math.dist(a, b)
            if t <= L:
                f = t / L
                x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                break
            t -= L
        x += rnd.gauss(0, thick * 0.35)
        y += rnd.gauss(0, thick * 0.35)
        ang = rnd.uniform(0, 2 * math.pi)
        ln = rnd.uniform(9, 17)
        d.line((u(x), u(y), u(x + ln * math.cos(ang)), u(y + ln * math.sin(ang))),
               fill=rnd.choice(PINE) + (255,), width=rnd.choice([u(1.5), u(2), u(2.5)]))
    sh = lay.getchannel('A').filter(ImageFilter.GaussianBlur(u(7)))
    shl = Image.new('RGBA', (W, H), (60, 40, 30, 0))
    shl.putalpha(sh.point(lambda v: int(v * 0.35)))
    img.alpha_composite(shl, (u(4), u(6)))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    if berries:
        for _ in range(int(len(pts) * 2)):
            a, b = rnd.choice(segs)
            f = rnd.random()
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            for k in range(3):
                bx, by = x + rnd.uniform(-8, 8), y + rnd.uniform(-8, 8)
                d.ellipse((u(bx - 5), u(by - 5), u(bx + 5), u(by + 5)), fill=(160, 28, 36))
                d.ellipse((u(bx - 3), u(by - 3.5), u(bx - 0.5), u(by - 1)), fill=(230, 130, 130))
    for (x, y, r, col) in ornaments:
        bauble(img, x, y, r, col)


def bauble(img, x, y, r, col='gold'):
    base = {'gold': (200, 152, 100), 'red': (150, 24, 34), 'cream': (240, 228, 215)}[col]
    b = Image.new('RGBA', (u(2 * r), u(2 * r)), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:u(2 * r), 0:u(2 * r)]
    nx, ny = (xx - u(r)) / u(r), (yy - u(r)) / u(r)
    rr = np.sqrt(nx ** 2 + ny ** 2)
    shade = np.clip(0.55 + 0.5 * np.sqrt(np.clip(1 - rr ** 2, 0, 1)), 0, 1.2)
    spec = np.exp(-(((nx + 0.35) ** 2 + (ny + 0.4) ** 2) / 0.04)) * 0.8
    arr = np.zeros((u(2 * r), u(2 * r), 4))
    arr[..., :3] = np.clip(np.array(base)[None, None, :] * shade[..., None] + 255 * spec[..., None], 0, 255)
    arr[..., 3] = np.clip((1 - rr) * u(r) * 2, 0, 1) * 255
    b = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    img.alpha_composite(b, (u(x - r), u(y - r)))
    cap = cylinder(r * 0.6, r * 0.38, GOLD, spec=0.7, metal=True)
    img.alpha_composite(cap, (u(x - r * 0.3), u(y - r * 1.3)))


def snowflake(img, x, y, s, col=GOLD, w=2.2):
    d = ImageDraw.Draw(img)
    for i in range(6):
        a = math.radians(i * 60 + 90)
        ex, ey = x + s * math.cos(a), y + s * math.sin(a)
        d.line((u(x), u(y), u(ex), u(ey)), fill=col, width=u(w))
        for t in (0.45, 0.7):
            px, py = x + s * t * math.cos(a), y + s * t * math.sin(a)
            for sgn in (-1, 1):
                b = a + sgn * math.radians(45)
                ln = s * (0.3 if t < .6 else 0.2)
                d.line((u(px), u(py), u(px + ln * math.cos(b)), u(py + ln * math.sin(b))), fill=col, width=u(w))


def sparkle(img, x, y, s, col=GOLD_L):
    d = ImageDraw.Draw(img)
    pts = [(x, y - s), (x + s * .18, y - s * .18), (x + s, y), (x + s * .18, y + s * .18),
           (x, y + s), (x - s * .18, y + s * .18), (x - s, y), (x - s * .18, y - s * .18)]
    d.polygon([(u(a), u(b)) for a, b in pts], fill=col)


def rule(img, cx, y, half, col=GOLD, gap=0, ornament=True):
    d = ImageDraw.Draw(img)
    d.line((u(cx - half), u(y), u(cx - gap), u(y)), fill=col, width=u(1))
    d.line((u(cx + gap), u(y), u(cx + half), u(y)), fill=col, width=u(1))
    if ornament:
        sparkle(img, cx, y, 7, col)


def pill(img, cx, cy, w, h, fill, txt, f, fg, track=3):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((u(cx - w / 2), u(cy - h / 2), u(cx + w / 2), u(cy + h / 2)), radius=u(h / 2), fill=fill)
    text(img, (cx, cy), txt, f, fg, anchor='mm', track=track)


# ---------------- small line icons ----------------
def icon_truck(img, cx, cy, s, col):
    d = ImageDraw.Draw(img); w = u(2)
    d.rectangle((u(cx - s), u(cy - s * .55), u(cx + s * .2), u(cy + s * .35)), outline=col, width=w)
    d.line([(u(cx + s * .2), u(cy - s * .25)), (u(cx + s * .7), u(cy - s * .25)), (u(cx + s), u(cy + s * .05)),
            (u(cx + s), u(cy + s * .35)), (u(cx + s * .2), u(cy + s * .35))], fill=col, width=w)
    for x in (cx - s * .55, cx + s * .6):
        d.ellipse((u(x - s * .2), u(cy + s * .2), u(x + s * .2), u(cy + s * .6)), outline=col, width=w, fill=CREAM)


def icon_star(img, cx, cy, s, col):
    pts = []
    for i in range(10):
        r = s if i % 2 == 0 else s * 0.42
        a = math.radians(-90 + i * 36)
        pts.append((u(cx + r * math.cos(a)), u(cy + r * math.sin(a))))
    ImageDraw.Draw(img).polygon(pts, outline=col, width=u(2))


def icon_heart(img, cx, cy, s, col):
    pts = []
    for i in range(100):
        t = i / 100 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((u(cx + x * s / 17), u(cy - y * s / 17)))
    ImageDraw.Draw(img).polygon(pts, outline=col, width=u(2))


def icon_gift(img, cx, cy, s, col):
    d = ImageDraw.Draw(img); w = u(2)
    d.rectangle((u(cx - s * .8), u(cy - s * .2), u(cx + s * .8), u(cy + s * .8)), outline=col, width=w)
    d.rectangle((u(cx - s * .95), u(cy - s * .5), u(cx + s * .95), u(cy - s * .2)), outline=col, width=w)
    d.line((u(cx), u(cy - s * .5), u(cx), u(cy + s * .8)), fill=col, width=w)
    d.ellipse((u(cx - s * .55), u(cy - s * .95), u(cx), u(cy - s * .5)), outline=col, width=w)
    d.ellipse((u(cx), u(cy - s * .95), u(cx + s * .55), u(cy - s * .5)), outline=col, width=w)


def finish(img, path):
    out = img.convert('RGB').resize((1080, 1350), Image.LANCZOS)
    out.save(path, quality=95)
    return out
