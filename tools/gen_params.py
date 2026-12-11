"""SHER parameter list: one source for params.json (wrapper/skin), src/sher_keys.h (engine) and the presets.
Order = VST index; never reorder, only append. `vorm` names the vørm fb01 0.29.3 parameter it mirrors."""
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'
P = []
def knob(key, name, lo, hi, df, vorm=None, unit='', disp=None):
    d = dict(key=key, name=name, min=lo, max=hi, default=df); d['_vorm'] = vorm
    if unit: d['unit'] = unit
    if disp: d['display'] = disp
    P.append(d)
def opt(key, name, options, df, vorm=None):
    P.append(dict(key=key, name=name, options=options, default=df, _vorm=vorm))
# ---- page 1: the panel ----
knob('input', 'INPUT', 0, 10, 8, 'Input')
knob('fm', 'FM', 0, 10, 0, 'FM')
knob('trig', 'TRIG', -90, 0, -58, 'Audio Trigger Threshold', 'dB')
knob('adsr_a', 'A', 0, 10, 0, 'Adsr')
knob('adsr_d', 'D', 0, 10, 0, 'aDsr')
knob('adsr_s', 'S', -5, 5, 0, 'SENS / Sustain')
knob('adsr_r', 'R', 0, 10, 0, 'adsR')
knob('fol_sens', 'SENS.', -5, 5, 0, 'Follower SENS')
knob('lfo_speed', 'SPEED', 0, 10, 6, 'LFO_Speed')
knob('lfo_depth', 'DEPTH', -10, 10, 0, 'LFO_Depth')
knob('am', 'AM', 0, 10, 0, 'AM')
knob('ar_a', 'AR A', 0, 10, 0, 'Ar')
knob('ar_r', 'AR R', 0, 10, 4, 'aR')
knob('par_ser', 'PAR SER', 0, 10, 0, 'ParSer')
knob('byp_eff', 'BYP EFF', 0, 10, 10, 'bypass')
knob('f1_freq', 'FREQ 1', 1, 10, 5, 'Filter1 Cutoff')
knob('f1_env', 'ENV 1', -1, 1, 0, 'EnvDepth1')
knob('f1_reso', 'RESO 1', 1, 10, 5, 'Reso1')
knob('f1_lbh', 'LBH 1', 0, 10, 0, 'LBH1')
knob('f1_corr', 'CORR 1', 0, 10, 5, 'BBLH1')
opt('harm', 'HARM.', ['FREE', '1', '1.5', '2', '3', '4', '5', '6', '7', '8', '9', '16'], 'FREE', 'Harmonics')
knob('f2_freq', 'FREQ 2', 1, 10, 5, 'Filter2 Cutoff')
knob('f2_env', 'ENV 2', -1, 1, 0, 'EnvDepth2')
knob('f2_reso', 'RESO 2', 1, 10, 5, 'Reso2')
knob('f2_lbh', 'LBH 2', 0, 10, 0, 'LBH2')
knob('f2_corr', 'CORR 2', 0, 10, 5, 'BBLH2')
# Sherman panel switches (no vørm parameter; built from the Sherman Filterbank 2 manual)
opt('hi_eq', 'HI BOOST/CUT', ['HI BOOST', 'NORMAL', 'HI CUT'], 'NORMAL')
opt('sens_lim', 'SENSITRIG/LIMIT', ['SENSITRIG', 'NORMAL', 'LIMIT'], 'NORMAL')
opt('transpose', '+OCT/+QUINT', ['+ OCTAVE', 'OFF', '+ QUINT'], 'OFF')
opt('track', 'TRACK', ['TRACK', 'OFF', 'TRACK LOW'], 'OFF')
opt('fm_src_sh', 'QUINT/OCT/TRACK', ['QUINT', 'OCTAVER', 'TRACK'], 'OCTAVER')
opt('ar_trig', 'AR TRIG', ['FREE', 'AR TRIG'], 'FREE')
# vørm switches that sit on page 1
opt('mod_src', 'MOD SRC', ['ADSR', 'FOLLOWER'], 'ADSR', 'Envelope Follower')
opt('a_rng', 'A RANGE', ['MIN', 'A 2', 'A 3'], 'MIN', 'ADSR Attack')
opt('d_rng', 'D RANGE', ['MIN', 'D 2', 'D 3', 'D 4'], 'MIN', 'ADSR Decay')
opt('r_rng', 'R RANGE', ['MIN', 'R 3', 'R 6'], 'MIN', 'ADSR Release')
opt('cont_t', 'CONT. TIMES', ['ON', 'OFF'], 'ON', 'ADSR Continuous Times')
opt('adsr_fast', 'ADSR FAST', ['ON', 'OFF'], 'OFF', 'ADSR Fast')
opt('ar_on', 'AR ON', ['ON', 'OFF'], 'ON', 'AR MIDI')
opt('ar_fast', 'AR FAST A', ['ON', 'OFF'], 'OFF', 'AR Fast Attack')
opt('audio_adsr', 'AUDIO ADSR', ['ON', 'OFF'], 'ON', 'Audio Trigger ADSR')
opt('audio_ar', 'AUDIO AR', ['ON', 'OFF'], 'ON', 'Audio Trigger AR')
opt('fol_src', 'FOL SRC', ['INTERNAL', 'FM SC', 'AM SC'], 'INTERNAL', 'Follower Source')
opt('trig_src', 'TRIG SRC', ['INTERNAL', 'FM SC', 'AM SC'], 'INTERNAL', 'ADSR Trigger Source')
opt('fm_src', 'FM SRC', ['INTERNAL', 'SC', 'INT + SC'], 'INTERNAL', 'FM Quelle')
opt('fm_bus', 'FM BUS', ['FM IN', 'AM IN'], 'FM IN', 'FM Sidechain Bus')
opt('am_src', 'AM SRC', ['INT (F2)', 'SC'], 'INT (F2)', 'AM Quelle')
opt('am_bus', 'AM BUS', ['FM IN', 'AM IN'], 'AM IN', 'AM Sidechain Bus')
opt('lfo_sync', 'LFO SYNC', ['ON', 'OFF'], 'OFF', 'LFO Tempo Sync')
# ---- page 2: MORE ----
knob('trim', 'TRIM', -72, 0, -27.6, 'Zuspielpegel dB', 'dB')
knob('noise', 'NOISE', 0, 10, 0, 'Input Rauschen')
knob('hum', 'HUM', 0, 10, 0, 'Input Hum')
knob('fm_bleed', 'FM BLD', 0, 10, 0, 'FM Durchschlag')
knob('fm_sc', 'FM SC', -24, 24, 0, 'FM Sidechain Pegel', 'dB')
knob('am_sc', 'AM SC', -24, 24, 0, 'AM Sidechain Pegel', 'dB')
knob('lfo_bleed', 'LFO BLD', 0, 10, 0, 'LFO Bleed')
knob('a2spd', 'A>SPD', -4, 4, 0, 'ADSR to LFO Speed')
knob('a2dep', 'A>DEP', -1, 1, 0, 'ADSR to LFO Depth')
knob('fol_a', 'FOL A', 0, 10, 0, 'Follower Attack')
knob('fol_r', 'FOL R', 0, 10, 0, 'Follower Release')
knob('fol_focus', 'FOCUS', -1, 1, 0, 'Follower Focus')
knob('out1_main', 'OUT1>M', 0, 1, 0, 'Out1 to Main')
knob('asym', 'ASYM', 0, 1, 0, 'Out1 Asymmetrie')
knob('wet', 'WET', -24, 24, 0, 'Wet Level dB', 'dB')
knob('output', 'OUTPUT', -24, 24, 0, 'Ausgangspegel dB', 'dB')
knob('eq_low', 'EQ LOW', -24, 12, 0, 'Pre EQ Low dB', 'dB')
knob('eq_mid', 'EQ MID', -24, 12, 0, 'Pre EQ Mid dB', 'dB')
knob('eq_hi', 'EQ HI', -24, 12, 0, 'Pre EQ High dB', 'dB')
knob('eq_lof', 'LO FRQ', 20, 1000, 250, 'Pre EQ Low Frequency', 'Hz')
knob('eq_hif', 'HI FRQ', 1000, 16000, 2500, 'Pre EQ High Frequency', 'Hz')
knob('width', 'WIDTH', 0, 2, 1, 'Stereo Width')
knob('ceiling', 'CEIL.', -24, 0, -1, 'Output Ceiling', 'dB')
opt('character', 'CHARACTER', ['CLEAN', 'MEASURED', 'AGED', 'CUSTOM'], 'CLEAN', 'Hardware Character')
opt('voicing', 'VOICING', ['FILTER/MOD', 'LFO REF', 'ADSR REF', 'FOL REF', 'FM REF', 'REF 961'], 'FILTER/MOD', 'Klangstand')
opt('outputs', 'OUTPUTS', ['OUT1', 'MAIN', 'OUT1 L MAIN R'], 'OUT1 L MAIN R', 'Ausgang')
opt('quality', 'QUALITY', ['LOW', 'MID', 'HIGH'], 'MID', 'Filter Quality')
opt('eco', 'ECO', ['ON', 'OFF'], 'OFF', 'Eco Processing')
opt('safety', 'SAFETY', ['OFF', 'LIMIT', 'SOFT CLIP', 'HARD CLIP'], 'OFF', 'Output Safety')
opt('mono_in', 'MONO IN', ['L', 'R', 'L+R'], 'L', 'Mono Input')
opt('stereo_in', 'STEREO IN', ['ON', 'OFF'], 'OFF', 'Stereo Input')
opt('stereo_out', 'STEREO OUT', ['MAIN', 'OUT1'], 'MAIN', 'Stereo Output')
opt('curve', 'CURVE', ['LINEAR', 'EQ POWER'], 'EQ POWER', 'Dry Wet Curve')
opt('pre_eq', 'PRE EQ', ['ON', 'OFF'], 'OFF', 'Wet Pre EQ')
opt('power', 'POWER', ['ON', 'OFF'], 'ON', 'Bypass')
# ---- presets and readouts ----
P.append(dict(key='preset', name='PRESET', min=0, max=9998, default=0, display='int', nudge_pct=2))   # STROBE's setting
P.append(dict(key='preset_name', name='PRESET NAME', display='string', min=0, max=1, default=0))
for k, n, d in (('ps_prev', 'PREV', -1), ('ps_next', 'NEXT', 1), ('ps_prev10', '-10', -10), ('ps_next10', '+10', 10)):
    P.append(dict(key=k, name=n, type='trigger', momentary=True))   # handled by the engine, as in STROBE
for k, n in (('ps_save', 'SAVE NEW'), ('ps_over', 'OVERWRITE'), ('ps_del', 'DELETE')):
    P.append(dict(key=k, name=n, type='trigger', momentary=True))
for i in range(1, 13):
    P.append(dict(key=f'pl_{i}', name=f'SLOT {i}', display='string', min=0, max=1, default=0))
P.append(dict(key='ps_page', name='PAGE', min=0, max=833, default=0, display='int', nudge_pct=2))
P.append(dict(key='ps_page_prev', name='PAGE <', type='trigger', momentary=True))
P.append(dict(key='ps_page_next', name='PAGE >', type='trigger', momentary=True))
P.append(dict(key='ps_page_txt', name='PAGE TEXT', display='string', min=0, max=1, default=0))
P.append(dict(key='hdr_freq', name='FREQ', display='string', min=0, max=1, default=0))
P.append(dict(key='hdr_in', name='IN', display='string', min=0, max=1, default=0))
P.append(dict(key='eff_on', name='EFF ON', options=['OFF', 'ON'], default='ON'))
# ---- vertical switches are driven like knobs (drag up = lever up): the host sees their options bottom-to-top, so a
#      higher value is a higher lever position. The engine keeps the order written above (KREV converts at its door). ----
_LAY = f'{D}/layout/panel_layout_final_v3.json'
_SWID = dict(t2='hi_eq', t11='sens_lim', t33='transpose', t34='track', t4='fm_src_sh', t14='ar_trig')
_V2K = {p['_vorm']: p['key'] for p in P if p.get('_vorm')}
REV = set()
if os.path.exists(_LAY):
    for o in json.load(open(_LAY))['items']:
        if o.get('t') == 'sw' and o['pos'][0] == 'up':
            k = _SWID.get(o['id']) or _V2K.get(o.get('param'))
            if k: REV.add(k)
def _host(p):
    q = {k: v for k, v in p.items() if not k.startswith('_')}
    if p['key'] in REV: q['options'] = list(reversed(p['options']))
    return q
# ---- write ----
keys = [p['key'] for p in P]; assert len(keys) == len(set(keys))
json.dump(dict(name='SHER', params=[_host(p) for p in P]), open(f'{D}/params.json', 'w'), indent=1, ensure_ascii=False)
json.dump(sorted(REV), open(f'{D}/tools/rev_keys.json', 'w'))
with open(f'{D}/src/sher_keys.h', 'w') as f:
    f.write('/* generated by tools/gen_params.py; do not edit */\n#pragma once\nenum {\n')
    for p in P: f.write(f'    K_{p["key"].upper()},\n')
    f.write('    K_COUNT\n};\n')
    f.write('static const char *const KEYS[K_COUNT] = {' + ', '.join(f'"{k}"' for k in keys) + '};\n')
    f.write('static const float KMIN[K_COUNT] = {' + ', '.join(f'{float(p.get("min", 0))}f' for p in P) + '};\n')
    f.write('static const float KMAX[K_COUNT] = {' + ', '.join(f'{float(p.get("max", len(p.get("options", [0, 0])) - 1))}f' for p in P) + '};\n')
    dfl = [(p['options'].index(p['default']) if 'options' in p else p.get('default', 0)) for p in P]
    f.write('static const float KDEF[K_COUNT] = {' + ', '.join(f'{float(v)}f' for v in dfl) + '};\n')
    f.write('static const unsigned char KOPT[K_COUNT] = {' + ', '.join(str(len(p.get('options', []))) for p in P) + '};\n')
    f.write('/* 1 = the host sees this option list bottom-to-top (a vertical switch driven like a knob) */\n')
    f.write('static const unsigned char KREV[K_COUNT] = {' + ', '.join('1' if p['key'] in REV else '0' for p in P) + '};\n')
    vm = [p.get('_vorm') or '' for p in P]
    f.write('/* vørm fb01 parameter each key mirrors ("" = Sherman-only or plugin control) */\n')
    f.write('static const char *const VORM[K_COUNT] = {' + ', '.join(json.dumps(v, ensure_ascii=False) for v in vm) + '};\n')
json.dump({p['key']: p.get('_vorm') for p in P}, open(f'{D}/tools/vorm_map.json', 'w'), indent=1, ensure_ascii=False)
print(len(P), 'parameters;', sum(1 for p in P if p.get('_vorm')), 'mirror vørm')
