# Lynx Phono · #62 | Corrective revision 01

**Original stereo RC4558 architecture retained. Grade C → B for nominal RIAA response. Hardware on hold.** The revision trades maximum gain for better equalization and local supply bypassing. It assumes moving-magnet playback, not a particular cartridge. Preserve the legacy design for other loads. Do not mix the original Gerbers or BOM with this project.

[KiCad project](Lynx%20Phono.kicad_pro) · [Before schematic](checks/before.pdf) · [After schematic](checks/after.pdf) · [Review parts list](parts.csv) · [Checks](checks/)

![RIAA errors referenced to 1 kHz](simulation/response.png)

## Decision and trade-offs

At **100 Ω effective per RV1 gang** (not a knob-angle specification), 27 °C, ideal ±15 V and 47 kΩ output load per channel, both sources include 100 pF cable. MM means an illustrative 500 Ω + 450 mH source. Generator means 10 Ω. RIAA playback reference is (1+s·318 µs)/[(1+s·3180 µs)(1+s·75 µs)], normalized at 1 kHz. These are ngspice predictions, not measurements.

| Test | Original | Corrective |
|---|---:|---:|
| Worst absolute RIAA error, 20 Hz–20 kHz, generator | 4.57 dB | 0.45 dB |
| Worst absolute error, MM | 17.42 dB | 0.96 dB |
| MM error, 20 Hz / 20 kHz | −4.72 / −17.42 dB | +0.19 / −0.71 dB |
| MM gain, 1 kHz | 44.10 dB | 39.12 dB |
| MM output, 5 mV RMS at 1 kHz | 0.802 V RMS | 0.452 V RMS |
| MM modeled noise 20 Hz–20 kHz | 279 µV RMS | 173 µV RMS |
| MM unweighted model SNR at that input | 69.18 dB | 68.34 dB |

**The lower output noise is not an SNR improvement.** The model predicts slightly worse SNR at equal input. Treat noise and very small simulated THD as indicative only; the 1989 macro is not a calibrated noise/distortion or crosstalk model. The same-value channels give nominally identical response. Varying left R7/R9 ±1% and C8/C10 ±2% over 16 corners gave up to 0.17 dB channel difference versus nominal right with the generator. This excludes RV tracking and all other tolerances.

**Rating:** B passes the nominal ±1 dB RIAA screen for both sources at 100 Ω. C functions but misses that screen. A would also require verified cartridge matching, gain range, noise, stability, mechanical fit and hardware results. At minimum resistance this revision reaches 44.93 dB MM gain rather than 61.13 dB and misses the error screen (1.43 dB). At 150 pF cable, mid-setting error reaches 1.74 dB. Nearly omitting C6/C7 calculated slightly better at 100 pF but worse at 50 pF; the 10 pF trial is a compromise, **not** a universal loading spec. Measure cable and stray capacitance and check the cartridge manufacturer's recommendation before committing values. The cartridge sees R3/R4 in series with the input network, not an exact 47 kΩ termination.

## Detailed changes

| Location | Problem → corrective action |
|---|---|
| C1/C2 | 5 µF polarized → 4.7 µF nonpolar, D6.3 mm P2.50 mm. Avoid relying on small signal DC polarity; remove alternate hole tails. |
| C3/C4 | 33 µF polarized → 100 µF nonpolar, D10 P5 mm, preserve body centers. Reduce feedback leg bass loss. Check actual bipolar parts, voltage and height; not a procurement BOM. |
| R1/R2, R7/R8 | 12 → 100 Ω to limit the high-gain end; 270 → 200 kΩ to retune low-frequency feedback with C3/C4. Keep RV1 architecture. Verify actual dual 200 Ω pot, taper and gang tracking. |
| R3/R4 | Retain 1.5 kΩ, normalize malformed R4 text, change from DIN0207 P7.62 to DIN0204 P5.08 and shift pad 1 by +1 mm X. Clear all four capacitor conflicts without moving sockets. |
| C6/C7 | 1 nF → 10 pF to avoid excess MM loading. Retained existing lead spacing; use stable dielectric and confirm lead fit. C5/C14 remain across the differential inputs; check HF stability with actual cartridge. |
| U1.8 / U1.4 | Add C15 (+) and C16 (−), each 100 nF nonpolar 0805 on rear to GND; specify adequate effective capacitance at rail voltage. Each supply pad is 1.885 mm center-to-center from its DIP pin. Ground pads contact the rear plane directly, no additional vias. Check solderability and rear clearance. The ideal-source AC comparison cannot quantify bypass improvement. |
| J1–J3 | Mark J1 polarity and align J2 schematic footprint with installed vertical socket. Power flags declare external supply inputs only. J1 pins 1/2/3 are V−/GND/V+. J2 and J3 pins 1/2/3/4 are L/GND/GND/R. |
| RCA and mounting | Label J4/J5 input L/R, J6/J7 output L/R by physical net; center pad 1 signal and all three pads 2 GND in the file. Recovered embedded land pattern into PhonoLocal, replaced absolute STEP path by project-relative placeholder. STEP not included. Mark H1–H3. Board-only connectors and holes remain parity warnings; validate actual socket and chassis isolation, do not infer them from pad labels. |
| Artwork | Put passive refs inside outlines, move conflicting custom graphics, ambiguous NP hatching and edge-crossing silk to fabrication layer; preserve access and assembly references there. Fit C12/C13 nonpolar. |

![KiCad plots: original vs revision; rear shown from front](checks/audit.png)

## Layout and checks

The 83.94 × 51.74 mm outline, mounting pattern, I/O, U1 and control positions remain fixed. Shorter local routes take priority over moving panel interfaces. R3→C1 and R4→C2 combined **16.426 → 14.042 mm**. Routing vias **0 → 0**. All audio routing remains on the front; only two short rail links use rear copper. Total track length **451.478 → 454.426 mm** including bypasses. The new rear parts make this mixed assembly. Inspect the J1 cable exit near U1, RCA sleeve returns and actual rear standoffs. Keep cartridge wiring away from mains, transformers and loudspeaker currents.

| KiCad 10.0.8, inherited rules | Original | Revision |
|---|---:|---:|
| ERC errors / warnings | 3 / 145 | 0 / 159 |
| DRC errors / warnings, stored and refilled | 4 / 180 | 0 / 25 |
| Unconnected items | 0 | 0 |
| Parity warnings | 38 | 8 |

All 77 original logical pins retain their nets; verified the 4 added bypass pins and 23 electrical groups against the board, including repeated physical pads. No waivers added. ERC now has 141 grid, 15 symbol mismatch and 3 library warnings. DRC retains 25 footprint/library differences. Parity: seven board-only parts and U1 datasheet metadata. [Geometry](checks/metrics.json). Candidate PCB only saved as KiCad 10 format 20260206, from 20211014. Schematic remains 20211123, original project settings retained. Fontconfig warning during export; both faces and schematic rendered for review.

## Simulation evidence and reproduction

[TI RC4558 Rev H](https://www.ti.com/lit/ds/symlink/rc4558.pdf), Table 4-1, recommended operating conditions and supply/layout guidance: A out/−/+ 1/2/3, B +/−/out 5/6/7; bypass pins 4 and 8 locally. [TI SLOJ053](https://www.ti.com/lit/zip/sloj053) RC4558.301, ±15 V, two independent instances. Download the ZIP separately; it is not redistributed. The runner checks its hash, expands two linear POLY statements into equivalent linear sources and builds decks from KiCad-exported pin/value snapshots. Original R4 is interpreted as 1.5 kΩ. Ideal signal sources and supply; no board parasitic extraction. SMD bypasses are included, not RF validated.

From `simulation/` with Python, NumPy 2.1.3, Matplotlib 3.10.0 and ngspice 46 shared library:

```sh
python run.py /path/to/ngspice.dll /path/to/ti.zip
```

[Runner](simulation/run.py) · [Sweep](simulation/sweep.csv) · [Curves](simulation/curves.csv) · [Cable loading](simulation/loading.csv) · [Part corners](simulation/corners.csv) · [Tone and noise](simulation/quality.csv). H2–H10 Hann FFT, 18 cycles, 1 and 0.5 µs maximum step. Startup warned that spinit was missing; built-in primitives used. No physical measurements.

**Before power:** confirm RCA pinout, actual components and chassis fit, continuity and isolation of rails. With no cartridge or downstream amp, use current-limited split rails within device and capacitor limits. Verify U1.4 negative and U1.8 positive, check output DC after coupling, supply current and HF oscillation; stop for unexpected current, heating, rail saturation or oscillation. Test with inverse RIAA and real cable/load, then check hum and overload margin before connecting a cartridge. No fabrication approval.
