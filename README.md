# SHER

![SHER PANEL page](docs/screenshots/page_1_panel.png)
![SHER MORE page](docs/screenshots/page_2_more.png)

SHER is a dual analog-style filterbank effect for the Akai Force and the MPCs (MPC OS, VST2), modelled on the Sherman Filterbank 2. Vendor: L'Cronx. Current version: 0.1.4, for both generations: a 32-bit ARMv7 build (the Force and the Gen1 MPCs), a 64-bit aarch64 build (MPC Live III, XL, One G2, Key 37 G2) and an SDK zip for MPC OS 3.10.1 and later. Tested on an Akai Force with MPC OS 3.9.1 (0.1.3); the Gen2 and SDK builds are not yet tested on a device (see Status).

The sound is my own code, tuned by measurement against vørm fb01 (verstaerker), a filterbank plugin whose sound I wanted SHER to match. No code from vørm or from Sherman is used. SHER is not affiliated with Sherman or verstaerker; the names are used only to say what it is modelled on.

## What it does

* **Two filters** – FREQ, ENV, RESO, LBH (low / band / high blend) and CORR (-B / -B+LH correction) on each, in parallel or serial (PAR SER), with HARM. locking filter 1 to filter 2 at fixed ratios.
* **Drive** – INPUT pushes an asymmetric saturation stage before the filters; high resonance sings and self-oscillates.
* **Modulation** – ADSR, AR (a VCA gate), envelope follower and LFO (up to audio rate, tempo sync), FM and AM from inside or from a sidechain.
* **Sidechain** – the right input is the sidechain (FM SC, AM SC, trigger and follower sources).
* **Sherman extras** – HI BOOST / HI CUT, SENSITRIG / LIMIT, + OCTAVE / + QUINT, TRACK / TRACK LOW, the QUINT / OCTAVER / TRACK FM source and AR TRIG (the LFO restarts with the AR).
* **MORE page** – trim, noise, hum, FM bleed, LFO bleed, Out1 asymmetry, follower times and focus, A>SPD and A>DEP, pre-EQ, wet, output, width, ceiling and safety, character, outputs, quality, eco, stereo and power switches.
* **PRESET page** – 96 factory presets in 12-tile pages, SAVE NEW / OVERWRITE / DELETE, and room for 9,903 user presets.
* **Q-Links** follow the page; the data wheel works on the selected control.

## The panel

The two pictures at the top are PANEL and MORE; this is PRESET:

![PRESET](docs/screenshots/page_3_preset.png)

These are layout pictures made from the skin files, not photos of a Force.

## Install

**Which zip:**

| Device | Zip |
|---|---|
| Force, Gen1 MPCs (32-bit), any MPC OS | `SHER-0.1.4-mpc-armv7.zip` |
| Gen2 MPCs: Live III, XL, One G2, Key 37 G2 (64-bit) | `SHER-0.1.4-mpc-aarch64.zip` |
| Any MPC on MPC OS 3.10.1 and later, copied by hand | `SHER-0.1.4-mpc-sdk.zip` (both builds in one folder) |

The armv7 or aarch64 zip: unzip it, copy the folder to the device and follow `INSTALL.md` inside (run `install.sh` as root). The installer asks for your device's address; none is stored in the zip. On MPC OS 3.10.1 and later the SDK zip's folder can instead be copied as it is into a `VST2 Plugins` folder, no script. User presets live in the plugin's `user` folder and are kept on update.

## Status

* **0.1.3 tested on an Akai Force with MPC OS 3.9.1** (2026-12-12, `tested.json`).
* 0.1.4: the same plugin as 0.1.3, built for both generations. The ARMv7 and aarch64 builds both pass the wrapper host test under ARM emulation, with the same results, and give bit-identical audio on the same input. Sound compared band by band with vørm fb01 (see [docs/MEASUREMENTS.md](docs/MEASUREMENTS.md)). The aarch64 (Gen2) and SDK zips are not yet tested on a device.

## Docs

* [User guide](docs/USER_GUIDE.md)
* [Measurements and assumptions](docs/MEASUREMENTS.md)
* [Changelog](CHANGELOG.md)
* Panel editor: `editor/SHER-panel-editor.html` (open it in a browser to move controls, then Export the layout)

## Building

Built with the mpc-vst-plugins framework (sunskiefer/mpc-vst-plugins @ 3845bea, with the Q-Link UpdateDisplay fix), checked out beside this repo as `../mpc-vst-plugins`:

1. `python3 tools/gen_params.py` writes `params.json` and `src/sher_keys.h`.
2. `python3 tools/gen_fit.py` writes `src/sher_fit.h` from `data/fit_values.json`; `python3 tools/gen_presets.py` writes `presets.json` and `src/sher_presets.h`.
3. `python3 tools/genlayout.py layout/panel_layout_final_v3.json` writes the page art and `layout.conf`.
4. `gen_vst.py vst.json` writes `params.h` and the skin.
5. `python3 -m ziglang cc -target arm-linux-gnueabihf.2.31 -O2 -s -fPIC -shared -fvisibility=hidden -std=gnu11 -Ibuild -I<framework>/wrapper -Isrc src/sher.c src/sher_dsp.c <framework>/wrapper/vst2_wrap.c -lm -lpthread -Wl,--no-undefined -o build/sher.so` (Gen1 / Force), and the same with `-target aarch64-linux-gnu.2.36 -ffp-contract=off` into `build/aarch64/sher.so` (Gen2).
6. `third_party/mpc-release-tools/release.py --user-data user` once per `.so` packs `SHER-<version>-mpc-armv7.zip` and `-mpc-aarch64.zip`; `third_party/mpc-release-tools/sdk_zip.py` makes `-mpc-sdk.zip` from the two.

## Licence

SHER's own code and art: PolyForm Noncommercial 1.0.0 (see [LICENSE](LICENSE)). The Titillium Web fonts in `art/fonts` are under the SIL Open Font License (`art/fonts/OFL.txt`). The mpc-vst-plugins wrapper (vst2_wrap.c, compiled into the plugin) and the packaging tools in `third_party/mpc-release-tools` (open-mpc/mpc-vst-plugins) belong to their authors under the MIT License.

## Support

Tips: [ko-fi.com/lcronx](https://ko-fi.com/lcronx)
