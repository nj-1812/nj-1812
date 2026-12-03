"""Original 1-bit dithered header for github.com/nj-1812.

A lit, noise-textured sphere on the left, a field of dithered waves on the right, and a
terminal window in the middle that types a short intro. Everything is generated here.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1000, 300
INK = (214, 226, 255)       # soft blue-white "ink", to sit with the royal-blue theme
BG = (0, 0, 0)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
rng = np.random.default_rng(1812)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# smooth value noise, for texture that drifts between frames
def value_noise(shape, scale, seed):
    g = np.random.default_rng(seed).random((shape[0] // scale + 3, shape[1] // scale + 3)).astype(np.float32)
    ys = np.linspace(0, shape[0] / scale, shape[0], dtype=np.float32)
    xs = np.linspace(0, shape[1] / scale, shape[1], dtype=np.float32)
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

NOISE = 0.55 * value_noise((H, W * 2), 18, 1) + 0.3 * value_noise((H, W * 2), 7, 2) + 0.15 * value_noise((H, W * 2), 3, 3)

def tone(t):
    """Grey-level field (0..1) for frame t (0..1 around the loop)."""
    img = np.zeros((H, W), np.float32)

    # sphere on the left, lit from the upper right, texture turning with t
    cx, cy, r = 165, 150, 118
    dx, dy = (xx - cx) / r, (yy - cy) / r
    d2 = dx * dx + dy * dy
    inside = d2 < 1
    dz = np.sqrt(np.clip(1 - d2, 0, 1))
    light = np.array([0.55, -0.45, 0.70]); light /= np.linalg.norm(light)
    lam = np.clip(dx * light[0] + dy * light[1] + dz * light[2], 0, 1)
    shift = int(t * W)  # one full turn of the texture per loop
    u = ((np.arctan2(dx, dz) / np.pi + 1) * 0.5 * W).astype(int) + shift
    v = ((dy * 0.5 + 0.5) * (H - 1)).astype(int).clip(0, H - 1)
    tex = NOISE[v, u % (W * 2)]
    sphere = lam ** 1.25 * (0.55 + 0.65 * tex)
    rim = np.exp(-((np.sqrt(d2) - 1.0) ** 2) / 0.0009) * 0.35  # thin halo
    img = np.where(inside, sphere, img) + np.where(~inside, rim, 0)

    # ring around the sphere
    ring = np.exp(-(((dx * 1.0) ** 2 + (dy * 3.4) ** 2) ** 0.5 - 1.45) ** 2 / 0.0025)
    front = dy > 0
    img = np.where(inside & ~front, img, np.maximum(img, ring * 0.9))

    # wave field on the right, scrolling with t
    phase = t * 2 * np.pi
    xr = xx - 640
    mask = (xx > 640)
    ridges = np.zeros_like(img)
    for k in range(14):
        base = 40 + k * 19
        y = base + 14 * np.sin(xr / 46 + phase + k * 0.55) * (0.4 + 0.6 * np.exp(-((xr - 180) / 160) ** 2)) \
            + 6 * np.sin(xr / 17 - phase * 2 + k)
        ridges = np.maximum(ridges, np.exp(-((yy - y) ** 2) / 3.2) * (0.35 + 0.65 * (1 - k / 14)))
    fade = np.clip((xx - 640) / 90, 0, 1) * np.clip((W - xx) / 40, 0, 1)
    img = np.where(mask, np.maximum(img, ridges * fade), img)

    # a few drifting stars
    return np.clip(img, 0, 1)

STARS = [(int(rng.integers(300, 980)), int(rng.integers(5, 295)), float(rng.random())) for _ in range(70)]

LINES = [
    ("nj-1812@chennai:~$ ", "whoami"),
    ("", "nihitha juliet arockiasamy"),
    ("nj-1812@chennai:~$ ", "cat focus.txt"),
    ("", "healthcare ai · ai agents · explainable ml"),
    ("nj-1812@chennai:~$ ", "./ship --hackathon-wins=12"),
]

def terminal(draw, typed_chars, cursor_on):
    x0, y0, x1, y1 = 318, 58, 702, 242
    draw.rectangle([x0, y0, x1, y1], fill=BG, outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 22], fill=BG, outline=INK, width=2)
    title = ImageFont.truetype(MONO_B, 11)
    draw.text((x0 + 10, y0 + 5), "NJ-1812  ~  ZSH", font=title, fill=INK)
    for i, cx in enumerate((x1 - 46, x1 - 30, x1 - 14)):
        draw.rectangle([cx - 4, y0 + 7, cx + 4, y0 + 15], outline=INK, width=1, fill=INK if i == 2 else BG)
    font = ImageFont.truetype(MONO, 12)
    y = y0 + 34
    left = typed_chars
    last = (x0 + 12, y)
    for prompt, text in LINES:
        if left <= 0:
            break
        full = prompt + text
        shown = full[: min(len(full), left + len(prompt))] if prompt else full[:left]
        left -= len(text) if prompt else len(full)
        draw.text((x0 + 12, y), shown, font=font, fill=INK)
        last = (x0 + 12 + draw.textlength(shown, font=font), y)
        y += 30
    if cursor_on:
        draw.rectangle([last[0] + 2, last[1] + 1, last[0] + 9, last[1] + 15], fill=INK)

def frame(i, n, typed, cursor_on):
    t = i / n
    g = tone(t)
    for sx, sy, ph in STARS:
        if 300 < sx < 725 and 50 < sy < 250:
            continue
        g[sy, sx] = max(g[sy, sx], 0.5 + 0.5 * np.sin(2 * np.pi * (t * 2 + ph)))
    bw = Image.fromarray((g * 255).astype(np.uint8), "L").convert("1")  # Floyd-Steinberg dither
    rgb = Image.new("RGB", (W, H), BG)
    rgb.paste(Image.new("RGB", (W, H), INK), mask=bw)
    terminal(ImageDraw.Draw(rgb), typed, cursor_on)
    return rgb.convert("P", palette=Image.ADAPTIVE, colors=2)

if __name__ == "__main__":
    total = sum(len(t) if p else len(t) for p, t in LINES)
    n = 48
    frames = []
    for i in range(n):
        typed = min(total, int(total * min(1, i / (n * 0.7))))
        frames.append(frame(i, n, typed, cursor_on=(i // 3) % 2 == 0))
    frames[0].save("assets/header.gif", save_all=True, append_images=frames[1:],
                   duration=110, loop=0, optimize=True, disposal=1)
    frames[-1].convert("RGB").save("assets/header-preview.png")
    import os; print(os.path.getsize("assets/header.gif") // 1024, "KB")
