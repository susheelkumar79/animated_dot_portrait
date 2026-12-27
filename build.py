"""Photo -> glowing dot portrait video (MP4) + animated SVG for a GitHub README.
Run: python build.py photo.png "Your Name" "Your tagline"
Needs: pip install pillow numpy ; ffmpeg"""
import sys, subprocess, random
from html import escape
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

a = sys.argv + [None] * 3
PHOTO, NAME, TAG = a[1] or "photo.png", a[2] or "Anika", a[3] or "Code. Create. Repeat."
W, H, BG = 1080, 1350, (10, 7, 24)
random.seed(7)

img = Image.open(PHOTO).convert("RGB")
img = img.resize((900, round(img.height * 900 / img.width)), Image.LANCZOS)
c = np.asarray(img, np.float32) / 255
# plain light backdrop = bright and grey
bg = ((c.max(2) - c.min(2) < .07) & (c.mean(2) > .62)).astype(np.uint8)
mask = Image.fromarray((1 - bg) * 255).filter(ImageFilter.MedianFilter(9))
m = np.asarray(mask)
lum = c @ np.array([.3, .55, .15], np.float32)
blur = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8)), np.float32) / 255
tone = np.clip(lum + .8 * (lum - blur), 0, 1)   # sharpen features

dots, step, ox, oy = [], 7, (W - 900) // 2, 40
for row, y in enumerate(range(3, img.height, 6)):
    for x in range(3 + (row % 2) * 3, 900, step):
        if m[y, x] < 128: continue
        t = float(tone[y, x])
        col = c[y, x] * .82 + np.array([.55, .38, .95]) * .18
        col = np.clip(col * (.8 + .4 * t), 0, 1)
        fade = min(1, (img.height - y) / 160)
        r = (1.1 + 2.5 * t) * fade
        if r > .4:
            dots.append((x + ox, y + oy, r, tuple(int(v * 255) for v in col)))

def font(size):
    try: return ImageFont.truetype("DejaVuSansMono-Bold.ttf", size)
    except OSError: return ImageFont.load_default(size)

# ---------- video ----------
FPS, SECS = 30, 9
P = np.array([(d[0], d[1]) for d in dots], float)
rng = np.random.default_rng(3)
S = rng.uniform((0, 0), (W, H), P.shape)
delay = P[:, 1] / H * 1.6 + rng.uniform(0, .6, len(P))
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W*2}x{H*2}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-crf", "18", "assets/portrait.mp4"], stdin=subprocess.PIPE)
code = ['photo = load("you.png")', 'dots = to_dots(photo)', 'animate(dots)']
for f in range(FPS * SECS):
    t = f / FPS
    k = np.clip((t - delay) / 2.6, 0, 1)[:, None]
    k = 1 - (1 - k) ** 3
    pos = S + (P - S) * k
    fr = Image.new("RGB", (W*2, H*2), BG)
    d = ImageDraw.Draw(fr)
    scan = (t - 5) * 700
    for (x, y), (_, _, r, col) in zip(pos.tolist(), dots):
        if 0 <= scan - y < 50 or 0 <= y - scan < 8:
            col = tuple(min(255, v + 60) for v in col)
        d.ellipse((2*(x - r), 2*(y - r), 2*(x + r), 2*(y + r)), fill=col)
    glow = fr.resize((270, 338)).filter(ImageFilter.GaussianBlur(6)).resize((W*2, H*2))
    fr = Image.fromarray(np.minimum(255, np.asarray(fr, np.uint16) + (np.asarray(glow, np.uint16) * 45 // 100)).astype(np.uint8))
    d = ImageDraw.Draw(fr)
    n = int(t * 16)
    for i, line in enumerate(code):
        d.text((80, 80 + 68 * i), line[:max(0, n)], font=font(48), fill=(150, 255, 200))
        n -= len(line)
    if t > 4:
        d.rectangle((0, 2380, W*2, H*2), fill=BG)
        d.text((W, 2470), NAME[:int((t - 4) * 14)], font=font(120), fill=(240, 228, 255), anchor="mm")
        d.text((W, 2610), TAG[:max(0, int((t - 5.2) * 22))], font=font(60), fill=(185, 156, 255), anchor="mm")
    ff.stdin.write(fr.tobytes())
    if f == FPS * SECS - 1: fr.save("assets/preview.png")
ff.stdin.close(); ff.wait()

# ---------- animated SVG ----------
groups = [[] for _ in range(24)]
for x, y, r, col in dots:
    groups[min(23, int(y / H * 20) + random.randrange(4))].append(
        f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="#%02x%02x%02x"/>' % col)
body = "".join(f'<g style="animation-delay:{i*.12:.2f}s">{"".join(g)}</g>' for i, g in enumerate(groups))
txt = 'text-anchor="middle" font-family="monospace" x="540"'
open("assets/profile.svg", "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'
    '<style>g{opacity:0;animation:in 1.2s ease-out forwards}@keyframes in{from{opacity:0;transform:translateY(30px)}to{opacity:1;transform:none}}</style>'
    f'<rect width="{W}" height="{H}" fill="rgb{BG}"/>{body}'
    f'<text {txt} y="1245" font-size="60" fill="#f0e4ff">{escape(NAME)}</text>'
    f'<text {txt} y="1310" font-size="30" fill="#b99cff">{escape(TAG)}</text></svg>')
print(len(dots), "dots")
