"""Build the animated demo GIF used in README.md from captured screenshots."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "screenshots"
DST = ROOT / "demo.gif"

FILES = [
    "01-overview.jpg",
    "02-city-flight.jpg",
    "03-street-level.jpg",
    "04-telemetry-panel.jpg",
]
SIZE = (800, 450)
FPS = 10
HOLD = 9           # frames per screenshot
TRANS = 4          # crossfade frames


def frame_from(img, progress):
    """Slow ken-burns-style push-in."""
    w, h = img.size
    zoom = 1.04 + 0.06 * progress
    nw, nh = int(w / zoom), int(h / zoom)
    left = int((w - nw) * (0.5 + 0.08 * progress))
    top = int((h - nh) * (0.5 - 0.08 * progress))
    crop = img.crop((left, top, left + nw, top + nh))
    return crop.resize(SIZE, Image.LANCZOS)


base = [Image.open(SRC / f).convert("RGB") for f in FILES]
frames = []

for i, img in enumerate(base):
    for step in range(HOLD):
        frames.append(frame_from(img, step / HOLD).copy())

# crossfades between consecutive scene holds
for i in range(len(base) - 1):
    a = frame_from(base[i], 1.0)
    b = frame_from(base[i + 1], 0.0)
    for step in range(TRANS):
        t = step / TRANS
        frames.append(Image.blend(a, b, t))

# fade back to first scene for a seamless loop
a = frame_from(base[-1], 1.0)
b = frame_from(base[0], 0.0)
for step in range(TRANS):
    frames.append(Image.blend(a, b, step / TRANS))

# subtle neon caption on the first hold only
draw = ImageDraw.Draw(frames[3])
draw.rectangle((0, 0, 800, 4), fill=(0, 229, 255))
draw.rectangle((0, 446, 800, 450), fill=(255, 46, 136))

# quantise to a shared palette to keep the file small enough for GitHub
palette_img = frames[0].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
palette = palette_img.getpalette()
frames = [f.quantize(palette=palette_img, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]

frames[0].save(
    DST,
    save_all=True,
    append_images=frames[1:],
    duration=int(1000 / FPS),
    loop=0,
    optimize=False,
    quality=85,
)
print(f"wrote {DST} ({len(frames)} frames, {DST.stat().st_size // 1024} KB)")
