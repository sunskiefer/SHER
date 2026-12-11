# vørm fb01 0.29.3 — measured behaviour (Linux VST3, headless, 48 kHz, High 384 kHz quality)
Raw data: grid.jsonl (F1, 1,500 responses), grid_f2.jsonl (F2), nl.json, nl2.json, parser.json, env2.json, lfo_depth.json.
Fitted: tables.json (per filter f0/Q/g/kb/kh/fp for cut 1-10 x res 1-7), sat4.json, reso_fit.json.

- Input knob gain (dB): 1.5:-104, 2:-58.37, 3:-44.35, 4:-32.85, 5:-21.35, 6:-10.76, 7:-3.38, 8:+9.44, 9:+16.85, 10:+24.76 (linear in dB between; <=1 silent)
- Input saturator: asymmetric tanh Cp 0.1327 / Cn 0.1289, bias 0.00117, output-DC bias feedback k 1.344 (~5 Hz), out gain 0.995 -> square-wave ceiling ~ -15.9 dB fundamental
- Filter: 2-pole SVF per filter, L/B/H = exact linear crossfade (0 L, 5 B, 10 H);
  correction knob: >5 adds (bb-5)/5*(L-B+H), <5 subtracts (5-bb)/5*B  (verified both filters, -40..-87 dB)
- Cutoff knob (F1 LP, res 1): 1:29 Hz 2:70 3:239 4:817 5:3.25k 6:5.37k 7:7.47k 8:9.8k 9:12.4k 10:14.3k (rises with res)
- Out1 has a ~6-8 kHz one-pole roll-off after the filter; F2 via Main is ~+2 dB vs F1 with its own Q table
- Resonance: damping k = d0 - r*S(bp), S = tanh(a*bp)/(a*bp); d0 2.028, a 8.435; damping at res 8/9/10 = 0.00012 / -0.0209 / -0.0322
  -> self-osc from res 9 at ~ -37..-34 dBFS; resonance squash vs level matched within ~0.5-3.5 dB
- HARMONICS: 0 = FREE; 1..11 lock F2 to F1 x 1, 0.664, 0.497, 0.331, 0.250, 0.199, 0.166, 0.142, 0.1235, 0.110, 0.062
- PAR/SER: F2 input = (1-p)*in + p*0.5*F1core (pre output pole, ~10 Hz low-cut); Out1->Main adds 0.63*o*(1-p)*Out1
- LFO: triangle; speed 0:~0.02 1:~0.05 2:0.158 3:0.53 4:1.74 5:5.7 6:19.7 7:63 7.5:114 8:205 8.5:427 9:886 9.5:1841 10:3824 Hz;
  depth linear in octaves, +-10 = ~3.3 oct peak-to-peak, sign inverts
- ADSR (filter env, envdepth 1 = ~+2.4 oct): ADSR knob mainly sets attack 1 ms (1) .. 0.24 s (2) .. 0.52 s (3) .. 0.94 s (4) .. 1.4 s (5) .. 2.1 s (6) .. 4.8 s (8) .. 6.3 s (10);
  decay 40-400 ms; release ~20-60 ms; Sens/Sustain -5..+5 bipolar (negative sustain goes below base); ADSR Fast ~ x0.25 attack
- AR (VCA): AR knob = attack 30 ms (0), 105 ms (1), 405 ms (2), 1.6 s (3), 2.4 s (4), 3.8 s (5), 5.4 s (6), >7 s (8-10); release ~15 ms to -40 dB
- Not yet measured: internal/external FM depth, AM depth, envelope follower curve, hardware character noise/hum spectra

## Update (2026-12-06, evening)
- Filter 2 = Filter 1's measured core + per-setting gain offset (~+1.6..+2.3 dB, f2_extra.json) + LP leak into the mix
  (inverted polarity; -90..-39 dB for cut 4-10, rises with resonance). Small-signal F2 error now <=7.4 dB worst (res 7 HP knee), mostly 1-3 dB.
- Main output has its own valve stage (not on Out1): strong 2nd harmonic (-48 dB rel at low level, rising 1 dB/dB, ~-38 dB when saturated).
  Fit: T(v)=go*C*(tanh((g*v+b)/C)-tanh(b/C)), g 3.099, C 0.2748, b 0.0702, go 0.4629 (mainstage.json); placed after the F2/Out1 mix (tested: before F2 is worse).
- F2 in-loop saturation ~0.25x F1's (better riff match).
- Riff A/B on Main: PAR+Out1 1.9 dB, half SER 1.6 dB, full SER 2.8 dB mean per 1/3 octave (Out1 path: 0.3-1.2 dB).
  Remaining Main error is mostly a BP Filter 2 at drive: ~2.5-4 dB mean.
