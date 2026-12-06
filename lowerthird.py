"""Santa-sleigh lower third generator (The Arrival 2026).

make(name, place, out_path, mode, progress) renders an 8.6 s 1920x1080 clip:
the sleigh flies in from the left with the name on its side, a "Come Aboard!"
ribbon pops up, then it flies off to the right.
mode: "green" (MP4 on chroma green) or "alpha" (ProRes 4444 .mov with transparency).
"""
import io, math, os, random, subprocess, sys
import resvg_py
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
F_NAME = os.path.join(BASE, 'fonts', 'Cinzel.ttf')
F_BAN = os.path.join(BASE, 'fonts', 'BerkshireSwash-Regular.ttf')
W, H, FPS = 1920, 1080, 30
GOLD, RED, NAVY = '#E1AD01', '#B3121B', '#0B1F4B'
SW = TOP = GW = GH = 0

def legs(x, y, a1, a2, col):
    # hip at (x,y); thigh angle a1, shin angle a2 (deg from straight down, + = forward/right)
    t = math.radians(a1); k = (x + 45*math.sin(t), y + 45*math.cos(t))
    s = math.radians(a2); h = (k[0] + 42*math.sin(s), k[1] + 42*math.cos(s))
    return (f'<polyline points="{x},{y} {k[0]:.1f},{k[1]:.1f} {h[0]:.1f},{h[1]:.1f}" fill="none" '
            f'stroke="{col}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{h[0]:.1f}" cy="{h[1]:.1f}" r="8" fill="#3b2412"/>')

def reindeer(rx, ry, ph, nose):
    c, cl, cd = '#8B5A2B', '#C89A63', '#6E4420'
    s = math.sin(ph)
    out = []
    # far legs (darker)
    out.append(legs(rx+175, ry+215, 55+25*s, -10+30*s, cd))
    out.append(legs(rx+65, ry+210, -60-25*s, 20-30*s, cd))
    # tail, body, belly
    out.append(f'<ellipse cx="{rx+22}" cy="{ry+180}" rx="16" ry="10" fill="#fff" transform="rotate(-30 {rx+22} {ry+180})"/>')
    out.append(f'<ellipse cx="{rx+120}" cy="{ry+200}" rx="100" ry="46" fill="{c}"/>')
    out.append(f'<ellipse cx="{rx+125}" cy="{ry+222}" rx="70" ry="20" fill="{cl}"/>')
    # neck + head
    out.append(f'<path d="M{rx+170},{ry+170} C{rx+200},{ry+150} {rx+210},{ry+120} {rx+225},{ry+95} '
               f'L{rx+250},{ry+108} C{rx+235},{ry+150} {rx+230},{ry+190} {rx+205},{ry+215} Z" fill="{c}"/>')
    out.append(f'<ellipse cx="{rx+248}" cy="{ry+95}" rx="40" ry="24" fill="{c}" transform="rotate(12 {rx+248} {ry+95})"/>')
    out.append(f'<ellipse cx="{rx+270}" cy="{ry+104}" rx="20" ry="14" fill="{cl}"/>')
    out.append(f'<circle cx="{rx+289}" cy="{ry+104}" r="{11 if nose=="red" else 8}" fill="{"#E8141E" if nose=="red" else "#2a1a10"}"/>')
    if nose == 'red':
        out.append(f'<circle cx="{rx+289}" cy="{ry+104}" r="22" fill="#ff4040" opacity="0.25"/>')
    out.append(f'<circle cx="{rx+246}" cy="{ry+86}" r="5" fill="#1a1a1a"/><circle cx="{rx+247.5}" cy="{ry+84.5}" r="1.6" fill="#fff"/>')
    out.append(f'<ellipse cx="{rx+222}" cy="{ry+80}" rx="16" ry="7" fill="{cd}" transform="rotate(-35 {rx+222} {ry+80})"/>')
    # antlers
    ant = '#5A3A1A'
    for dx in (0, 14):
        bx, by = rx+232+dx, ry+75
        out.append(f'<path d="M{bx},{by} C{bx-8},{by-30} {bx-30},{by-45} {bx-40},{by-70} '
                   f'M{bx-12},{by-30} L{bx+8},{by-52} M{bx-26},{by-48} L{bx-12},{by-72} M{bx-32},{by-58} L{bx-58},{by-66}" '
                   f'fill="none" stroke="{ant}" stroke-width="{7 if dx else 6}" stroke-linecap="round"/>')
    # collar with bells
    out.append(f'<path d="M{rx+180},{ry+160} C{rx+200},{ry+180} {rx+225},{ry+175} {rx+240},{ry+150}" fill="none" stroke="{RED}" stroke-width="12" stroke-linecap="round"/>')
    for bx, by in ((rx+195, ry+178), (rx+215, ry+180), (rx+233, ry+170)):
        out.append(f'<circle cx="{bx}" cy="{by}" r="7" fill="{GOLD}" stroke="#8a6a00" stroke-width="1.5"/>')
    # saddle strap
    out.append(f'<path d="M{rx+95},{ry+156} L{rx+95},{ry+244}" stroke="{RED}" stroke-width="14"/>')
    out.append(f'<path d="M{rx+95},{ry+156} L{rx+95},{ry+244}" stroke="{GOLD}" stroke-width="3" stroke-dasharray="6 8"/>')
    # near legs
    out.append(legs(rx+185, ry+220, 45-25*s, -20-30*s, c))
    out.append(legs(rx+55, ry+215, -50+25*s, 30+30*s, c))
    return '\n'.join(out)

def santa(x, y, wave):
    o = []
    # sack of gifts behind
    o.append(f'<path d="M{x-30},{y+150} C{x-70},{y+90} {x-40},{y+30} {x-5},{y+40} C{x+20},{y+60} {x+20},{y+120} {x+10},{y+150} Z" fill="#2E6B3F"/>')
    o.append(f'<rect x="{x-45}" y="{y+18}" width="34" height="30" rx="3" fill="{GOLD}" transform="rotate(-12 {x-28} {y+33})"/>')
    o.append(f'<rect x="{x-32}" y="{y+18}" width="7" height="30" fill="{RED}" transform="rotate(-12 {x-28} {y+33})"/>')
    # body
    o.append(f'<ellipse cx="{x+70}" cy="{y+120}" rx="72" ry="74" fill="{RED}"/>')
    o.append(f'<rect x="{x+62}" y="{y+60}" width="16" height="110" fill="#fff"/>')
    o.append(f'<rect x="{x}" y="{y+118}" width="140" height="18" fill="#1a1a1a"/>')
    o.append(f'<rect x="{x+58}" y="{y+114}" width="26" height="26" rx="3" fill="none" stroke="{GOLD}" stroke-width="5"/>')
    # waving arm (back)
    a = math.radians(-35 + 18*math.sin(wave))
    ex, ey = x+30 - 70*math.sin(a)*-1, y+75 - 70*math.cos(a)
    o.append(f'<line x1="{x+30}" y1="{y+85}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{RED}" stroke-width="26" stroke-linecap="round"/>')
    o.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="15" fill="#fff"/>')
    # head
    hx, hy = x+72, y+20
    o.append(f'<circle cx="{hx}" cy="{hy}" r="36" fill="#F2C9A0"/>')
    o.append(f'<path d="M{hx-38},{hy+2} C{hx-45},{hy+70} {hx-5},{hy+95} {hx+10},{hy+85} C{hx+40},{hy+80} {hx+48},{hy+45} {hx+38},{hy+4} '
             f'C{hx+25},{hy+22} {hx-25},{hy+22} {hx-38},{hy+2} Z" fill="#fff"/>')
    o.append(f'<path d="M{hx-8},{hy+24} C{hx-20},{hy+16} {hx-26},{hy+28} {hx-14},{hy+30} M{hx+12},{hy+24} C{hx+24},{hy+16} {hx+30},{hy+28} {hx+18},{hy+30}" fill="#fff" stroke="#e8e8e8" stroke-width="2"/>')
    o.append(f'<circle cx="{hx+3}" cy="{hy+14}" r="7" fill="#E79A7E"/>')
    o.append(f'<circle cx="{hx-10}" cy="{hy+2}" r="4" fill="#222"/><circle cx="{hx+18}" cy="{hy+2}" r="4" fill="#222"/>')
    o.append(f'<circle cx="{hx-18}" cy="{hy+14}" r="7" fill="#F09A8A" opacity="0.6"/><circle cx="{hx+28}" cy="{hy+14}" r="7" fill="#F09A8A" opacity="0.6"/>')
    # hat
    o.append(f'<path d="M{hx-36},{hy-14} C{hx-30},{hy-70} {hx+20},{hy-80} {hx+40},{hy-14} Z" fill="{RED}"/>')
    o.append(f'<path d="M{hx-20},{hy-55} C{hx-50},{hy-75} {hx-75},{hy-50} {hx-80},{hy-25}" fill="none" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>')
    o.append(f'<circle cx="{hx-82}" cy="{hy-20}" r="14" fill="#fff"/>')
    o.append(f'<rect x="{hx-44}" y="{hy-24}" width="92" height="20" rx="10" fill="#fff"/>')
    # rein arm (front)
    o.append(f'<path d="M{x+110},{y+90} C{x+150},{y+110} {x+175},{y+105} {x+195},{y+95}" fill="none" stroke="{RED}" stroke-width="26" stroke-linecap="round"/>')
    o.append(f'<circle cx="{x+200}" cy="{y+94}" r="15" fill="#1a1a1a"/>')
    return '\n'.join(o), (x+205, y+94)

def group_svg(ph):
    T = TOP
    by = T + 140   # sleigh top edge-ish
    sx = 10
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{GW}" height="{GH}">']
    sv, hand = santa(sx+45, T+45, ph*0.6)
    o.append(sv)
    # reindeer positions (second reindeer, lead)
    r2x, r2y = SW+40, T+40 + 6*math.sin(ph+1)
    r1x, r1y = SW+330, T+20 + 6*math.sin(ph+2)
    # reins + traces (behind reindeer)
    for rx, ry in ((r2x, r2y), (r1x, r1y)):
        o.append(f'<path d="M{hand[0]},{hand[1]} Q{(hand[0]+rx+215)/2},{hand[1]+40} {rx+215},{ry+168}" fill="none" stroke="{GOLD}" stroke-width="3"/>')
    o.append(f'<path d="M{SW-10},{by+70} L{r2x+90},{r2y+200} M{r2x+170},{r2y+200} L{r1x+90},{r1y+200}" fill="none" stroke="#5A3A1A" stroke-width="5"/>')
    o.append(reindeer(r2x, r2y, ph+1.3, 'black'))
    o.append(reindeer(r1x, r1y, ph, 'red'))
    # sleigh runners
    ry_ = by + 185
    o.append(f'<path d="M{sx+120},{by+140} L{sx+110},{ry_} M{SW-110},{by+140} L{SW-100},{ry_}" stroke="{GOLD}" stroke-width="9" stroke-linecap="round"/>')
    o.append(f'<path d="M{sx+20},{ry_} L{SW+20},{ry_} C{SW+75},{ry_} {SW+85},{ry_-45} {SW+50},{ry_-55} C{SW+30},{ry_-60} {SW+25},{ry_-35} {SW+42},{ry_-32}" fill="none" stroke="{GOLD}" stroke-width="10" stroke-linecap="round"/>')
    # sleigh body
    b = by
    body = (f'M{sx+60},{b+150} L{SW-60},{b+150} C{SW-10},{b+150} {SW+20},{b+110} {SW+25},{b+60} '
            f'C{SW+28},{b+25} {SW-5},{b+15} {SW-20},{b+38} C{SW-28},{b+52} {SW-10},{b+62} {SW-2},{b+50} '
            f'C{SW-20},{b+20} {SW-60},{b+20} {SW-90},{b+20} L{sx+120},{b+20} '
            f'C{sx+90},{b+10} {sx+60},{b-10} {sx+35},{b-12} C{sx+5},{b-14} {sx-2},{b+25} {sx+22},{b+28} '
            f'C{sx+38},{b+30} {sx+40},{b+10} {sx+26},{b+10} '
            f'C{sx+20},{b+20} {sx+15},{b+80} {sx+25},{b+120} C{sx+30},{b+140} {sx+40},{b+150} {sx+60},{b+150} Z')
    o.append(f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D32030"/><stop offset="1" stop-color="#7E0A12"/></linearGradient></defs>')
    o.append(f'<path d="{body}" fill="url(#g)" stroke="{GOLD}" stroke-width="7" stroke-linejoin="round"/>')
    # name panel
    o.append(f'<rect x="{sx+85}" y="{b+38}" width="{SW-sx-150}" height="96" rx="16" fill="{NAVY}" stroke="{GOLD}" stroke-width="4"/>')
    o.append(f'<rect x="{sx+93}" y="{b+46}" width="{SW-sx-166}" height="80" rx="11" fill="none" stroke="{GOLD}" stroke-width="1.5" opacity="0.8"/>')
    o.append('</svg>')
    return '\n'.join(o), (sx+85, b+38, SW-sx-150, 96)

NOLIG = ['-liga', '-dlig', '-clig', '-calt']

def _fonts(line1, line2):
    maxtw = W - 60 - 640 - 200
    sz = 58 if not line2 else 50
    while True:
        f1 = ImageFont.truetype(F_NAME, sz)
        f2 = ImageFont.truetype(F_NAME, min(34, sz - 12))
        try:
            f1.set_variation_by_axes([800]); f2.set_variation_by_axes([700])
        except Exception:
            pass
        tw = max(f1.getlength(line1), f2.getlength(line2) if line2 else 0)
        if tw <= maxtw or sz <= 24:
            return f1, f2, tw
        sz -= 2

def _svg_png(svg):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, skip_system_fonts=True)))).convert('RGBA')

def _sparkle(d, x, y, r, a, cx=0, cy=0):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.32
        an = k * math.pi / 4
        pts.append((x + rr * math.cos(an), y + rr * math.sin(an)))
    d.polygon(pts, fill=(255, 224, 120, int(255 * a)))

def _ribbon():
    fb = ImageFont.truetype(F_BAN, 46)
    bt = 'Come Aboard!'
    bw = int(fb.getlength(bt) + 120); bh = 86
    rib = Image.new('RGBA', (bw + 80, bh + 30), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    ox = 40
    rd.polygon([(0, 22), (ox+20, 22), (ox+20, bh+12), (0, bh+12), (18, (bh+34)/2)], fill='#9C7800')
    rd.polygon([(bw+80, 22), (bw+60, 22), (bw+60, bh+12), (bw+80, bh+12), (bw+62, (bh+34)/2)], fill='#9C7800')
    rd.rounded_rectangle([ox, 6, ox+bw, 6+bh], 14, fill=GOLD, outline='#FFF1B8', width=3)
    rd.text((ox+bw/2, 6+bh/2+2), bt, font=fb, fill=NAVY, anchor='mm')
    for sx in (ox+28, ox+bw-28):   # small four-point stars either side
        cy = 6 + bh/2; r = 11
        rd.polygon([(sx, cy-r), (sx+r*0.3, cy-r*0.3), (sx+r, cy), (sx+r*0.3, cy+r*0.3),
                    (sx, cy+r), (sx-r*0.3, cy+r*0.3), (sx-r, cy), (sx-r*0.3, cy-r*0.3)], fill=NAVY)
    return rib

def make(line1, line2, out_path, mode='green', progress=None):
    global SW, TOP, GW, GH
    line1 = line1.strip(); line2 = (line2 or '').strip()
    f1, f2, tw = _fonts(line1, line2)
    SW = int(max(520, tw + 200)); TOP = 110
    GW, GH = SW + 640, TOP + 360

    poses = []
    NPH = 8
    for i in range(NPH):
        svg, panel = group_svg(2 * math.pi * i / NPH)
        im = _svg_png(svg)
        d = ImageDraw.Draw(im)
        px, py, pw, _ = panel
        cx = px + pw / 2
        if line2:
            d.text((cx, py+34), line1, font=f1, fill=GOLD, anchor='mm')
            d.text((cx, py+73), line2, font=f2, fill='#F3E3B0', anchor='mm')
        else:
            d.text((cx, py+50), line1, font=f1, fill=GOLD, anchor='mm')
        poses.append(im)
        if progress: progress(0.08 * (i + 1) / NPH)

    rib = _ribbon()
    RIBX = max(200, panel[0] + panel[2] - rib.width + 60)
    ease_out = lambda t: 1 - (1 - t) ** 3
    ease_in = lambda t: t ** 3
    def back_out(t, s=2.2):
        t -= 1; return t*t*((s+1)*t + s) + 1

    T_IN, T_HOLD, T_OUT, T_END = 2.2, 6.2, 8.2, 8.6
    GY = H - GH - 25
    holdX = (W - GW) // 2
    startX, endX = -GW - 40, W + 60
    N = int(T_END * FPS)
    rnd = random.Random(7)
    parts = []

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    if mode == 'alpha':
        vargs = ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le']
        bg = None
    else:
        vargs = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart']
        bg = (0, 177, 64, 255)
    flags = 0x08000000 if os.name == 'nt' else 0   # CREATE_NO_WINDOW
    proc = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                             '-r', str(FPS), '-i', '-', *vargs, out_path],
                            stdin=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
    prevx = startX
    try:
        for i in range(N):
            t = i / FPS
            if t < T_IN:
                x = startX + (holdX - startX) * ease_out(t / T_IN)
            elif t < T_HOLD:
                x = holdX
            else:
                x = holdX + (endX - holdX) * ease_in(min(1, (t - T_HOLD) / (T_OUT - T_HOLD)))
            y = GY + 10 * math.sin(t * 2.4)
            pose = poses[(i // 3) % NPH]
            fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            vx = x - prevx; prevx = x
            for _ in range(3 if abs(vx) > 1 else 1):
                parts.append([x + rnd.uniform(10, 120), y + GH - 70 + rnd.uniform(-10, 20),
                              rnd.uniform(-2.5, -0.5), rnd.uniform(-0.6, 1.4), 1.0, rnd.uniform(5, 12)])
            if abs(vx) < 1:
                for _ in range(2):
                    parts.append([x + rnd.uniform(20, SW), y + GH - 60 + rnd.uniform(0, 15),
                                  rnd.uniform(-0.8, 0.8), rnd.uniform(0.3, 1.2), 1.0, rnd.uniform(4, 9)])
            pl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl)
            for p in parts:
                p[0] += p[2]; p[1] += p[3]; p[4] -= 0.025
                if p[4] > 0: _sparkle(pd, p[0], p[1], p[5] * p[4], p[4])
            parts[:] = [p for p in parts if p[4] > 0]
            fr.alpha_composite(pl.filter(ImageFilter.GaussianBlur(4))); fr.alpha_composite(pl)
            fr.alpha_composite(pose, (int(round(x)), int(round(y))))
            tb = t - (T_IN - 0.15)
            if tb > 0:
                s = back_out(min(1, tb / 0.45)) if tb < 0.45 else 1.0
                if s > 0.02:
                    r = rib.resize((max(1, int(rib.width*s)), max(1, int(rib.height*s))), Image.LANCZOS)
                    ax = x + RIBX + rib.width/2 - r.width/2
                    ay = y + panel[1] - rib.height - 14 + (rib.height - r.height)
                    fr.alpha_composite(r, (int(ax), int(ay)))
            if bg:
                b = Image.new('RGBA', (W, H), bg); b.alpha_composite(fr); fr = b
            proc.stdin.write(fr.tobytes())
            if progress: progress(0.08 + 0.92 * (i + 1) / N)
        proc.stdin.close()
        err = proc.stderr.read().decode(errors='replace')
        if proc.wait() != 0:
            raise RuntimeError('ffmpeg failed: ' + err[-500:])
    except BaseException:
        proc.kill(); raise
    return out_path

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit('usage: lowerthird.py "Name" ["Place"] out.mp4 [green|alpha]')
    mode = a.pop() if a[-1] in ('green', 'alpha') else 'green'
    out = a.pop(); name = a[0]; place = a[1] if len(a) > 1 else ''
    make(name, place, out, mode, lambda f: print(f'\r{int(f*100)}%', end='', flush=True)); print()
