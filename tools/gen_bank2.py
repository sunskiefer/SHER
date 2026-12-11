"""The factory bank, second edition (data/factory_bank.json): INIT plus the other 95 presets that each move the whole panel, switches
included, from recipes by name; tools/check_bank.py then plays every preset and fixes its level / redraws any that sound
like another. The 96 names of the first bank are kept (their sound rebuilt), 96 new ones follow."""
import json, os, random, sys
D = os.path.dirname(os.path.abspath(__file__)) + '/..'
OLD = [b['name'] for b in json.load(open(f'{D}/data/factory_bank_v1.json'))]
NEW = """DEEP SPACE,IRON LUNG,VOWEL MACHINE,ROBOT CHOIR,RUBBER WALLS,GLASS RESONATOR,SINE STORM,ANALOG RAIN,MOLTEN CORE,
TALKBOX ECHO,METAL BIRDS,DIRT ROAD,SPIRAL STAIRS,BROKEN RADIO,FUZZ CATHEDRAL,LIQUID FIRE,ICE SHEET,THUNDER SUB,
ACID RAIN,DUB SIREN,WAH WALKER,FORMANT SHIFT,COMB TEETH,RING MOD BELL,GHOST NOTES,CHOKE HOLD,PUMP ACTION,
SIDE SWEEP,LASER PING,ZAP TRAIN,BUZZ SAW,GRIT GARDEN,DRONE MAKER,TAPE WARBLE,WOBBLE TOWER,SLOW BLOOM,
FAST GATE,TREMOLO BURN,HELICOPTER,SONAR,MOTOR CITY,STEAM PIPE,BELL TOWER,CRYSTAL PEAK,SUB QUAKE,
NASAL HORN,DIDGERIDOO,JAW HARP,THROAT SING,DUCK QUACK,CAT GROWL,BEE SWARM,WASP NEST,SNAKE HISS,
BOTTLE BLOW,WIND TUNNEL,SPRING TANK,METAL PLATE,DARK MATTER,NEBULA,PULSAR,QUASAR,ION DRIVE,
WARP CORE,ROCKET BURN,ORBIT,ECLIPSE,SOLAR WIND,COMET TAIL,RED GIANT,WHITE DWARF,BLACK HOLE,
EVENT HORIZON,PLASMA,FUSION,REACTOR,TURBINE,DYNAMO,FURNACE,FORGE,ANVIL,
HAMMER,CHISEL,RASP,FILE CUT,SANDPAPER,GRINDER,DRILL,LATHE,PRESS,RIVET,WELDER,CUTTER""".replace('\n', '').split(',')
NEW = [n.strip() for n in NEW if n.strip()][:96]
NAMES = ['INIT'] + OLD[1:]   # the 96 that are there, rebuilt (asked 2026-12-10: no new ones, more variation)

def U(r, a, b, nd=1): return round(r.uniform(a, b), nd)
def has(n, *w): return any(x in n for x in w)

def recipe(name, r):
    """a whole-panel setting for one preset: every section moves, switches too"""
    s = {}
    # drive and the filters
    s['input'] = U(r, 5.5, 10)
    s['f1_freq'], s['f2_freq'] = U(r, 2, 9), U(r, 2, 9)
    s['f1_reso'], s['f2_reso'] = U(r, 2, 9.5), U(r, 2, 9.5)
    s['f1_lbh'] = r.choice([0, 0, 2.5, 5, 5, 7.5, 10]) ; s['f2_lbh'] = r.choice([0, 2.5, 5, 5, 5, 7.5, 10])
    s['f1_corr'], s['f2_corr'] = U(r, 0, 10), U(r, 0, 10)
    s['par_ser'] = r.choice([0, U(r, 0, 10), 10, U(r, 3, 7)])
    s['harm'] = r.choice(['FREE'] * 5 + ['1', '1.5', '2', '3', '4', '5', '6', '7', '8', '9', '16'])
    s['out1_main'] = r.choice([0, 0, U(r, 0.2, 1, 2)])
    s['asym'] = r.choice([0, 0, U(r, 0.2, 1, 2)])
    # the gate: open, or the AR on the audio's own hits
    if r.random() < 0.35:
        s.update(ar_on='ON', audio_ar='ON', ar_a=U(r, 0, 3), ar_r=U(r, 2, 8), ar_fast=r.choice(['OFF', 'ON']), trig=U(r, -70, -45, 0),
                 sens_lim=r.choice(['NORMAL', 'SENSITRIG']))
    else:
        s['ar_on'] = 'OFF'
    # 1 to 3 modulators
    mods = r.sample(['lfo', 'adsr', 'fol', 'fm', 'am', 'track'], r.choice([1, 2, 2, 3]))
    if 'lfo' in mods:
        s.update(lfo_speed=U(r, 1, 9.5), lfo_depth=r.choice([-1, 1]) * U(r, 2, 9), lfo_sync=r.choice(['OFF', 'OFF', 'ON']))
        if r.random() < 0.3: s.update(a2spd=U(r, -3, 3), a2dep=U(r, -0.8, 0.8, 2))
        if r.random() < 0.2: s['lfo_bleed'] = U(r, 1, 5)
    if 'adsr' in mods or 'fol' in mods:
        s['f1_env'] = r.choice([-1, 1]) * U(r, 0.3, 1, 2); s['f2_env'] = r.choice([-1, 1, 0]) * U(r, 0.2, 1, 2)
    if 'adsr' in mods:
        s.update(mod_src='ADSR', audio_adsr='ON', adsr_a=U(r, 0, 4), adsr_d=U(r, 1, 7), adsr_s=U(r, -4, 3), adsr_r=U(r, 1, 7),
                 adsr_fast=r.choice(['OFF', 'ON']), trig=s.get('trig', U(r, -70, -45, 0)))
    if 'fol' in mods:
        s.update(mod_src='FOLLOWER', fol_sens=U(r, -1, 4), fol_a=U(r, 0, 6), fol_r=U(r, 1, 8), fol_focus=U(r, -1, 1, 2))
    if 'fm' in mods:
        s.update(fm=U(r, 1.5, 7), fm_src_sh=r.choice(['OCTAVER', 'QUINT', 'TRACK']))
        if r.random() < 0.3: s['fm_bleed'] = U(r, 1, 6)
    if 'am' in mods: s['am'] = U(r, 2, 8)
    if 'track' in mods:
        s.update(track=r.choice(['TRACK', 'TRACK LOW']), transpose=r.choice(['OFF', '+ OCTAVE', '+ QUINT']))
    # colour and output
    s['hi_eq'] = r.choice(['NORMAL', 'NORMAL', 'HI BOOST', 'HI CUT'])
    s['character'] = r.choice(['CLEAN', 'CLEAN', 'MEASURED', 'AGED'])
    if r.random() < 0.25: s.update(pre_eq='ON', eq_low=U(r, -12, 9, 0), eq_mid=U(r, -9, 9, 0), eq_hi=U(r, -12, 9, 0),
                                   eq_lof=r.choice([80, 120, 250, 400]), eq_hif=r.choice([2000, 3500, 6000]))
    if r.random() < 0.15: s['noise'] = U(r, 1, 4)
    if r.random() < 0.1: s['hum'] = U(r, 1, 4)
    s['width'] = U(r, 0.6, 1.8, 2)
    s['curve'] = r.choice(['EQ POWER', 'LINEAR'])
    s['byp_eff'] = r.choice([10, 10, 10, U(r, 7, 10)])
    s['safety'] = r.choice(['OFF', 'OFF', 'LIMIT', 'SOFT CLIP'])
    # the name's own character wins over chance
    if has(name, 'BASS', 'SUB', 'KICK', 'THUMP', 'QUAKE', 'GROWL', 'DEEP', 'THUNDER'):
        s.update(f1_freq=U(r, 1.8, 4.2), f2_freq=U(r, 2.5, 5), f1_lbh=r.choice([0, 0, 2.5]))
    if has(name, 'HIGHPASS', 'HAT', 'FIZZ', 'HISS', 'SANDPAPER', 'RASP', 'ICE', 'CRYSTAL', 'GLASS'):
        s.update(f1_lbh=10, f2_lbh=r.choice([7.5, 10]), f1_freq=U(r, 5, 8.5))
    if has(name, 'NOTCH', 'COMB', 'PHASE'): s.update(f1_lbh=5, f2_lbh=5, f1_corr=U(r, 8, 10), f2_corr=U(r, 0, 3))
    if has(name, 'BANDPASS', 'VOWEL', 'FORMANT', 'TALK', 'WAH', 'NASAL', 'THROAT', 'DUCK', 'JAW', 'DIDGER', 'HORN'):
        s.update(f1_lbh=5, f2_lbh=5, f1_reso=U(r, 6.5, 9), f2_reso=U(r, 6.5, 9), par_ser=U(r, 0, 3))
    if has(name, 'SERIAL', ' SER', 'SCREAM'): s['par_ser'] = 10
    if has(name, 'SELF OSC', 'SINE', 'BELL', 'PING', 'SONAR', 'RESONAT', 'LASER', 'PULSAR'): s.update(f1_reso=U(r, 9, 10), f2_reso=U(r, 8.5, 10))
    if has(name, 'OCT'): s['harm'] = '2'
    if has(name, 'FIFTH', 'QUINT'): s['harm'] = '1.5'
    for h in ('16', '9', '8', '7', '6', '5', '4', '3'):
        if name.endswith(' ' + h) or ('HARMONIC ' + h) in name: s['harm'] = h
    if has(name, 'FM', 'METAL', 'ZAP', 'RING', 'BUZZ', 'CHAOS', 'PLASMA'): s.update(fm=U(r, 4, 9), fm_src_sh=r.choice(['OCTAVER', 'QUINT', 'TRACK']))
    if has(name, 'LFO', 'WOBBLE', 'WARBLE', 'TREM', 'HELICOPTER', 'SWEEP', 'SIREN', 'ORBIT', 'THROB', 'SPIRAL'):
        s.update(lfo_speed=U(r, 2, 8), lfo_depth=r.choice([-1, 1]) * U(r, 4, 9))
    if has(name, 'SYNC', '1/'): s['lfo_sync'] = 'ON'
    if has(name, 'FOLLOW', 'WALKER'): s.update(mod_src='FOLLOWER', fol_sens=U(r, 1, 4), f1_env=U(r, 0.5, 1, 2), fol_a=U(r, 0, 3), fol_r=U(r, 2, 6))
    if has(name, 'TRACK'): s.update(track=r.choice(['TRACK', 'TRACK LOW']))
    if has(name, 'DRUM', 'KICK', 'SNARE', 'HAT', 'LOOP', 'BREAK', 'GATE', 'CHOKE', 'PUMP', 'PLUCK', 'HAMMER', 'ANVIL', 'RIVET', 'PRESS'):
        s.update(ar_on='ON', audio_ar='ON', ar_a=U(r, 0, 1.5), ar_r=U(r, 1.5, 5), trig=U(r, -65, -48, 0))
    if has(name, 'SWELL', 'BLOOM', 'PAD', 'SLOW'): s.update(ar_on='ON', audio_ar='ON', ar_a=U(r, 4, 7), ar_r=U(r, 5, 9), trig=U(r, -65, -50, 0))
    if has(name, 'DRIVE', 'BURN', 'FUZZ', 'GRIT', 'DIRT', 'MOLTEN', 'FURNACE', 'FORGE', 'CRUNCH', 'SMASH'): s.update(input=U(r, 9, 10), asym=U(r, 0.4, 1, 2))
    if has(name, 'CLEAN', 'WARM', 'TUBE'): s.update(input=U(r, 5.5, 7.5))
    if has(name, 'HI CUT', 'WARM', 'DARK'): s['hi_eq'] = 'HI CUT'
    if has(name, 'HI BOOST', 'BRIGHT', 'AIR'): s['hi_eq'] = 'HI BOOST'
    if has(name, 'LIMIT'): s.update(sens_lim='LIMIT')
    if has(name, 'WIDE', 'STEREO', 'SPACE', 'NEBULA'): s['width'] = U(r, 1.5, 2, 2)
    if has(name, 'MONO'): s['width'] = 0
    if has(name, 'NOISE', 'RAIN', 'STEAM', 'WIND'): s['noise'] = U(r, 3, 7)
    if has(name, 'HUM', 'MOTOR', 'DYNAMO', 'TURBINE', 'REACTOR'): s['hum'] = U(r, 3, 7)
    if has(name, 'VINTAGE', 'AGED', 'TAPE', 'RADIO'): s['character'] = 'AGED'
    if has(name, 'MAIN ONLY'): s['outputs'] = 'MAIN'
    if has(name, 'OUT1 ONLY'): s['outputs'] = 'OUT1'
    if has(name, 'WET DRY'): s['byp_eff'] = 5
    if has(name, 'SAFE'): s.update(safety='LIMIT', ceiling=-1)
    if has(name, 'SOFT CLIP'): s.update(safety='SOFT CLIP', ceiling=-3)
    if has(name, 'NEG'): s['f1_env'] = -abs(s.get('f1_env', 0.6) or 0.6)
    s['power'] = 'ON'
    return s

def build(seed_of):
    B = [dict(name='INIT', set={})]
    for i, n in enumerate(NAMES[1:], 1):
        B.append(dict(name=n, set=recipe(n, random.Random(seed_of.get(n, 0) * 1000003 + i * 7919 + 1961))))
    return B

if __name__ == '__main__':
    seeds = json.load(open(f'{D}/data/bank_seeds.json')) if os.path.exists(f'{D}/data/bank_seeds.json') else {}
    trims = json.load(open(f'{D}/data/bank_trims.json')) if os.path.exists(f'{D}/data/bank_trims.json') else {}
    B = build(seeds)
    for b in B:
        t = trims.get(b['name'])
        if t is None or b['name'] == 'INIT': continue
        if not isinstance(t, dict): t = dict(output=t)
        b['set']['output'] = round(max(-24, min(24, t.get('output', 0))), 1)
        if t.get('limit'): b['set'].update(safety='LIMIT', ceiling=-1)
    json.dump(B, open(f'{D}/data/factory_bank.json', 'w'), indent=1)
    print(len(B), 'presets')
