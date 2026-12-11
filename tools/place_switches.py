"""Move switches next to the control in their signal/control chain (user: page 1 for page-1 controls).
Sizes are measured like the editor draws them (Titillium Web Bold 22 px, 48 px switch)."""
import json, sys
from PIL import ImageFont
F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'fonts', 'TitilliumWeb-Bold.ttf'), 22)
L = json.load(open(sys.argv[1]))['items']
I = {o['id']: o for o in L}
LH, SS = 24.2, 48
def sw_size(o):
    if o['t'] == 'tile':
        return o['w'], o['h']
    lines = o.get('lines') or []
    if o['id'] in ('t2', 't11', 't33', 't34'): opts, title = [lines[0], '', lines[1]], None
    elif o['id'] == 't14': opts, title = ['', ''], lines[0]
    elif len(lines) == 1: opts, title = ['ON', 'OFF'], lines[0]
    else: opts, title = lines, o.get('title')
    ow = max([F.getlength(t) for t in opts if t] or [0])
    rw = SS + (6 + ow if ow else 0); rh = max(SS, LH * len(opts) if ow else SS)
    w = max(rw, F.getlength(title) if title else 0) + 4; h = rh + (LH if title else 0) + 2
    return round(w), round(h)
# switch id -> (page, anchor control id)
MOVE = {
 'p2t1': (1, 'k9'), 'p2t4': (1, 'k9'), 'p3t1': (1, 'k10'),
 'p2t2': (1, 'k6'), 'p2t6': (1, 'k6'), 'p2t3': (1, 'k7'), 'p2t5': (1, 'k7'),
 'p2t9': (1, 'k5'), 'p3t2': (1, 'k5'),
 'p2t10': (1, 'k16'), 'p2t7': (1, 'k17'), 'p2t8': (1, 'k18'),
 'p3t3': (1, 'k3'), 'p3t4': (1, 'k3'), 'p3t5': (1, 'k15'), 'p3t6': (1, 'k15'),
 'p3t18': (1, 'k12'),
 'p3t17': (2, 'p2k17'), 'p3t7': (2, 'p2k2'), 'p3t13': (2, 'p2k1'), 'p3t14': (2, 'p2k1'),
 'p3t16': (2, 'p2k15'), 'p3t9': (2, 'p2k16'), 'p3t15': (2, 'p2k16'), 'p3t12': (2, 'p2k23'),
 'p3t10': (2, 'p2k23'), 'p3t11': (2, 'p2k23'), 'p3t8': (2, 'p2k16'), 'p3t19': (2, 'p2k16'),
}
pg = lambda o: o.get('pg', 1)
def occupied(page, skip):
    return [o for o in L if pg(o) == page and o['t'] not in ('img', 'sec') and o['id'] not in skip]
hit = lambda a, c: a[0] < c['x'] + c['w'] and c['x'] < a[0] + a[2] and a[1] < c['y'] + c['h'] and c['y'] < a[1] + a[3]
moving = set(MOVE)
placed = {}   # id -> box on its new page
out = {}
for sid, (page, aid) in MOVE.items():
    o, a = I[sid], I[aid]
    w, h = sw_size(o)
    acx, acy = a['x'] + a['w'] / 2, a['y'] + a['h'] / 2
    occ = occupied(page, moving) + [dict(x=b[0], y=b[1], w=b[2], h=b[3]) for (p_, b) in placed.values() if p_ == page]
    def ovl(b, c):
        return max(0, min(b[0] + b[2], c['x'] + c['w']) - max(b[0], c['x'])) * max(0, min(b[1] + b[3], c['y'] + c['h']) - max(b[1], c['y']))
    sw_here = [dict(x=b[0], y=b[1], w=b[2], h=b[3]) for (p_, b) in placed.values() if p_ == page]
    base = occupied(page, moving)
    best = None
    for dy in range(-170, 171, 4):
        for dx in range(-200, 201, 4):
            x, y = round(acx + dx - w / 2), round(acy + dy - h / 2)
            if x < 0 or y < 0 or x + w > 1280 or y + h > 588: continue
            b = (x, y, w, h)
            if any(ovl(b, c) > 0 for c in sw_here): continue           # never on another switch
            kn = sum(ovl(b, c) for c in base if c['t'] == 'knob' or c['t'] == 'tile' or c['t'] == 'lamp')
            lb = sum(ovl(b, c) for c in base if c['t'] == 'lab')
            score = kn * 4 + lb * 1 + (dx * dx + dy * dy) * 0.6
            if best is None or score < best[0]: best = (score, x, y, kn + lb)
    _, x, y, clash = best
    placed[sid] = (page, (x, y, w, h))
    out[sid] = dict(pg=page, cx=x + w / 2, cy=y + h / 2, overlap_px=clash)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for k, v in out.items(): print(k, I[k].get('title') or (I[k].get('lines') or [''])[0], '-> page', v['pg'], 'near', MOVE[k][1], 'overlap px', v['overlap_px'])
