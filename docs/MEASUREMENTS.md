# How SHER was matched to vørm fb01

vørm fb01 (verstaerker, v0.29.3) was the reference. It was hosted offline, fed test signals (noise, bursts, sines and a bass-and-drum riff) and its raw parameters were set one at a time. SHER's ARM build was run on the same signals under ARM emulation, and the two outputs were compared in third-octave bands (Out1 on the left, Main on the right). Nothing from vørm's code was used: only what came out of it.

## What was measured and fitted

* **Filters** – cutoff, resonance, gain and band shapes for every FREQ and RESO step; filter 2 has its own tuning and level grid (it runs flatter than filter 1 near the top of the range and pulls down when RESO is 8 or more, where 8, 9 and 10 sound the same).
* **Input stage** – the asymmetric saturation and its level dependence.
* **ADSR** – attack table; decay and release as exponential time constants; sustain levels.
* **AR** – fixed S-shaped curves scaled by the knob, and vørm's short gate-off delay.
* **Trigger** – an RMS detector after the input gain.
* **Follower** – linear in level, sensitivity 28 dB per 5 units, focus tilt, attack and release tables.
* **FM** – deviation per knob unit; **AM** – two stages (after the input stage and on Main).
* **Noise, hum, FM bleed** – enter before INPUT; their levels were fitted where the host could measure them.
* **Pre-EQ, TRIM, WET, OUTPUT, BYP EFF laws, width, limiter, soft clip** – measured 1:1.
* **ASYM** – the second harmonic matches vørm within 0.3 dB at 0.3, 0.6 and 1.
* **LFO** – speed, depth, audio rate, tempo sync steps, A>SPD (1 octave per unit) and A>DEP.

## How close it is (band difference, mean of the loud bands)

| Case | Out1 | Main |
|---|---|---|
| Default (AR + audio trigger) | 0.6 dB | 1.0 dB |
| Riff, F1 4/7 LP, F2 6/5 BP | 0.8 dB | 3.8 dB |
| Riff, SER 10, RESO 8 | 0.6 dB | 2.2 dB |
| Riff, PAR, OUT1>M 1 | 0.6 dB | 0.8 dB |
| HARM 1.5 | 0.6 dB | 1.1 dB |
| CORR 9 / 1 | 0.3 dB | 2.1 dB |
| INPUT 10 / INPUT 4 | 0.6 / 0.3 dB | 1.1 / 1.6 dB |
| LFO slow / audio rate | 0.3 / 0.3 dB | 1.5 / 1.0 dB |
| FM 5 / FM 10 | 1.5 / 3.5 dB | 1.8 / 2.8 dB |
| ADSR +1 / ADSR riff -0.6 | 1.8 / 3.9 dB | 1.0 / 1.4 dB |
| AR A2 R5 | 0.6 dB | 1.1 dB |
| Follower | 0.3–0.5 dB | 1.4–1.7 dB |
| Pre-EQ | 0.5 dB | 1.6 dB |
| ASYM 1 | 1.6 dB | 1.4 dB |
| BYP EFF 5 | 0.3 dB | 0.8 dB |
| Soft clip / limiter | 0.5 / 0.6 dB | 0.7 / 1.4 dB |
| A>SPD +2, A>DEP +0.5 | 0.7 dB | 2.4 dB |

Levels match within about 1 dB in every case. Where the band difference is larger, it is in quiet parts of the spectrum: the skirts of filter 2's band-pass (3–7 dB higher in SHER, around 70–80 dB below full scale), and the top octaves of Out1 at FM 10 or with a negative envelope (SHER is darker there, 70–100 dB below full scale).

## Assumptions (no reference to measure)

* **Sherman-only functions** – HI BOOST / HI CUT (a 6 dB shelf at 2 kHz), SENSITRIG (+6 dB trigger sensitivity), LIMIT (half level into the filters, made up after), TRACK / TRACK LOW (zero-crossing pitch tracker driving filter 2), + OCTAVE / + QUINT, the QUINT / OCTAVER / TRACK FM sources and AR TRIG (LFO restart). vørm has none of these, so they follow the Sherman manual's description, not a measurement.
* **FM bleed level** – the measuring host could not feed vørm's sidechain, so its level is an estimate: the sidechain leaks in at -40 dB with FM BLD at 10, following the same knob curve as the measured noise and hum.
* **A / D / R RANGE, CONT. TIMES, VOICING** – they change nothing measurable in vørm, so they change nothing in SHER either.
* **CHARACTER presets** – vørm's character parameter was silent when set from the host; SHER uses the values from the vørm guide.
* **QUALITY** – default MID (4x oversampling). MID and HIGH (8x) measured the same against vørm; MID cost about 40% less CPU than HIGH in an ARM bench under emulation (not yet measured on a Force).
