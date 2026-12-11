"""SHER skin: page backgrounds, knob filmstrips, switch/selector pictures and layout.conf from the panel editor's export.
Every position comes from the user's layout (layout/<file>.json): x, y, w, h in page pixels under the 30 px header.
Skin y = 86 (MPC header) + 30 (our header) + y.  Rings, labels, section bars and switch text are baked into the page;
knobs turn in place (126 px, 128-frame filmstrips, the size MORI found stable on the Force); switch levers and
selectors are pictures that follow their parameter, with invisible touch rows over them."""
import math, json, os, sys, math, base64, io
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'))
from PIL import Image, ImageDraw, ImageFont
import numpy as np

D = os.path.dirname(os.path.abspath(__file__)) + '/..'
LAYOUT = sys.argv[1] if len(sys.argv) > 1 else f'{D}/layout/panel_layout_final_v3.json'
ART = f'{D}/skinart'; os.makedirs(ART, exist_ok=True)
FONTS = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'), 'fonts')
FSB, FB = f'{FONTS}/TitilliumWeb-SemiBold.ttf', f'{FONTS}/TitilliumWeb-Bold.ttf'
W, PH, HDR, TOP = 1280, 598, 30, 86            # page under our header; MPC's header above
INK = (0, 0, 0, 255)
PANEL = (216, 216, 218, 255); TILE = (196, 197, 201, 255); DARK = (18, 18, 20, 255); CYAN = (61, 227, 246, 255)
L = json.load(open(LAYOUT))['items']
PRM = {p['key']: p for p in json.load(open(f'{D}/params.json'))['params']}
VMAP = {v: k for k, v in json.load(open(f'{D}/tools/vorm_map.json')).items() if v}
pg = lambda o: o.get('pg', 1)

# ---- which parameter each panel item drives ----
P1 = dict(k1='input', k3='fm', k5='trig', k6='adsr_a', k7='adsr_d', k8='adsr_s', k9='adsr_r', k10='fol_sens', k12='lfo_speed',
          k13='lfo_depth', k15='am', k16='trig', k17='ar_a', k18='ar_r', k19='par_ser', k20='byp_eff', k22='f1_freq', k23='f1_env',
          k24='f1_reso', k25='f1_lbh', k26='f1_corr', k27='harm', k28='f2_freq', k29='f2_env', k30='f2_reso', k31='f2_lbh', k32='f2_corr',
          t2='hi_eq', t11='sens_lim', t33='transpose', t34='track', t4='fm_src_sh', t14='ar_trig', lamp21='eff_on')
def key_of(o):
    if o['id'] in P1: return P1[o['id']]
    if o.get('param'): return VMAP[o['param']]
    return None

# ---- art sources ----
ASSET = json.load(open(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'), 'assets.json')))     # the editor's own ring / knob / section images
def asset_img(name):
    d = ASSET[name]; return Image.open(io.BytesIO(base64.b64decode(d.split(',', 1)[1]))).convert('RGBA')
LAYER4 = f'{D}/art/layer4.png'
BG_OPACITY = 0.6   # the background image, lighter than in the editor (asked 2026-12-10)

def fnt(path, px): return ImageFont.truetype(path, int(round(px)))

# Baked text is drawn 4x larger and scaled down: at panel sizes FreeType's hinting snaps glyph advances and opens
# gaps inside words ("AU DIO"); the editor (a browser) draws unhinted text, so this matches it.
_orig_text = ImageDraw.ImageDraw.text
def _ss_text(self, xy, text, fill=None, font=None, anchor=None, **kw):
    if not text or font is None or not getattr(font, 'path', None) or '\n' in text:
        return _orig_text(self, xy, text, fill=fill, font=font, anchor=anchor, **kw)
    S = 4; big = ImageFont.truetype(font.path, font.size * S); an = anchor or 'la'
    l, t, r, b = big.getbbox(text, anchor=an)
    X0 = math.floor(xy[0] + (l - 8) / S); Y0 = math.floor(xy[1] + (t - 8) / S)
    w = math.ceil((r - l + 16) / S) + 2; h = math.ceil((b - t + 16) / S) + 2
    layer = Image.new('L', (w * S, h * S), 0)
    try:
        _orig_text(ImageDraw.Draw(layer), ((xy[0] - X0) * S, (xy[1] - Y0) * S), text, fill=255, font=big, anchor=an)
    except ValueError:      # a glyph the font has no outline for (the marker on its own): draw it as before
        return _orig_text(self, xy, text, fill=fill, font=font, anchor=anchor, **kw)
    self.bitmap((X0, Y0), layer.resize((w, h), Image.LANCZOS), fill=fill)
ImageDraw.ImageDraw.text = _ss_text
def tlen(f, t): return ImageFont.truetype(f.path, f.size * 4).getlength(t) / 4 if t else 0.0

def draw_label_text(img, o):
    """editor .it.lab: Titillium SemiBold, centred lines, line-height 1.05, '◄►' drawn as two triangles"""
    d = ImageDraw.Draw(img); fs = o['fs']; f = fnt(FSB, fs)
    lines = str(o['text']).split('\n'); lh = fs * 1.05
    cx, cy = o['x'] + o['w'] / 2, HDR + o['y'] + o['h'] / 2
    y0 = cy - lh * len(lines) / 2
    for i, line in enumerate(lines):
        yy = y0 + lh * (i + 0.5)
        if '◄►' in line:
            a, b = line.split('◄►'); tri = 18; gap = 4
            wa, wb = tlen(f, a), tlen(f, b); tot = wa + gap + tri * 2 + gap + wb
            x = cx - tot / 2
            d.text((x, yy), a, font=f, fill=INK, anchor='lm'); x += wa + gap
            d.polygon([(x, yy), (x + tri, yy - 9), (x + tri, yy + 9)], fill=INK); x += tri
            d.polygon([(x + tri, yy), (x, yy - 9), (x, yy + 9)], fill=INK); x += tri + gap
            d.text((x, yy), b, font=f, fill=INK, anchor='lm')
        else:
            d.text((cx, yy), line, font=f, fill=INK, anchor='mm')

def paste_scaled(dst, src, cx, cy, size):
    s = src.resize((int(round(size)), int(round(size))), Image.LANCZOS)
    dst.alpha_composite(s, (int(round(cx - s.width / 2)), int(round(cy - s.height / 2))))

# ---- VARIANT's light (tools/gen_skin.py in sunskiefer/VARIANT): one light from the top, the same shading, shine and
#      soft shadow 5 px under every raised part; plus a raised bevel round the page edge ----
from scipy import ndimage as ndi
_LV = np.array([0, -.5, .866]); _LV /= np.linalg.norm(_LV); _HV = _LV + np.array([0, 0, 1.]); _HV /= np.linalg.norm(_HV)
def _light(h):
    gy, gx = np.gradient(h); nx, ny = -gx * 1.1, -gy * 1.1; nl = np.sqrt(nx * nx + ny * ny + 1); nx, ny, nz = nx / nl, ny / nl, 1 / nl
    ndl = np.clip(nx * _LV[0] + ny * _LV[1] + nz * _LV[2], 0, 1); ndh = np.clip(nx * _HV[0] + ny * _HV[1] + nz * _HV[2], 0, 1)
    flat = (.33 + .10) + .52 * _LV[2]
    return ((.33 + .10 * nz) + .52 * ndl) / flat, .10 * ndh ** 38 - .10 * (_HV[2] ** 38)
def lit_up(img, edge, shine=True):
    """light a raised part from the top: its outline is the height map (a rounded edge 'edge' px wide)"""
    a = np.array(img.convert('RGBA')).astype(float); al = a[..., 3] / 255
    if al.max() == 0: return img
    d = ndi.distance_transform_edt(al > .5); t = np.clip(d / max(1.0, edge), 0, 1)
    sh, sp = _light(ndi.gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * 14, 1.0))
    a[..., :3] = np.clip(a[..., :3] / 255 * sh[..., None] + (sp[..., None] * .9 if shine else 0), 0, 1) * 255
    return Image.fromarray(a.astype(np.uint8))
def finish_page(bg, mask):
    """VARIANT's drop shadow under every raised part (blur 5, 5 px down, 45 %), then the raised 10 px bevel round the page"""
    a = np.array(bg.convert('RGB')).astype(float) / 255
    m = np.asarray(mask).astype(float) / 255
    sh = ndi.shift(ndi.gaussian_filter(m, 5), (5, 0), order=1)
    a = a * (1 - .45 * np.clip(sh, 0, 1)[..., None] * (m < .5)[..., None])
    pg_ = np.pad(np.ones(m.shape), 1, constant_values=0); dist = ndi.distance_transform_edt(pg_)[1:-1, 1:-1]
    t = np.clip(dist / 10, 0, 1); shd, spc = _light(ndi.gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * 10, 1.0))
    a = a * shd[..., None] + spc[..., None] * .9
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def add_mask(mask, img, x, y):
    lay = Image.new('L', mask.size, 0); al = img.convert('RGBA').split()[3]
    lay.paste(al, (int(round(x)), int(round(y)))); mask.paste(255, (0, 0), lay)
SW = {k: Image.open(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'), 'switch', f'sw_{k}.png')).convert('RGBA') for k in ('up', 'mid', 'down', 'left', 'right')}
SW = {k: lit_up(v, v.width * 0.06, shine=False) for k, v in SW.items()}   # chrome art has its own shine
LH = 1.1
SW_GROW = 1.5   # switch pictures 1.5x bigger than the editor's, same centre (the text keeps its size)

def switch_geom(o):
    """editor .it.sw layout: title row, then [switch image][gap 6][option lines spaced over the image height]"""
    fs, ss = o['fs'], o['ss']; f = fnt(FB, fs); lh = fs * LH
    hz = o['pos'][0] == 'left'
    opts = o['opts']; has_opts = any(opts)
    tw = tlen(f, o['title']) if o.get('title') else 0
    if hz:
        ow = [tlen(f, t) if t else 0 for t in opts]
        row_w = ss + (ow[0] + 6 if opts[0] else 0) + (ow[1] + 6 if opts[1] else 0); row_h = ss
    else:
        ow = max([tlen(f, t) for t in opts if t] or [0])
        row_w = ss + (6 + ow if has_opts else 0); row_h = max(ss, lh * len(opts)) if has_opts else ss
    cw = max(row_w, tw); ch = row_h + (lh if o.get('title') else 0)
    cx, cy = o['x'] + o['w'] / 2, HDR + o['y'] + o['h'] / 2
    x0, y0 = cx - cw / 2, cy - ch / 2
    title = (cx, y0 + lh / 2) if o.get('title') else None
    ry = y0 + (lh if o.get('title') else 0)
    rx = cx - row_w / 2
    if hz:
        img = (rx + (ow[0] + 6 if opts[0] else 0), ry, ss)
        texts = []
        if opts[0]: texts.append((opts[0], rx, ry + row_h / 2, 'lm'))
        if opts[1]: texts.append((opts[1], img[0] + ss + 6, ry + row_h / 2, 'lm'))
        rows = [(rx, ry, row_w / 2, row_h), (rx + row_w / 2, ry, row_w / 2, row_h)]
    else:
        img = (rx, ry + (row_h - ss) / 2, ss)
        texts = []; n = len(opts)
        for i, t in enumerate(opts):
            if t: texts.append((t, rx + ss + 6, ry + (lh / 2 if n == 1 else lh / 2 + i * (row_h - lh) / (n - 1)), 'lm'))
        rows = [(rx, ry + i * row_h / n, row_w, row_h / n) for i in range(n)]
    return dict(f=f, title=title, img=img, texts=texts, rows=rows, box=(x0, y0, cw, ch))

def selector_geom(o):
    """editor .it.rotsel: title row, then [knob][gap 6][options stacked, '▸ ' on the current one]"""
    fs, ks = o['fs'], o['ks']; f = fnt(FB, fs); lh = fs * LH; n = len(o['opts'])
    mark_w = max(tlen(f, '▸ '), tlen(f, '  '))
    ow = mark_w + max(tlen(f, t) for t in o['opts'])
    col_h = lh * n; row_w = ks + 6 + ow; row_h = max(ks, col_h)
    tw = tlen(f, o['title']) if o.get('title') else 0
    cw = max(row_w, tw); ch = row_h + (lh if o.get('title') else 0)
    cx, cy = o['x'] + o['w'] / 2, HDR + o['y'] + o['h'] / 2
    x0, y0 = cx - cw / 2, cy - ch / 2
    ry = y0 + (lh if o.get('title') else 0); rx = cx - row_w / 2
    knob = (rx, ry + (row_h - ks) / 2, ks)
    ty0 = ry + (row_h - col_h) / 2
    lines = [(rx + ks + 6, ty0 + lh * (i + 0.5)) for i in range(n)]
    rows = [(rx, ty0 + lh * i, row_w, lh) for i in range(n)]
    return dict(f=f, title=(cx, y0 + lh / 2) if o.get('title') else None, knob=knob, lines=lines, rows=rows, mark_w=mark_w, box=(x0, y0, cw, ch))

# ---- knob filmstrips: the cap only (rings are baked), 77 px cap in a 126 px frame, 128 frames over -135..135 deg ----
from knob2_render import render as knob_render
H = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
KSTYLE = {'small_teal': ('small', None, '#10D0D0'), 'small_cyan': ('small', None, '#1EDFF3'), 'small_yellow': ('small', None, '#F6E657'),
          'small_orange': ('small', None, '#E08D5A'), 'small_orange2': ('small', None, '#F88F43'), 'small_white': ('small', None, '#EDEFF4'),
          'small_red': ('small', None, '#F26B61'), 'big_cyan': ('big', '#3DE3F6', '#EDEFF4')}
FR, FS_ = 128, 126
def knob_frame(style, ang, size):
    st, cap, ptr = KSTYLE[style]
    return knob_render(st, ang, cap_rgb=H(cap) if cap else (53, 53, 56), ptr_rgb=H(ptr), size=size)
def make_strip(style, cap_px):
    fn = f'{ART}/knob_{style}_{int(cap_px)}_lit.png'
    if os.path.exists(fn): return os.path.basename(fn)
    strip = Image.new('RGBA', (FS_, FS_ * FR), (0, 0, 0, 0))
    for i in range(FR):
        k = lit_up(knob_frame(style, -135 + 270 * i / (FR - 1), 200).resize((int(cap_px), int(cap_px)), Image.LANCZOS), cap_px * 0.07)
        strip.alpha_composite(k, ((FS_ - k.width) // 2, i * FS_ + (FS_ - k.height) // 2))
    strip.save(fn); print('strip', os.path.basename(fn), flush=True)
    return os.path.basename(fn)

# ---- per page: background + widgets ----
out = ['# SHER panel: generated by tools/genlayout.py from %s (exact x/y/w/h from the panel editor)' % os.path.basename(LAYOUT),
       'theme_accent=3de3f6', 'theme_accent_hi=8beff9', '']
TABS = {1: 'PANEL', 2: 'MORE'}
lamp_done = False
for page in (1, 2):
    items = [o for o in L if pg(o) == page]
    bg = Image.new('RGBA', (W, HDR + PH), PANEL)
    d = ImageDraw.Draw(bg)
    # our header stripe (the background image is placed over it, as in the editor)
    d.rectangle([0, 0, W, HDR - 1], fill=TILE); d.line([0, HDR - 1, W, HDR - 1], fill=INK, width=2)
    d.text((14, HDR / 2), 'SHER', font=fnt(FB, 24), fill=INK, anchor='lm')
    widgets, qkeys, top_widgets, qextra, sw_widgets = [], [], [], [], []
    smask = Image.new('L', bg.size, 0)   # raised parts, for the shadows
    for o in items:                                   # editor layer order = drawing order
        t = o['t']
        if t == 'img':
            if os.path.exists(LAYER4):
                im = Image.open(LAYER4).convert('RGBA').resize((o['w'], o['h']), Image.LANCZOS)
                if BG_OPACITY < 1: im.putalpha(im.split()[3].point(lambda v: int(v * BG_OPACITY)))
                tmp = Image.new('RGBA', bg.size, (0, 0, 0, 0)); tmp.paste(im, (o['x'], HDR + o['y'])); bg.alpha_composite(tmp)
            continue
        if t == 'sec':
            im = asset_img('sec' + o['n']); a = np.array(im); a[..., :3] = 0; im = Image.fromarray(a).resize((o['w'], o['h']), Image.LANCZOS)
            tmp = Image.new('RGBA', bg.size, (0, 0, 0, 0)); tmp.paste(im, (o['x'], HDR + o['y'])); bg.alpha_composite(tmp); continue
        if t == 'lab':
            draw_label_text(bg, o); continue
        k = key_of(o)
        cx, cy = o['x'] + o['w'] / 2, HDR + o['y'] + o['h'] / 2
        if t == 'knob':
            paste_scaled(bg, asset_img('r_' + o['ring']), cx, cy, o['w'] * 1.53)
            strip = make_strip(o['knob'], o['w'] * 0.84)
            _fr = Image.open(f'{ART}/{strip}'); add_mask(smask, _fr.crop((0, FS_ * (FR // 2), FS_, FS_ * (FR // 2 + 1))), cx - FS_ / 2, cy - FS_ / 2)
            widgets.append('knob cx=%d cy=%d r=58 label="%s" key=%s strip=skinart/%s frames=%d ns=0 vs=0'
                           % (round(cx), round(TOP + cy), PRM[k]['name'], k, strip, FR))
            qkeys.append((k, cx, cy))
        elif t == 'sw':
            g = switch_geom(o)
            if g['title']: d.text(g['title'], o['title'], font=g['f'], fill=INK, anchor='mm')
            for s_, x, y, an in g['texts']: d.text((x, y), s_, font=g['f'], fill=INK, anchor=an)
            ix, iy, ss = g['img']
            scx, scy = ix + ss / 2, iy + ss / 2                 # the switch keeps its centre; only its picture grows
            sb = int(round(ss * SW_GROW))
            # the touch area is the whole box placed in the editor (title, switch and option text)
            bx, by, bw_, bh_ = o['x'], HDR + o['y'], o['w'], o['h']
            n = len(o['pos'])
            add_mask(smask, SW[o['pos'][0]].resize((sb, sb), Image.LANCZOS), scx - sb / 2, scy - sb / 2)
            # The switch is a knob: drag up or down on it (or turn its Q-Link) and the lever follows. Its filmstrip holds
            # the lever pictures (no knob is drawn); the frame is bigger than the lever so there is room to grab it.
            fs_ = int(min(126, max(sb + 8, min(bw_, bh_ + 24)))) // 2 * 2
            fx = min(max(bx + bw_ / 2 - fs_ / 2, scx + sb / 2 - fs_), scx - sb / 2)
            fy = min(max(by + bh_ / 2 - fs_ / 2, scy + sb / 2 - fs_), scy - sb / 2)
            fx, fy = int(round(fx)), int(round(fy))
            vert = o['pos'][0] == 'up'
            fn = 'swk_%s_%d_%d_%d_%d.png' % ('-'.join(o['pos']), sb, fs_, int(round(scx - fx)), int(round(scy - fy)))
            if not os.path.exists(f'{ART}/{fn}'):
                strip = Image.new('RGBA', (fs_, fs_ * FR), (0, 0, 0, 0))
                for f_ in range(FR):
                    j_ = int(round(f_ / (FR - 1) * (n - 1)))          # the host's option at this frame
                    p_ = o['pos'][n - 1 - j_] if vert else o['pos'][j_]   # vertical: the host lists it bottom-to-top
                    strip.alpha_composite(SW[p_].resize((sb, sb), Image.LANCZOS),
                                          (int(round(scx - fx - sb / 2)), f_ * fs_ + int(round(scy - fy - sb / 2))))
                strip.save(f'{ART}/{fn}')
            sw_widgets.append('knob cx=%d cy=%d r=%d bw=%d label="%s" key=%s strip=skinart/%s frames=%d ns=0 vs=0'
                              % (fx + fs_ // 2, TOP + fy + fs_ // 2, (fs_ - 10) // 2, fs_, PRM[k]['name'], k, fn, FR))
            qextra.append((k, bx + bw_ / 2, by + bh_ / 2))
        elif t == 'sel':
            g = selector_geom(o)
            if g['title']: d.text(g['title'], o['title'], font=g['f'], fill=INK, anchor='mm')
            kx, ky, ks = g['knob']; bx, by, bw_, bh_ = g['box']
            # one picture per option: rotated knob + the option list with the marker on the current one
            files = []
            n = len(o['opts'])
            for i in range(n):
                fn = f'sel_{k}_{i}.png'
                tl = o['fs'] * LH if g['title'] else 0
                ox, oy = bx, by + tl
                pic = Image.new('RGBA', (int(math.ceil(bw_)), int(math.ceil(bh_ - tl))), (0, 0, 0, 0))
                cap = knob_frame(o['knob'], -120 + 240 * i / (n - 1), 200).resize((ks, ks), Image.LANCZOS)
                pic.alpha_composite(cap, (int(round(kx - ox)), int(round(ky - oy))))
                pd = ImageDraw.Draw(pic)
                for j, (lx, ly) in enumerate(g['lines']):
                    pd.text((lx - ox, ly - oy), ('▸ ' if j == i else '') , font=g['f'], fill=INK, anchor='lm')
                    pd.text((lx - ox + g['mark_w'], ly - oy), o['opts'][j], font=g['f'], fill=INK, anchor='lm')
                pic.save(f'{ART}/{fn}'); files.append('skinart/' + fn)
            widgets.append('picture x=%d y=%d w=%d h=%d key=%s files="%s"' % (round(ox), round(TOP + oy), pic.width, pic.height, k, ','.join(files)))
            # the selector's knob is a real knob: drag up or down on it (or turn its Q-Link); the list follows
            fs_ = max(76, int(ks) + 20) // 2 * 2
            kcx, kcy = kx + ks / 2, ky + ks / 2
            fn = 'selk_%s_%d_%d.png' % (o['knob'], n, fs_)
            if not os.path.exists(f'{ART}/{fn}'):
                strip = Image.new('RGBA', (fs_, fs_ * FR), (0, 0, 0, 0))
                caps = [lit_up(knob_frame(o['knob'], -120 + 240 * j_ / (n - 1), 200).resize((int(ks), int(ks)), Image.LANCZOS), ks * 0.07) for j_ in range(n)]
                for f_ in range(FR):
                    strip.alpha_composite(caps[int(round(f_ / (FR - 1) * (n - 1)))], ((fs_ - int(ks)) // 2, f_ * fs_ + (fs_ - int(ks)) // 2))
                strip.save(f'{ART}/{fn}')
            sw_widgets.append('knob cx=%d cy=%d r=%d bw=%d label="%s" key=%s strip=skinart/%s frames=%d ns=0 vs=0'
                              % (round(kcx), round(TOP + kcy), (fs_ - 10) // 2, fs_, PRM[k]['name'], k, fn, FR))
            qextra.append((k, o['x'] + o['w'] / 2, HDR + o['y'] + o['h'] / 2))
        elif t == 'lamp':
            for st, col in (('off', (36, 92, 60, 255)), ('on', (60, 200, 120, 255))):
                lp = Image.new('RGBA', (o['w'], o['h']), (0, 0, 0, 0)); ld = ImageDraw.Draw(lp)
                r_ = 18; c0 = (o['w'] / 2, o['h'] / 2)
                ld.ellipse([c0[0] - r_, c0[1] - r_, c0[0] + r_, c0[1] + r_], fill=col, outline=INK, width=3)
                lit_up(lp, o['w'] * 0.12).save(f'{ART}/lamp_{st}.png')
            widgets.append('picture x=%d y=%d w=%d h=%d key=eff_on files="skinart/lamp_off.png,skinart/lamp_on.png"' % (o['x'], TOP + HDR + o['y'], o['w'], o['h']))
    Image.new('RGBA', (8, 8), (0, 0, 0, 0)).save(f'{ART}/clear.png')
    bg = finish_page(bg, smask); bg.save(f'{ART}/page{page}.png')
    out.append('[tab %s]' % TABS[page])
    out.append('art file=skinart/page%d.png x=0 y=%d w=%d h=%d fit=stretch' % (page, TOP, W, HDR + PH))
    out.append('readout cx=640 cy=%d w=520 h=28 label="" key=hdr_freq box=0 tsize=26 tcolor=000000 tweight=bold' % (TOP + HDR // 2))
    out.append('readout cx=1080 cy=%d w=380 h=28 label="" key=hdr_in box=0 tsize=26 tcolor=000000 tweight=bold talign=right' % (TOP + HDR // 2))
    out += sw_widgets + widgets + top_widgets   # switch knobs first: where a margin overlaps a real knob, the real knob is on top
    # Q-Links in screen reading order: top-left to the right, then down one row (a row = centres within 45 px)
    rows = []
    for q in sorted(qkeys + qextra, key=lambda q: q[2]):   # every control on the page: knobs, switches and selectors
        if rows and q[2] - rows[-1][0][2] <= 45: rows[-1].append(q)
        else: rows.append([q])
    seen = []
    for r in rows:
        for q in sorted(r, key=lambda q: q[1]):
            if q[0] not in seen: seen.append(q[0])
    chunks = [seen[i:i + 16] for i in range(0, len(seen), 16)]   # 16 Q-Links per MPC sub-page
    for n, ch in enumerate(chunks):
        out.append('qlinks "%s" = %s' % (TABS[page] + (' %d/%d' % (n + 1, len(chunks)) if len(chunks) > 1 else ''), ','.join(ch)))
    out.append('')

# ---- page 3: PRESET (the approved mockup) ----
bg = Image.new('RGBA', (W, HDR + PH), PANEL); d = ImageDraw.Draw(bg)
d.rectangle([0, 0, W, HDR - 1], fill=TILE); d.line([0, HDR - 1, W, HDR - 1], fill=INK, width=2)
d.text((14, HDR / 2), 'SHER', font=fnt(FB, 24), fill=INK, anchor='lm')
def rbox(dd, box, fill, r=14, w=3): dd.rounded_rectangle(box, r, fill=fill, outline=INK, width=w)
def shadow(img, box, r=14):
    from PIL import ImageFilter
    sh = Image.new('L', img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([box[0] + 3, box[1] + 6, box[2] + 3, box[3] + 6], r, fill=90)
    img.paste((150, 150, 154, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(5)))
def tri(dd, cx, cy, s, left):
    dd.polygon([(cx - s / 2, cy), (cx + s / 2, cy - s * 0.6), (cx + s / 2, cy + s * 0.6)] if left else [(cx + s / 2, cy), (cx - s / 2, cy - s * 0.6), (cx - s / 2, cy + s * 0.6)], fill=INK)
def button_art(name, w, h, label=None, arrow=None, lit=False):
    im = Image.new('RGBA', (w + 10, h + 12), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    shadow(im, (0, 0, w - 1, h - 1)); rbox(dd, (0, 0, w - 1, h - 1), CYAN if lit else TILE)
    f = fnt(FB, 30)
    if arrow and label:
        tw = tlen(f, label); tot = tw + 30; sx = (w - tot) / 2
        if arrow == 'l': tri(dd, sx + 11, h / 2, 22, True); dd.text((sx + 30, h / 2), label, font=f, fill=INK, anchor='lm')
        else: dd.text((sx, h / 2), label, font=f, fill=INK, anchor='lm'); tri(dd, sx + tw + 19, h / 2, 22, False)
    elif arrow: tri(dd, w / 2, h / 2, 28, arrow == 'l')
    elif label: dd.text((w / 2, h / 2), label, font=f, fill=INK, anchor='mm')
    # VARIANT's top light on the button face (drawn alone, then lit), over its shadow
    face = Image.new('RGBA', (w, h), (0, 0, 0, 0)); face.alpha_composite(im.crop((0, 0, w, h)))
    _sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); shadow(_sh, (0, 0, w - 1, h - 1))
    _sh.alpha_composite(lit_up(face, 9), (0, 0))
    _sh.save(f'{ART}/{name}{"_on" if lit else ""}.png'); return 'skinart/%s%s.png' % (name, '_on' if lit else '')
P3 = ['[tab PRESET]', 'art file=skinart/page3.png x=0 y=%d w=%d h=%d fit=stretch' % (TOP, W, HDR + PH),
      'readout cx=640 cy=%d w=520 h=28 label="" key=hdr_freq box=0 tsize=26 tcolor=000000 tweight=bold' % (TOP + HDR // 2),
      'readout cx=1080 cy=%d w=380 h=28 label="" key=hdr_in box=0 tsize=26 tcolor=000000 tweight=bold talign=right' % (TOP + HDR // 2)]
def btn(key, x, y, w, h, label=None, arrow=None):
    a = button_art('b_' + key, w, h, label, arrow); b = button_art('b_' + key, w, h, label, arrow, lit=True)
    P3.append('button cx=%d cy=%d label="" key=%s img=%s img_on=%s w=%d h=%d' % (x + w // 2, TOP + HDR + y + h // 2, key, a, b, w, h))
y = 18
btn('ps_prev10', 20, y, 120, 84, '10', 'l'); btn('ps_prev', 150, y, 100, 84, None, 'l')
shadow(bg, (262, HDR + y, 1018, HDR + y + 84)); rbox(d, (262, HDR + y, 1018, HDR + y + 84), DARK, 12)
P3.append('readout cx=640 cy=%d w=740 h=80 label="" key=preset_name box=0 tsize=40 tcolor=3de3f6 tweight=bold' % (TOP + HDR + y + 42))
btn('ps_next', 1030, y, 100, 84, None, 'r'); btn('ps_next10', 1140, y, 120, 84, '10', 'r')
# preset tiles: a 4 x 3 list over params pl_1..pl_12 (lit = the loaded preset)
gx, gy, tw_, th_, gap = 20, 120, 300, 92, 13
for lit in (False, True):
    im = Image.new('RGBA', (tw_, th_), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); rbox(dd, (0, 0, tw_ - 1, th_ - 1), CYAN if lit else TILE)
    lit_up(im, 9).save(f'{ART}/tile{"_lit" if lit else ""}.png')
for i in range(12):
    r, c = divmod(i, 4); shadow(bg, (gx + c * (tw_ + gap), HDR + gy + r * (th_ + gap), gx + c * (tw_ + gap) + tw_, HDR + gy + r * (th_ + gap) + th_))
P3.append('list x=%d y=%d w=%d h=%d cols=4 rows=3 th=%d gap=%d key=pl order=cols img=skinart/tile.png img_on=skinart/tile_lit.png tsize=28 tcolor=000000 tweight=bold talign=center'
          % (gx, TOP + HDR + gy, 4 * tw_ + 3 * gap, 3 * th_ + 2 * gap, th_, gap))
y = 448
btn('ps_page_prev', 20, y, 140, 90, 'PAGE', 'l')
shadow(bg, (172, HDR + y, 452, HDR + y + 90)); rbox(d, (172, HDR + y, 452, HDR + y + 90), DARK, 12)
P3.append('readout cx=312 cy=%d w=270 h=80 label="" key=ps_page_txt box=0 tsize=30 tcolor=3de3f6 tweight=bold' % (TOP + HDR + y + 45))
btn('ps_page_next', 464, y, 140, 90, 'PAGE', 'r')
btn('ps_save', 640, y, 190, 90, 'SAVE NEW'); btn('ps_over', 842, y, 200, 90, 'OVERWRITE'); btn('ps_del', 1054, y, 206, 90, 'DELETE')
NF = int(open(f'{D}/src/sher_presets.h').read().split('#define NFACTORY ')[1].split()[0])
d.text((W / 2, HDR + 571), 'FACTORY 1-%d  ·  USER %d-9999' % (NF, NF + 1), font=fnt(FB, 26), fill=INK, anchor='mm')
finish_page(bg, Image.new('L', bg.size, 0)).save(f'{ART}/page3.png')
P3.append('qlinks "PRESET" = preset,ps_page')
out += P3
open(f'{D}/layout.conf', 'w').write('\n'.join(out) + '\n')
print('layout.conf written:', sum(1 for l in out if l.split(' ')[0] in ('knob', 'picture', 'enum_v', 'enum_h', 'button', 'list', 'readout')), 'widgets')
