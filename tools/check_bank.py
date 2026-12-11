"""Play every factory preset (the riff from the A/B suite) through the ARM build, then: set each preset's OUTPUT so Main
sits near -16 dBFS RMS (audio always on), and redraw (new seed) any preset whose sound is too close to another's,
neighbours in the list above all. Rounds until clean. Needs the qemu test host (build_q.sh)."""
# Needs the measurement helpers (pm.py / ab_sher.py, the vørm A/B tools) that are not part of this repo.
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + '/..'
SEEDS, TRIMS = f'{D}/data/bank_seeds.json', f'{D}/data/bank_trims.json'
def load(p): return json.load(open(p)) if os.path.exists(p) else {}
def measure():
    subprocess.run(['python3', f'{D}/tools/gen_bank2.py'], check=True, capture_output=True)
    subprocess.run(['python3', f'{D}/tools/gen_presets.py'], check=True, capture_output=True)
    ps = [subprocess.Popen(['timeout', '1200', 'python3', '/tmp/pm.py', str(a), str(a + 12)], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL) for a in range(0, 96, 12)]
    for p in ps: p.wait()
    R = {}
    for a in range(0, 96, 12): R.update(json.load(open('/tmp/pm_%d.json' % a)))
    return R
def feats(R):
    K = sorted(R, key=int); X = []
    for k in K:
        v = np.r_[np.array(R[k]['L']) - np.mean(R[k]['L']), np.array(R[k]['R']) - np.mean(R[k]['R'])]
        X.append(np.r_[v, 3 * np.array(R[k]['mod'])])
    return K, np.array(X)
for rnd in range(12):
    seeds, trims = load(SEEDS), load(TRIMS)
    R = measure(); K, X = feats(R)
    D2 = np.array([[np.mean(np.abs(a - b)) for b in X] for a in X]); np.fill_diagonal(D2, 99)
    bad_lvl, redraw = [], set()
    for i, k in enumerate(K):
        nm = R[k]['name']; L, M = R[k]['lvl']; pk = R[k]['pk']
        if nm == 'INIT': continue
        t = trims.get(nm, {}); t = t if isinstance(t, dict) else dict(output=t)
        hi_, lo_ = max(L, M), min(L, M)
        if lo_ < -38: redraw.add(nm); trims.pop(nm, None); continue        # one output near silent: a new sound
        ok = -17.5 <= hi_ <= -12.5 and pk <= 0.97
        if not ok:
            t['output'] = t.get('output', 0) + (-15 - hi_)
            if pk > 0.97: t['limit'] = 1                                  # peaks: the LIMIT safety at -1 dB keeps it clean
            if abs(t['output']) > 24: redraw.add(nm); trims.pop(nm, None); continue
            trims[nm] = t; bad_lvl.append(nm)
    for i in range(len(K)):
        j = int(D2[i].argmin()); near = D2[i, i + 1] if i + 1 < len(K) else 99
        a, b = R[K[i]]['name'], R[K[j]]['name']
        if D2[i, j] < 2.5 and b != 'INIT' and b not in redraw and a not in redraw: redraw.add(b if j > i else a)
        if near < 4.0 and R[K[i + 1]]['name'] not in redraw: redraw.add(R[K[i + 1]]['name'])   # the next one in the row
    redraw.discard('INIT')
    for n in redraw: seeds[n] = seeds.get(n, 0) + 1; trims.pop(n, None)
    json.dump(seeds, open(SEEDS, 'w'), indent=1); json.dump(trims, open(TRIMS, 'w'), indent=1)
    nn = [D2[i, i + 1] for i in range(len(K) - 1)]
    print('round %d: level fixes %d, redrawn %d; nearest diff min %.1f median %.1f; next-in-row min %.1f median %.1f'
          % (rnd, len(bad_lvl), len(redraw), D2.min(), np.median(D2.min(1)), min(nn), np.median(nn)), flush=True)
    if not bad_lvl and not redraw: break
R = measure(); K, X = feats(R)
lv = np.array([R[k]['lvl'] for k in K]); print('final levels Main %.1f..%.1f  Out1 %.1f..%.1f, peak max %.2f' % (lv[:, 1].min(), lv[:, 1].max(), lv[:, 0].min(), lv[:, 0].max(), max(R[k]['pk'] for k in K)))
json.dump(R, open('/tmp/bank_final.json', 'w'))
