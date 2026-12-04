# usage: python3 make_opening.py <still.png> <outDir> <frames>
#   still.png: the resting logo screen (frame at 1.0s of the finished video). Writes <frames> PNGs (30fps)
#   that replace the first frames, before the crossfade to the thank-you scene at OPEN - 0.15 = 1.65s:
#   ffmpeg -i video.mp4 -framerate 30 -i outDir/%03d.png -filter_complex "[0:v][1:v]overlay=0:0:eof_action=pass"
# Opening frames for the GC thank-you video: the logo is on screen from frame 0, hops (ピョン), pops (ポン), settles.
import math, sys
from PIL import Image
still, outdir, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
FPS = 30
src = Image.open(still).convert('RGB')
box = (70, 840, 1010, 981)                      # logo bbox (90,860)-(990,961) plus a white margin
logo = src.crop(box)
cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
clamp = lambda x: max(0.0, min(1.0, x))
def back(p, c=1.70158):                         # easeOutBack
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def pose(t):
    sx = sy = 1.0; dy = 0.0
    # ピョン: crouch, jump, land with a little squash
    if 0.05 <= t < 0.12:  p = (t - 0.05) / 0.07; sy = 1 - 0.10 * math.sin(math.pi * p); sx = 1 + 0.05 * math.sin(math.pi * p)
    if 0.12 <= t < 0.45:  p = (t - 0.12) / 0.33; dy = -150 * 4 * p * (1 - p); sy = 1 + 0.06 * math.sin(math.pi * p); sx = 1 - 0.03 * math.sin(math.pi * p)
    if 0.45 <= t < 0.54:  p = (t - 0.45) / 0.09; sy = 1 - 0.10 * math.sin(math.pi * p); sx = 1 + 0.05 * math.sin(math.pi * p)
    # ポン: swell as the 「とんペディア！」 shout starts (0.57s), stay big while it lasts, then spring back
    if 0.54 <= t < 0.64:  p = (t - 0.54) / 0.10; s = 1 + 0.16 * math.sin(p * math.pi / 2); sx = sy = s
    if 0.64 <= t < 1.10:  s = 1.16 + 0.015 * math.sin((t - 0.64) * 2 * math.pi * 3); sx = sy = s
    if 1.10 <= t < 1.45:  p = (t - 1.10) / 0.35; s = 1.16 - 0.16 * back(p); sx = sy = s
    return sx, sy, dy
for i in range(n):
    sx, sy, dy = pose(i / FPS)
    frame = Image.new('RGB', src.size, (255, 255, 255))
    w, h = round(logo.width * sx), round(logo.height * sy)
    img = logo if (w, h) == logo.size else logo.resize((w, h), Image.LANCZOS)
    # anchor at the bottom centre during the hop (feet on the ground), at the centre otherwise
    x = round(cx - w / 2); y = round(cy + logo.height / 2 - h + dy) if dy or sy != sx else round(cy - h / 2)
    frame.paste(img, (x, y))
    frame.save(f'{outdir}/{i:03d}.png')
