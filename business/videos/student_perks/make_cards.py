"""Render the silent 9:16 card video for the student perks short (no logos, plain text cards).
Each card starts at its script line time, slowly zooms, and the background drifts so no frame is frozen."""
import subprocess, math, os
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, DUR = 1080, 1920, 30, 50.0
F = '/usr/share/fonts/opentype/inter/'
def font(w, s): return ImageFont.truetype(F + {'b': 'Inter-ExtraBold.otf', 's': 'Inter-SemiBold.otf', 'm': 'Inter-Medium.otf'}[w] + '', s)
BG, INK, ACC, SOFT, CARD = (24, 22, 32), (250, 246, 236), (255, 179, 71), (176, 170, 190), (40, 37, 54)
CARDS = [  # (start, number, title, lines, accent)
 (0.0, '', 'Your college ID', ['is worth thousands', 'of rupees'], ACC),
 (6.0, '1', 'Google AI Plus', ['Free for 1 year', 'Claim by 31 Dec 2026', '18+ · card needed, cancel before renewal'], (120, 190, 255)),
 (13.0, '2', 'GitHub Student Pack', ['~15 free tools', 'Copilot · Codespaces · domain', 'From age 13'], (170, 140, 255)),
 (20.5, '3', 'Music for ₹69', ['Spotify Student', 'Apple Music Student', 'per month'], (110, 220, 150)),
 (27.0, '4', 'Cheaper flights', ['Air India: up to 10% off', '+10 kg baggage', '1 free date change'], (255, 140, 120)),
 (34.0, '5', 'Azure for Students', ['$100 cloud credit', 'No card needed', 'College email'], (90, 200, 230)),
 (41.0, '!', 'Your real ID only', ['Offers change:', 'check each page first', 'Fake IDs get accounts banned'], (255, 210, 90)),
 (47.0, '', 'Save & share', ['Send to a friend', 'in college', 'Checked 30 Nov 2026'], ACC),
]
def card_img(num, title, lines, acc):
    im = Image.new('RGBA', (940, 980), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 939, 979), 56, fill=CARD + (255,), outline=acc + (255,), width=6)
    y = 70
    if num:
        d.ellipse((370, y, 570, y + 200), fill=acc); tw = d.textlength(num, font=font('b', 130))
        d.text((470 - tw / 2, y + 22), num, font=font('b', 130), fill=BG); y += 250
    else: y += 60
    for s in (88, 80, 72, 64):
        if d.textlength(title, font=font('b', s)) < 860: break
    tw = d.textlength(title, font=font('b', s)); d.text((470 - tw / 2, y), title, font=font('b', s), fill=INK); y += s + 60
    d.line((300, y, 640, y), fill=acc, width=6); y += 50
    for i, ln in enumerate(lines):
        f = font('s' if i == 0 else 'm', 60 if i == 0 else 48)
        while d.textlength(ln, font=f) > 860: f = font('m', f.size - 4)
        tw = d.textlength(ln, font=f); d.text((470 - tw / 2, y), ln, font=f, fill=INK if i == 0 else SOFT); y += f.size + 34
    return im
imgs = [card_img(*c[1:]) for c in CARDS]
bg = Image.new('RGB', (W + 400, H + 400), BG); d = ImageDraw.Draw(bg)
for i in range(260):
    x, y = (i * 389) % (W + 400), (i * 701) % (H + 400); r = 3 + (i % 5) * 2
    d.ellipse((x - r, y - r, x + r, y + r), fill=(48, 44, 64))
out = os.path.join(os.path.dirname(__file__), 'video', 'perks_raw_9x16.mp4')
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', out], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)):
    t = n / FPS; k = max(i for i, c in enumerate(CARDS) if c[0] <= t)
    start = CARDS[k][0]; end = CARDS[k + 1][0] if k + 1 < len(CARDS) else DUR; u = (t - start) / (end - start)
    frame = bg.crop((int(200 + 160 * math.sin(t / 7)), int(200 + 160 * math.cos(t / 9)), 0, 0)) if False else bg.crop((int(200 + 160 * math.sin(t / 7)), int(200 + 160 * math.cos(t / 9)), int(200 + 160 * math.sin(t / 7)) + W, int(200 + 160 * math.cos(t / 9)) + H))
    appear = min(1.0, (t - start) / 0.35); ease = 1 - (1 - appear) ** 3
    sc = 0.9 + 0.1 * ease + 0.035 * u
    ci = imgs[k].resize((int(940 * sc), int(980 * sc)), Image.BILINEAR)
    if appear < 1: ci.putalpha(ci.getchannel('A').point(lambda a: int(a * ease)))
    cy = 1080 + int(40 * (1 - ease)) - ci.height // 2   # card sits in the lower middle; captions use the top
    frame.paste(ci, ((W - ci.width) // 2, cy), ci)
    d2 = ImageDraw.Draw(frame); d2.rounded_rectangle((90, 1800, 990, 1812), 6, fill=(60, 56, 78))
    d2.rounded_rectangle((90, 1800, 90 + int(900 * t / DUR), 1812), 6, fill=ACC)
    p.stdin.write(frame.tobytes())
p.stdin.close(); p.wait(); print('wrote', out)
