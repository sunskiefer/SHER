# SHER user guide (0.1.4)

**Status:** 0.1.3 is tested on an Akai Force with MPC OS 3.9.1; 0.1.4 is the same plugin, built for both generations. The Gen2 (aarch64) and SDK zips are not yet tested on a device.

**Which zip:** `SHER-0.1.4-mpc-armv7.zip` for the Force and the Gen1 MPCs, `SHER-0.1.4-mpc-aarch64.zip` for the Gen2 MPCs (Live III, XL, One G2, Key 37 G2), or `SHER-0.1.4-mpc-sdk.zip` to copy the plugin folder by hand into `VST2 Plugins` on MPC OS 3.10.1 and later. The armv7 and aarch64 zips have an `INSTALL.md` with the steps.

SHER is an effect. Put it on a track or a return; the left input is the audio, the right input is the sidechain (when a SC source is picked). Three pages: **PANEL**, **MORE**, **PRESET**. The header shows FREQ 1 (the filter 1 cutoff as it moves) and the input level.

Q-Links follow the page and every control is on one: PANEL has four Q-Link sub-pages and MORE three (16 controls per sub-page, in screen order: top left to the right, then down a row), PRESET has PRESET and PAGE. Touch a control and turn the data wheel to change it.

## PANEL

### Input and FM
* **INPUT** (0–10) – drive into the saturation stage before the filters. Around 4 is clean; 8 (default) is the classic driven sound; 10 is heavy.
* **FM** (0–10) – audio-rate modulation of both cutoffs.
* **FM SRC** – INTERNAL, SC (sidechain = right input) or INT + SC.
* **FM BUS** / **AM BUS** – which bus (FM IN or AM IN) the sidechain feeds.
* **QUINT / OCTAVER / TRACK** – the internal FM source (Sherman): QUINT = a divided square, OCTAVER (default) = a copy of the saturated signal, TRACK = a sine at the tracked pitch.

### Trigger and envelopes
* **TRIG** (both TRIG knobs are the same control) – the trigger threshold in dB for the audio triggers.
* **AUDIO ADSR**, **AUDIO AR** – let the input trigger the ADSR / the AR.
* **TRIG SRC** – INTERNAL, FM SC or AM SC.
* **SENSITRIG / NORMAL / LIMIT** (Sherman) – SENSITRIG makes the trigger 6 dB more sensitive; LIMIT halves the level into the filters and makes it up after them (tames self-oscillation).
* **A, D, S, R** – the ADSR. S runs from -5 to +5 (negative sustain dips below the start).
* **A RANGE, D RANGE, R RANGE, CONT. TIMES** – kept as in vørm, where they have no audible effect.
* **ADSR FAST** – faster attack and release.
* **MOD SRC** – ADSR or FOLLOWER drives ENV 1 / ENV 2.
* **SENS.** – follower sensitivity (±28 dB). **FOL SRC** – INTERNAL, FM SC or AM SC.
* **AR ON** – the AR is a VCA gate on the output (on by default, as in vørm: quiet input stays quiet until it crosses TRIG).
* **AR A, AR R** – AR attack and release. **AR FAST A** – faster attack.
* **AR TRIG / FREE** (Sherman) – AR TRIG restarts the LFO each time the AR starts.

### LFO
* **SPEED** (0–10) – from slow sweeps into audio rate. **LFO SYNC** – locks it to the project tempo (4 bars down to 1/128).
* **DEPTH** (-10–10) – LFO amount on both cutoffs.

### AM
* **AM** (0–10) – amplitude modulation. **AM SRC** – INT (F2) or SC.

### Filters
* **FREQ 1 / FREQ 2** (1–10) – cutoffs. **ENV 1 / ENV 2** (±1) – envelope amount.
* **RESO 1 / RESO 2** (1–10) – resonance; above 7 the filters sing and self-oscillate.
* **LBH 1 / LBH 2** – low-pass at 0, band-pass at 5, high-pass at 10, blended in between.
* **CORR 1 / CORR 2** – the -B / -B+LH correction: notch and phase colours.
* **HARM.** – FREE, or filter 1 follows filter 2 at 1, 1.5, 2, 3, 4, 5, 6, 7, 8, 9 or 16 times its frequency.
* **PAR SER** – parallel at 0, serial at 10, blended in between.
* **BYP EFF** – dry at 0, effect at 10 (default); the law is set by CURVE on MORE.
* **TRACK / OFF / TRACK LOW** (Sherman) – filter 2 follows the pitch of the input (TRACK LOW for bass notes).
* **+ OCTAVE / OFF / + QUINT** (Sherman) – transposes the tracked pitch.
* **HI BOOST / NORMAL / HI CUT** (Sherman) – a high shelf on the input.
* **EFF ON** – the lamp is lit when POWER is on and some effect is in the mix.

## MORE

* **TRIM** – input trim before everything (default -27.6 dB, as in vørm).
* **NOISE, HUM, FM BLD, LFO BLD** – the character extras: noise, mains hum, FM bleed and LFO bleed (40 Hz high-pass on the bleed).
* **CHARACTER** – CLEAN, MEASURED, AGED or CUSTOM (CUSTOM uses the knobs above).
* **FM SC, AM SC** (±24 dB) – sidechain levels.
* **FOL A, FOL R, FOCUS** – follower attack, release and focus (-1 = lows, +1 = highs).
* **OUT1>M** – how much of Out1 goes into Main. **ASYM** – Out1 asymmetry (even harmonics).
* **A>SPD** (±4 octaves) – the envelope speeds up or slows the LFO. **A>DEP** (±1) – the envelope changes the LFO depth.
* **WET, OUTPUT** (±24 dB) – wet level and output level.
* **PRE EQ** – on/off; **EQ LOW, EQ MID, EQ HI** (-24 to +12 dB) with **LO FRQ** and **HI FRQ** shelf points, on the wet path before the drive.
* **WIDTH** (0–2) – stereo width. **CEIL.** – the safety ceiling. **SAFETY** – OFF, LIMIT, SOFT CLIP or HARD CLIP.
* **OUTPUTS** – OUT1, MAIN, or OUT1 L MAIN R (default: Out1 on the left, Main on the right, as on the hardware's two outputs).
* **MONO IN** (L, R, L+R), **STEREO IN**, **STEREO OUT** (MAIN or OUT1) – input and output routing.
* **CURVE** – LINEAR or EQ POWER law for BYP EFF.
* **QUALITY** – LOW, MID (default) or HIGH oversampling. MID and HIGH measured the same against vørm; HIGH costs more CPU. **ECO** – ON drops to the lowest oversampling.
* **VOICING** – kept as in vørm, where it has no measurable effect.
* **POWER** – ON/OFF.

## PRESET

* The big readout shows the current preset; a `*` means you changed something since loading it.
* **◀10 ◀ ▶ 10▶** step through the presets; tap a tile to load it.
* **◀ PAGE / PAGE ▶** move through the pages of 12.
* **SAVE NEW** saves the current sound as a new user preset; **OVERWRITE** replaces the selected user preset; **DELETE** removes it. Factory presets (1–96) can't be overwritten or deleted.
* User presets are numbered from 97 to 9999 (room for 9,903). They are kept in the plugin's `user` folder, which an update does not touch.

## MIDI (channel 16)

| Note | Does |
|---|---|
| 72 / 73 | ADSR audio trigger on / blocked |
| 74 / 75 | AR audio trigger on / blocked |
| 77 | ADSR gate, fast attack (held) |
| 78 | ADSR gate (held) |
| 79 | ADSR fast release |
| 80 | ADSR and AR gate (held) |
| 81 | AR gate, fast attack (held) |
| 82 | AR gate (held) |
| 83 | AR fast release |
