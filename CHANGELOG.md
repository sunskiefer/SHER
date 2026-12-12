# Changelog

## 0.1.4 (2026-12-12)

* Builds for both generations of MPC: `SHER-0.1.4-mpc-armv7.zip` (Force and Gen1, unchanged plugin), `SHER-0.1.4-mpc-aarch64.zip` (Gen2: MPC Live III, XL, One G2, Key 37 G2) and `SHER-0.1.4-mpc-sdk.zip` for MPC OS 3.10.1 and later (one plugin folder with both builds, copied by hand into `VST2 Plugins`).
* The plugin folder carries `plugin.json` (Akai's plugin folder format), so MPC OS 3.10.1 and later list it; the installer knows the `VST2 Plugins` folder and copies cleanly to exFAT drives.
* The 64-bit build flushes very small numbers to zero like the 32-bit one, so quiet feedback tails cost no extra CPU.
* No change to the sound, the controls, the pages or the presets.

## 0.1.3 (2026-12-10)

* Switches and rotary selectors work like knobs: drag up or down on them (or turn their Q-Link) and the lever or selector follows one position per step. No knob is drawn, only the lever.
* Every control on every page is on a Q-Link, in screen order (PANEL 4 Q-Link pages, MORE 3, PRESET 1).
* Presets: the engine steps them itself, one per press / wheel move / Q-Link move, with a short lock-out so a press can't skip several.
* The 96 factory presets rebuilt: each moves 25 to 47 settings, switches included; levels matched; neighbours in the list clearly different.
* HARM. knob centred under its letters.

## 0.1.2 (2026-12-10)

* The background image is back on PANEL and MORE, where it was placed in the editor, at 60% strength.
* A raised bevel round every page, and VARIANT's top light and shadows on the knobs, switches, buttons, preset tiles and lamp.
* Switches: pictures 50% bigger (same centre, same text size). A 2-way switch flips with a tap anywhere in its box; a 3-way switch has three tall zones.
* AUDIO ADSR sits between FM and TRIG; panel text no longer shows gaps inside words ("AU DIO").
* Presets: the arrows and PAGE buttons are handled by the engine, one step per press (as in STROBE); the wheel and Q-Links step one preset or page at a time.
* Q-Links follow the screen: top left to the right, then down a row; spare slots carry the page's switches.
* EFF ON lamp moved up 6 px, and its on/off changes are sent to the screen.
* Nine factory preset names shortened to fit their tiles.

## 0.1.1 (2026-12-06)

* The HARM. knob is centred under its label (it sat 4 px to the right).

## 0.1.0 (2026-12-06)

* First release: SHER, a dual filterbank effect modelled on the Sherman Filterbank 2 and tuned by measurement against vørm fb01.
* Pages PANEL, MORE and PRESET, laid out in the panel editor.
* 112 parameters: every vørm control, the Sherman-only switches, presets and readouts.
* 96 factory presets; room for 9,903 user presets in the plugin's `user` folder (kept on update).
* Right input as sidechain; MIDI channel 16 notes 72-83 for the envelopes.
* Q-Links per page (two sub-pages on PANEL and MORE), Q-Link UpdateDisplay fix, data wheel on the selected control.
* Licence: PolyForm Noncommercial 1.0.0.
