"""Build MORE (page 2) and MORE 2 (page 3) from the user's final page-1 layout.
Knobs and tiles sit on page 1's own slots (same x/y/size, labels at the same offset);
every item maps to one vørm parameter (param = vørm raw name)."""
import json, sys
from PIL import ImageFont
L = json.load(open(sys.argv[1])); out = sys.argv[2]
FB = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'fonts', 'TitilliumWeb-Bold.ttf'), 26)
P1 = {o['id']: o for o in L['items']}
lab_of = {o['id']: P1['l' + o['id'][1:]] for o in L['items'] if o['t'] == 'knob'}
# page-1 knob slots in reading order (rows as the user placed them)
ROWS = [['k1','k3','k5','k6','k7','k8','k9','k10','k12'], ['k13','k15','k16','k17','k18','k19','k20'],
        ['k22','k23','k24','k25','k26'], ['k28','k29','k30','k31','k32'], ['k27']]
TSLOTS = ['t34','t14','t33','t4','t2','t11']   # page-1 tile slots
# (label, vørm parameter, ring, knob style)
KN2 = [
 ('TRIM','Zuspielpegel dB','vee','small_teal'), ('NOISE','Input Rauschen','scale','small_teal'),
 ('HUM','Input Hum','scale','small_teal'), ('FM BLD','FM Durchschlag','scale','small_cyan'),
 ('FM SC','FM Sidechain Pegel','vee','small_cyan'), ('AM SC','AM Sidechain Pegel','vee','small_teal'),
 ('LFO BLD','LFO Bleed','scale','small_cyan'), ('A>SPD','ADSR to LFO Speed','vee','small_yellow'),
 ('A>DEP','ADSR to LFO Depth','vee','small_yellow'),
 ('FOL A','Follower Attack','scale','small_yellow'), ('FOL R','Follower Release','scale','small_yellow'),
 ('FOCUS','Follower Focus','vee','small_yellow'), ('OUT1>M','Out1 to Main','gauge','small_orange2'),
 ('ASYM','Out1 Asymmetrie','gauge','small_white'), ('WET','Wet Level dB','vee','small_white'),
 ('OUTPUT','Ausgangspegel dB','vee','small_white'),
 ('EQ LOW','Pre EQ Low dB','vee','small_white'), ('EQ MID','Pre EQ Mid dB','vee','small_white'),
 ('EQ HI','Pre EQ High dB','vee','small_white'), ('LO FRQ','Pre EQ Low Frequency','gauge','small_white'),
 ('HI FRQ','Pre EQ High Frequency','gauge','small_white'),
 ('WIDTH','Stereo Width','vee','small_white'), ('CEIL.','Output Ceiling','gauge','small_white'),
]
# (title, lines, default index, vørm parameter); single line = on/off tile
TL2 = [
 ('MOD SRC',['ADSR','FOLLOWER'],0,'Envelope Follower'),
 ('A RANGE',['MIN','A 2','A 3'],0,'ADSR Attack'), ('D RANGE',['MIN','D 2','D 3','D 4'],0,'ADSR Decay'),
 ('R RANGE',['MIN','R 3','R 6'],0,'ADSR Release'), (None,['CONT. TIMES'],1,'ADSR Continuous Times'),
 (None,['ADSR FAST'],0,'ADSR Fast'), (None,['AR ON'],1,'AR MIDI'), (None,['AR FAST A'],0,'AR Fast Attack'),
 (None,['AUDIO ADSR'],1,'Audio Trigger ADSR'), (None,['AUDIO AR'],1,'Audio Trigger AR'),
]
TL3 = [
 ('FOL SRC',['INTERNAL','FM SC','AM SC'],0,'Follower Source'), ('TRIG SRC',['INTERNAL','FM SC','AM SC'],0,'ADSR Trigger Source'),
 ('FM SRC',['INTERNAL','SC','INT + SC'],0,'FM Quelle'), ('FM BUS',['FM IN','AM IN'],0,'FM Sidechain Bus'),
 ('AM SRC',['INT (F2)','SC'],0,'AM Quelle'), ('AM BUS',['FM IN','AM IN'],1,'AM Sidechain Bus'),
 ('CHARACTER',['CLEAN','MEASURED','AGED','CUSTOM'],0,'Hardware Character'),
 ('VOICING',['FILTER/MOD','LFO REF','ADSR REF','FOL REF','FM REF','REF 961'],0,'Klangstand'),
 ('OUTPUTS',['OUT1','MAIN','OUT1 L MAIN R'],2,'Ausgang'), ('QUALITY',['LOW','MID','HIGH'],2,'Filter Quality'),
 (None,['ECO'],0,'Eco Processing'), ('SAFETY',['OFF','LIMIT','SOFT CLIP','HARD CLIP'],0,'Output Safety'),
 ('MONO IN',['L','R','L+R'],0,'Mono Input'), (None,['STEREO IN'],0,'Stereo Input'),
 ('STEREO OUT',['MAIN','OUT1'],0,'Stereo Output'), ('CURVE',['LINEAR','EQ POWER'],1,'Dry Wet Curve'),
 (None,['PRE EQ'],0,'Wet Pre EQ'), (None,['LFO SYNC'],0,'LFO Tempo Sync'), (None,['POWER'],1,'Bypass'),
]
def tile_size(title, lines):
    rows = ([title] if title else []) + lines
    w = max(134, round(max(FB.getlength(s) for s in rows)) + 26)
    h = max(70, 30 * len(rows) + 16)
    return w, h
items = []
slots = [k for r in ROWS for k in r]
# page 2: 23 knobs on the first 23 knob slots in row order, but keep row structure:
k2_slots = ROWS[0] + ROWS[1] + ROWS[2] + ROWS[3][:2]
assert len(k2_slots) == len(KN2)
for n, (sid, (lab, par, ring, kn)) in enumerate(zip(k2_slots, KN2), 1):
    s, l = P1[sid], lab_of[sid]
    items.append(dict(id=f'p2k{n}', pg=2, t='knob', label=lab, param=par, ring=ring, knob=kn, x=s['x'], y=s['y'], w=s['w'], h=s['h']))
    cx = l['x'] + l['w'] / 2
    items.append(dict(id=f'p2l{n}', pg=2, t='lab', text=lab, fs=36, x=round(cx - 71), y=l['y'], w=142, h=40))
def place_tiles(defs, page, slot_boxes):
    placed = [i for i in items if i['pg'] == page and i['t'] in ('knob', 'lab', 'tile')]
    hit = lambda a, c: a['x'] < c['x'] + c['w'] and c['x'] < a['x'] + a['w'] and a['y'] < c['y'] + c['h'] and c['y'] < a['y'] + a['h']
    free = list(slot_boxes)
    for n, (title, lines, on, par) in enumerate(defs, 1):
        w, h = tile_size(title, lines)
        for box in free:
            cx = box[0] + box[2] / 2
            t = dict(id=f'p{page}t{n}', pg=page, t='tile', title=title, lines=lines, on=on, param=par,
                     x=round(cx - w / 2), y=max(0, box[1]), w=w, h=h)
            if t['x'] >= 0 and t['x'] + w <= 1280 and t['y'] + h <= 588 and not any(hit(t, c) for c in placed):
                items.append(t); placed.append(t); free.remove(box); break
        else:
            # no page-1 slot left: same column as a page-1 slot, first free height (8 px steps)
            cols = sorted({b[0] + b[2] / 2 for b in slot_boxes})
            for y in range(0, 588 - h + 1, 8):
                for cx in cols:
                    t = dict(id=f'p{page}t{n}', pg=page, t='tile', title=title, lines=lines, on=on, param=par,
                             x=round(cx - w / 2), y=y, w=w, h=h)
                    if t['x'] >= 0 and t['x'] + w <= 1280 and not any(hit(t, c) for c in placed):
                        items.append(t); placed.append(t); break
                else: continue
                break
            else:
                raise SystemExit(f'no slot for {title or lines[0]} on page {page}')
# page 2 tiles: page-1 tile slots, then the knob slots page 2 leaves free (k30,k31,k32,k27)
tb2 = [(P1[t]['x'], P1[t]['y'], P1[t]['w']) for t in TSLOTS] + [(P1[k]['x'], P1[k]['y'] - 30, P1[k]['w']) for k in ['k30','k31','k32','k27']]
place_tiles(TL2, 2, tb2)
# page 3: tiles on page 1's knob slots (row order), then tile slots
tb3 = [(P1[k]['x'], P1[k]['y'] - 30, P1[k]['w']) for k in slots] + [(P1[t]['x'], P1[t]['y'], P1[t]['w']) for t in TSLOTS]
place_tiles(TL3, 3, tb3)
# same background image on every page
for o in L['items']:
    if o['t'] == 'img':
        for pg in (2, 3):
            c = dict(o); c['id'] = f'p{pg}{o["id"]}'; c['pg'] = pg; c['src'] = o['id']; items.insert(0, c)
json.dump(items, open(out, 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items;', sum(1 for i in items if i['t']=='knob'), 'knobs,', sum(1 for i in items if i['t']=='tile'), 'tiles')
