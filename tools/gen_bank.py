"""The factory bank (data/factory_bank.json): 96 presets. INIT = vørm fb01's factory Init; the rest are set from
SHER's own controls in families, each preset only listing what differs from INIT."""
import json, os, random
D = os.path.dirname(os.path.abspath(__file__)) + '/..'
B = [dict(name='INIT', set={})]
def add(name, **kw): B.append(dict(name=name, set=kw))
OPEN = dict(ar_on='OFF')                       # VCA open (no audio gate) for sustained sources
# CLASSIC: the Sherman sounds people buy it for
add('SHERMAN CLASSIC', input=8.5, f1_freq=4.5, f1_reso=7, f2_freq=6, f2_reso=6, f2_lbh=5, par_ser=3, **OPEN)
add('BURN HARMONICS', input=9.5, harm='2', f1_freq=5, f1_reso=8.5, f2_reso=7, par_ser=6, **OPEN)
add('SCREAM SERIAL', input=9, par_ser=10, f1_freq=5.5, f1_reso=8.8, f2_freq=4.5, f2_reso=8.5, **OPEN)
add('DUAL BANDPASS', input=7, f1_lbh=5, f2_lbh=5, f1_freq=4, f2_freq=6.5, f1_reso=7, f2_reso=7, **OPEN)
add('NOTCH WIDE', input=7, f1_lbh=5, f1_corr=10, f2_lbh=5, f2_corr=10, f1_freq=5, f2_freq=6, **OPEN)
add('PHASEY CORR', input=7, f1_lbh=4, f1_corr=8, f2_lbh=6, f2_corr=2, lfo_speed=2.5, lfo_depth=3, **OPEN)
add('HIGHPASS HAZE', input=7.5, f1_lbh=10, f2_lbh=10, f1_freq=4, f2_freq=5, f1_reso=6, **OPEN)
add('OCTAVE LOCK', harm='2', f1_freq=5, f1_reso=7.5, f2_reso=7.5, input=8, **OPEN)
add('FIFTH LOCK', harm='1.5', f1_freq=5.5, f1_reso=7.5, f2_reso=7.5, input=8, **OPEN)
add('SUB HARMONIC 4', harm='4', f1_freq=6.5, f1_reso=8, f2_reso=8, input=8, **OPEN)
add('SIXTEEN DOWN', harm='16', f1_freq=8, f1_reso=8.5, f2_reso=8.5, input=8.5, **OPEN)
add('TUBE BREATH', input=9, output=-4, f1_freq=7, f1_reso=3, f2_freq=8, f2_reso=3, **OPEN)
# BASS
for i, (fq, rs, nm) in enumerate(((3.2, 8, 'SQUELCH BASS'), (3.8, 6.5, 'ROUND BASS'), (2.8, 9, 'RUBBER BASS'), (4.2, 7.5, 'ACID BASS'))):
    add(nm, input=8.5, f1_freq=fq, f1_reso=rs, f1_env=0.7, f2_freq=fq + 1, f2_env=0.5, adsr_a=0, adsr_d=3 + i * 0.4, adsr_s=-1.5, adsr_r=2)
add('BASS WOBBLE', input=8, f1_freq=3.5, f1_reso=7.5, lfo_speed=3.4, lfo_depth=6, par_ser=4, **OPEN)
add('BASS FOLLOW', input=8, mod_src='FOLLOWER', fol_sens=2, f1_freq=3, f1_reso=7, f1_env=0.9, fol_a=1, fol_r=3, **OPEN)
add('SUB TRACKER', track='TRACK LOW', f2_freq=5, f2_reso=7, harm='2', input=8, **OPEN)
add('BASS DRIVE SER', input=9.5, par_ser=8, f1_freq=4, f2_freq=3.5, f1_reso=6, f2_reso=6, **OPEN)
# DRUMS (gated by the AR on their own hits)
for i, (nm, fq, rs, ar) in enumerate((('DRUM SMASH', 6, 6, 2.5), ('KICK THUMP', 3, 8, 3), ('SNARE CRACK', 7, 5, 1.5), ('HAT FIZZ', 8.5, 6, 1),
                                       ('LOOP CRUNCH', 5.5, 5, 3.5), ('BREAK PUMP', 4.5, 7, 2))):
    add(nm, input=9, f1_freq=fq, f1_reso=rs, f2_freq=fq + 1, ar_a=0, ar_r=ar, f1_env=0.5, adsr_d=2.5, adsr_s=-2)
add('DRUM FOLLOW', mod_src='FOLLOWER', fol_sens=1.5, f1_env=0.8, f2_env=-0.6, input=8.5, f1_freq=4, f1_reso=7)
add('DRUM AM RING', am=6, input=8, f1_freq=6, f2_freq=4, f1_reso=5, f2_reso=6)
# PADS / slow
add('DIRTY PADS', input=7.5, f1_freq=5, f1_reso=6, lfo_speed=1.5, lfo_depth=4, par_ser=2, **OPEN)
add('SLOW SWEEP', lfo_speed=1, lfo_depth=8, f1_freq=4.5, f1_reso=7, f2_freq=5.5, f2_reso=6, **OPEN)
add('GLACIAL', lfo_speed=0.5, lfo_depth=7, f1_lbh=5, f2_lbh=5, f1_reso=7.5, f2_reso=7.5, harm='1.5', **OPEN)
add('SWELL ADSR', adsr_a=5, adsr_d=6, adsr_s=2, adsr_r=6, f1_env=0.8, f2_env=0.6, f1_freq=3.5, f1_reso=6, **OPEN)
add('PAD FOLLOW SOFT', mod_src='FOLLOWER', fol_sens=3, fol_a=6, fol_r=7, f1_env=0.7, f1_freq=3.5, **OPEN)
add('STRING SENSITRIG', sens_lim='SENSITRIG', adsr_a=4, adsr_r=5, f1_env=0.6, f1_freq=4, f1_reso=6, **OPEN)
# LEADS / tracking
add('TRACK LEAD', track='TRACK', f2_freq=5.5, f2_reso=8, harm='2', input=8.5, **OPEN)
add('TRACK FIFTH', track='TRACK', f2_freq=5, f2_reso=8, harm='1.5', input=8.5, **OPEN)
add('TRACK LO GROWL', track='TRACK LOW', f2_freq=5, f2_reso=8.5, input=9, **OPEN)
add('PLUS OCTAVE', transpose='+ OCTAVE', f1_freq=4.5, f1_reso=7, f2_reso=7, **OPEN)
add('PLUS QUINT DIRT', transpose='+ QUINT', f1_freq=4.5, f1_reso=7.5, f2_reso=7.5, input=8.5, **OPEN)
add('OCT FILTERS', transpose='+ OCTAVE', harm='2', f1_freq=4, f1_reso=8, **OPEN)
# FM
for v, nm in ((3, 'FM GRIT'), (5, 'FM GROWL'), (7, 'FM METAL'), (10, 'FM CHAOS')):
    add(nm, fm=v, input=8, f1_freq=5, f1_reso=6, f2_freq=6, f2_reso=5, **OPEN)
add('FM QUINT', fm=5, fm_src_sh='QUINT', f1_freq=5, f1_reso=7, **OPEN)
add('FM TRACKED', fm=4, fm_src_sh='TRACK', f1_freq=5, f1_reso=7, **OPEN)
add('FM SIDECHAIN R', fm_src='SC', fm=6, fm_sc=6, f1_freq=5, f1_reso=6, **OPEN)
# AM
for v, nm in ((3, 'AM BELLS'), (6, 'AM RING'), (9, 'AM BROKEN')):
    add(nm, am=v, f1_freq=6, f2_freq=4.5, f1_reso=6, f2_reso=7, **OPEN)
add('AM SIDECHAIN R', am_src='SC', am=6, am_sc=6, **OPEN)
# LFO
for sp, dp, nm in ((2, 5, 'LFO SLOW WAH'), (3.5, 6, 'LFO WOBBLE'), (5, 4, 'LFO TREMBLE'), (7.5, 3, 'LFO AUDIO BUZZ'), (8.5, 2, 'LFO AUDIO FM')):
    add(nm, lfo_speed=sp, lfo_depth=dp, f1_freq=5, f1_reso=7, **OPEN)
add('LFO SYNC 1 BAR', lfo_sync='ON', lfo_speed=2.2, lfo_depth=6, f1_freq=4.5, f1_reso=7, **OPEN)
add('LFO SYNC 1/8', lfo_sync='ON', lfo_speed=4.3, lfo_depth=5, f1_freq=4.5, f1_reso=7, **OPEN)
add('LFO SYNC 1/16', lfo_sync='ON', lfo_speed=4.6, lfo_depth=4, f1_freq=5, f1_reso=6, **OPEN)
add('LFO RESTART AR', ar_trig='AR TRIG', lfo_speed=3.5, lfo_depth=6, ar_a=0, ar_r=4, f1_freq=4.5, f1_reso=7)
add('ADSR SPEEDS LFO', a2spd=3, a2dep=0.5, lfo_speed=3, lfo_depth=4, adsr_a=3, adsr_r=4, f1_freq=4.5, f1_reso=6)
add('LFO BLEED THROB', lfo_bleed=4, lfo_speed=7, input=8, **OPEN)
# FOLLOWER
for s, nm in ((1, 'FOLLOW ME'), (2.5, 'FOLLOW HARD'), (-2, 'FOLLOW INVERTED')):
    add(nm, mod_src='FOLLOWER', fol_sens=abs(s), f1_env=0.9 if s > 0 else -0.9, f1_freq=4 if s > 0 else 6.5, f1_reso=7, **OPEN)
add('FOL BASS FOCUS', mod_src='FOLLOWER', fol_sens=2, fol_focus=-0.8, f1_env=0.8, f1_freq=4, f1_reso=7, **OPEN)
add('FOL HATS FOCUS', mod_src='FOLLOWER', fol_sens=2, fol_focus=0.8, f1_env=0.8, f1_freq=5, f1_reso=6, **OPEN)
add('FOL SLOW GLIDE', mod_src='FOLLOWER', fol_sens=2, fol_a=6, fol_r=8, f1_env=0.8, f2_env=0.6, f1_freq=4, **OPEN)
# ENVELOPES
add('PLUCK DOWN', adsr_a=0, adsr_d=2, adsr_s=-3, adsr_r=1.5, f1_env=0.8, f1_freq=4, f1_reso=7)
add('PLUCK UP NEG', adsr_a=0, adsr_d=2.5, adsr_s=-2, adsr_r=2, f1_env=-0.7, f1_freq=7, f1_reso=7)
add('SLOW ATK OPEN', adsr_a=6, adsr_d=5, adsr_s=3, adsr_r=5, f1_env=0.9, f1_freq=3)
add('GATED STABS', ar_a=0, ar_r=1, adsr_d=2, f1_env=0.6, f1_freq=4.5, f1_reso=6, trig=-40)
add('LONG TAILS', ar_a=1, ar_r=7, adsr_r=7, f1_env=0.5, f1_freq=4, f1_reso=6)
add('SWELLS AR', ar_a=5, ar_r=6, f1_freq=5, f1_reso=5)
# DIRT / character
add('VINTAGE MEAS', character='MEASURED', input=8.5, f1_freq=5, f1_reso=6)
add('AGED UNIT', character='AGED', input=8.5, f1_freq=5, f1_reso=6)
add('HUMMING BOX', character='CUSTOM', hum=6, noise=5, input=8, **OPEN)
add('ASYM OUT1 FUZZ', character='CUSTOM', asym=0.8, input=9, f1_freq=5, **OPEN)
add('HI BOOST BITE', hi_eq='HI BOOST', input=8.5, f1_freq=6, f1_reso=6, **OPEN)
add('HI CUT WARM', hi_eq='HI CUT', input=9, f1_freq=4, f1_reso=6, **OPEN)
add('LIMIT SELF OSC', sens_lim='LIMIT', input=9.5, f1_reso=9.5, f2_reso=9, f1_freq=5, **OPEN)
add('SELF OSC PAIR', f1_reso=10, f2_reso=10, harm='1.5', input=5, f1_freq=5, **OPEN)
add('PRE EQ THIN', pre_eq='ON', eq_low=-12, eq_hi=4, input=8.5, **OPEN)
add('PRE EQ FAT', pre_eq='ON', eq_low=8, eq_mid=-4, input=8.5, **OPEN)
add('MAX DRIVE', input=10, output=-8, f1_freq=6, f1_reso=5, f2_freq=7, **OPEN)
# ROUTING / mix
add('PARALLEL BLEND', out1_main=1, f1_freq=4, f2_freq=7, f1_lbh=0, f2_lbh=10, **OPEN)
add('HALF SERIAL', par_ser=5, f1_freq=5, f2_freq=4, f1_reso=7, f2_reso=7, **OPEN)
add('WET DRY 50', byp_eff=5, f1_freq=4.5, f1_reso=7, **OPEN)
add('MAIN ONLY MONO', outputs='MAIN', f2_freq=5, f2_reso=7, **OPEN)
add('OUT1 ONLY MONO', outputs='OUT1', f1_freq=5, f1_reso=7, **OPEN)
add('STEREO TRUE', stereo_in='ON', f1_freq=5, f1_reso=6, **OPEN)
add('WIDE SPLIT', width=1.8, f1_freq=4, f2_freq=6.5, **OPEN)
add('SAFE LIMITED', safety='LIMIT', ceiling=-1, input=9, output=6, **OPEN)
add('SOFT CLIPPED', safety='SOFT CLIP', ceiling=-3, input=9.5, output=6, **OPEN)
# fill to 96 with seeded variations of the families above
rnd = random.Random(1961)
fam = [b for b in B[1:]]
while len(B) < 96:
    base = rnd.choice(fam); s = dict(base['set'])
    for k in ('f1_freq', 'f2_freq'):
        if k in s or rnd.random() < 0.5: s[k] = round(min(9.5, max(2.0, s.get(k, 5) + rnd.uniform(-1.2, 1.2))), 1)
    for k in ('f1_reso', 'f2_reso'):
        if k in s or rnd.random() < 0.3: s[k] = round(min(9.0, max(1.5, s.get(k, 5) + rnd.uniform(-1.5, 1.5))), 1)
    nm = base['name'].split()[0] + ' VAR ' + '%02d' % (len(B) - len(fam))
    B.append(dict(name=nm[:24], set=s))
json.dump(B, open(f'{D}/data/factory_bank.json', 'w'), indent=1)
print(len(B), 'presets')
