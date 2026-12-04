"""Generate Sky Flight Deals brand images: Facebook profile, Facebook cover, site OG image."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.environ.get("BRAND_OUT", os.path.dirname(os.path.abspath(__file__)))
FD = os.environ.get("FONT_DIR", "/usr/share/fonts/truetype/google-fonts")
NAVY = (11, 37, 69)
NAVY2 = (19, 64, 122)
BLUE = (22, 101, 216)
SUN = (255, 183, 3)
WHITE = (255, 255, 255)
SOFT = (214, 226, 245)

POP_B = os.path.join(FD, "Poppins-Bold.ttf")
POP_SB = os.path.join(FD, "Poppins-SemiBold.ttf")
POP_M = os.path.join(FD, "Poppins-Medium.ttf")
for f in (POP_SB, POP_M):
    if not os.path.exists(f):
        globals()[[k for k, v in globals().items() if v == f][0]] = POP_B


def font(path, size):
    return ImageFont.truetype(path, size)


def gradient(w, h, stops, angle_deg=160):
    """Linear gradient across the image."""
    img = Image.new("RGB", (w, h))
    px = img.load()
    a = math.radians(angle_deg)
    dx, dy = math.sin(a), -math.cos(a)
    proj = [x * dx + y * dy for x, y in ((0, 0), (w, 0), (0, h), (w, h))]
    lo, hi = min(proj), max(proj)
    for y in range(h):
        for x in range(w):
            t = ((x * dx + y * dy) - lo) / (hi - lo)
            for i in range(len(stops) - 1):
                p0, c0 = stops[i]
                p1, c1 = stops[i + 1]
                if p0 <= t <= p1:
                    k = (t - p0) / (p1 - p0)
                    px[x, y] = tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3))
                    break
    return img


# Airliner silhouette, nose pointing +x, unit length ~2 (x in [-1,1])
PLANE = [
    (1.00, 0.00), (0.92, 0.055), (0.30, 0.075),   # nose and fuselage top
    (0.05, 0.62), (-0.08, 0.62), (0.05, 0.08),     # right wing
    (-0.60, 0.07), (-0.78, 0.30), (-0.88, 0.30),   # tail fin
    (-0.80, 0.04), (-0.86, 0.0),
    (-0.80, -0.04), (-0.88, -0.30), (-0.78, -0.30),
    (-0.60, -0.07), (0.05, -0.08), (-0.08, -0.62),  # left wing
    (0.05, -0.62), (0.30, -0.075), (0.92, -0.055),
]


def plane_poly(cx, cy, size, angle_deg):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for x, y in PLANE:
        X, Y = x * size, y * size
        pts.append((cx + X * ca - Y * sa, cy - (X * sa + Y * ca)))
    return pts


def draw_plane(img, cx, cy, size, angle, color=WHITE, shadow=True):
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).polygon(plane_poly(cx + size * 0.06, cy + size * 0.08, size, angle), fill=(0, 0, 0, 90))
        sh = sh.filter(ImageFilter.GaussianBlur(size * 0.05))
        img.alpha_composite(sh)
    ImageDraw.Draw(img).polygon(plane_poly(cx, cy, size, angle), fill=color)


def dashed_arc(draw, box, start, end, color, width, dash=6, gap=6):
    """Dashed arc: draw short arcs (degrees)."""
    a = start
    while a < end:
        draw.arc(box, a, min(a + dash, end), fill=color, width=width)
        a += dash + gap


def wordmark(draw, x, y, size, center=False):
    """'SkyFlight Deals' with 'Flight' in sun yellow. Returns width."""
    f = font(POP_B, size)
    parts = [("Sky", WHITE), ("Flight", SUN), (" Deals", WHITE)]
    widths = [draw.textlength(t, font=f) for t, _ in parts]
    total = sum(widths)
    if center:
        x = x - total / 2
    for (t, c), w in zip(parts, widths):
        draw.text((x, y), t, font=f, fill=c)
        x += w
    return total


# ---------------------------------------------------------------- profile 1080x1080
def profile():
    S = 1080
    img = gradient(S, S, [(0, NAVY), (0.65, NAVY2), (1, BLUE)], 160).convert("RGBA")
    d = ImageDraw.Draw(img)
    # sun disc behind plane
    r = 300
    cx, cy = S / 2, S / 2 - 40
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40), fill=SUN + (70,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=SUN)
    # flight path dashes
    dashed_arc(d, (cx - 430, cy - 430, cx + 430, cy + 430), 150, 320, WHITE, 10, dash=7, gap=7)
    draw_plane(img, cx + 20, cy + 10, 250, 35, WHITE)
    d = ImageDraw.Draw(img)
    f = font(POP_B, 92)
    t = "SKY FLIGHT"
    d.text((S / 2 - d.textlength(t, font=f) / 2, 800), t, font=f, fill=WHITE)
    f2 = font(POP_B, 64)
    t2 = "DEALS"
    w2 = d.textlength(t2, font=f2)
    d.text((S / 2 - w2 / 2, 905), t2, font=f2, fill=SUN)
    img.convert("RGB").save(os.path.join(OUT, "fb-profile.png"), optimize=True)


# ---------------------------------------------------------------- cover 1640x624 (safe centre ~1200 wide)
def scene(W, H, title_size, tag_size, url_size, path_scale=1.0, text_x=0.085):
    img = gradient(W, H, [(0, NAVY), (0.6, NAVY2), (1, BLUE)], 115).convert("RGBA")
    # soft sun on the right
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    sx, sy, sr = W * 0.80, H * 0.42, H * 0.30
    gd.ellipse((sx - sr * 1.5, sy - sr * 1.5, sx + sr * 1.5, sy + sr * 1.5), fill=SUN + (55,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(H * 0.08)))
    d = ImageDraw.Draw(img)
    d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=SUN)
    # skyline-ish clouds at bottom
    cl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cl)
    for i in range(9):
        cx = W * (i / 8)
        r = H * (0.16 + 0.05 * (i % 3))
        cd.ellipse((cx - r * 1.6, H - r * 0.9, cx + r * 1.6, H + r * 1.1), fill=(255, 255, 255, 38))
    img.alpha_composite(cl.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    # dashed flight path (quadratic curve) rising past the sun, plane at its end
    p0 = (W * 0.63, H * 0.80)
    p1 = (W * 0.66, H * 0.30)
    p2 = (W * 0.86, H * 0.14)
    pts = []
    for i in range(121):
        t = i / 120
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    lw = max(4, int(6 * path_scale))
    for i in range(0, 108, 8):
        d.line(pts[i:i + 5], fill=WHITE, width=lw)
    # heading at the end of the curve
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    heading = math.degrees(math.atan2(-dy, dx))
    draw_plane(img, p2[0], p2[1], H * 0.12, heading, WHITE)
    d = ImageDraw.Draw(img)
    # text block on the left (kept inside the centre area that phones show)
    x0 = W * text_x
    wordmark(d, x0, H * 0.26, title_size)
    d.text((x0, H * 0.26 + title_size * 1.35), "Compare cheap flights from the UAE,", font=font(POP_M, tag_size), fill=SOFT)
    d.text((x0, H * 0.26 + title_size * 1.35 + tag_size * 1.45), "Pakistan & worldwide", font=font(POP_M, tag_size), fill=SOFT)
    # url pill
    uf = font(POP_SB, url_size)
    url = "skyflight-deals.github.io"
    uw = d.textlength(url, font=uf)
    py = H * 0.26 + title_size * 1.35 + tag_size * 3.3
    pad_x, pad_y = url_size * 0.9, url_size * 0.45
    d.rounded_rectangle((x0, py, x0 + uw + pad_x * 2, py + url_size * 1.35 + pad_y * 2), radius=url_size, fill=SUN)
    d.text((x0 + pad_x, py + pad_y), url, font=uf, fill=NAVY)
    return img


def cover():
    img = scene(1640, 624, 96, 38, 30, text_x=0.15)
    img.convert("RGB").save(os.path.join(OUT, "fb-cover.png"), optimize=True)


def og():
    img = scene(1200, 630, 84, 34, 28, text_x=0.07)
    img.convert("RGB").save(os.path.join(OUT, "og-image.jpg"), quality=82, optimize=True, progressive=True)


if __name__ == "__main__":
    import sys
    if "og" in sys.argv[1:]:
        og()
    else:
        profile(); cover(); og()
    print("done")
