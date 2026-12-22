# LynxZ desktop THT • Corrective 02 — electrical restoration

**B for nominal simulated audio at 8 Ω · HOLD for hardware**

[Editable KiCad schematic](LynxZ-R02.kicad_sch) · [PDF](schematic.pdf) · [SPICE circuit](simulation/stereo.cir) · [Data](simulation/results/) · [Original fault report](../Corrective-01-HOLD/)

> Do not power the original or use its PCB for this revision. This is a proposed repair to the legacy discrete stereo amplifier, not a reconstruction certified by the original author. It keeps the differential input pairs, voltage amplification stages, bootstrap, diode strings, emitter followers and split supply. The original, prior candidate and other LynxZ boards are unchanged. No new PCB or fabrication files: thermal tracking and speaker protection affect placement and must be resolved first.

## What the simulation establishes

At ±24 V the original R24/R25 connection dissipates **at least 14.049 W**. The restored circuit has two separate filtered rails. In the complete stereo model at idle their feeds dissipate **16.20 and 9.51 mW**, respectively. The 15 V reference settles at 15.047 V. Both outputs settle at +2.36 mV. Those are predictions, not measurements.

![Comparison of three electrical trials and thermal sensitivity](simulation/results/study.png)

| Screen | Split-rail trial | Selected R02 | Decision |
|---|---:|---:|---|
| DC offset, 27 °C | −21.68 mV | +2.36 mV | Within ±30 mV |
| Gain at 1 kHz, source to speaker | 11.02 V/V | 9.79 V/V | Less gain; more input needed |
| 20 Hz–20 kHz relative to 1 kHz | −0.005 to +0.013 dB | −0.078 to +0.003 dB | Within ±0.5 dB |
| 1 kHz THD near 1 W | 0.00372% | 0.00360% | Below 0.05% |
| 1 kHz THD near 20 W | 0.01673% | 0.01627% | Below 0.1% |
| 10 kHz THD near 20 W | 0.06864% | 0.04977% | Improved |
| 10 kHz THD near 1 W | 0.09272% | 0.06689% | Still above 0.05% if extended beyond 1 kHz |
| SNR, unweighted, 1 W reference | 98.21 dB | 98.61 dB | Above 90 dB in model |
| Estimated phase margin, 8 Ω + 10 nF | 36.2° | 67.2° | Above 60° at this operating point |

**Power:** both channels driven in phase at 1 kHz, 1.8264 V peak per source → 19.999 W each into 8 Ω. Total DC input ≈69.48 W, estimated efficiency 57.6%, circuit loss ≈29.48 W. A higher sampled point reached 23.0 W per channel. Neither is a continuous rating or clipping limit. Simulated noise is 33.18 µV RMS. No mains, wiring, hum, transistor lot spread, speaker impedance curve or electrothermal feedback is included.

**Classification:** B requires passing the nominal 1 kHz distortion and power screens, response, offset, noise and loaded phase-margin targets. A additionally requires verified thermal and stability margins. The original remains D. No rating for physical performance, 4 Ω use, the previous TIP42 assembly or other variants.

## Correction register

| Area | Change and reason |
|---|---|
| R24/R25, C11/C15 | Keep 82 Ω and 220 µF. FP feeds R13/R16/R19 and C15 positive; FN feeds Q3/Q4 collectors, Q5/Q6 emitters, R7/R8 and C11 negative. No common supply junction. [Separate dummy-load sweep](simulation/results/dummy.csv): ±21.6/24/26.4 V, 0–25 mA per branch. No physical test board. |
| R5/R6, C11 | Ground the previously floating common input-bias return and C11 positive. Use 18 kΩ instead of 56 kΩ; reduce R17/R18 from 56 to 10 kΩ to reduce offset drift. Trade-off: lower input impedance and gain. |
| RV1 | Route incoming audio to ends 6/1, take outputs from wipers 5/2, ends 4/3 at ground. Verify physical gang direction and taper. SPICE collapses each wiper to its input at full volume only. |
| D1 and R13 | The legacy Schottky symbol marked “15V” is interpreted as a reverse-biased 15 V Zener; generic model, not an identified part. Check actual knee current and noise before acceptance. |
| R22/R23 | Replace ambiguous `1508` and PCB trimmers with **56 Ω fixed in the model only**. Taking 1508 literally predicts 4.82 A idle through R28 in an unconstrained model. Never use that trial as an assembly value. No trimmer settings inferred. |
| Q11/Q14, Q12/Q13 | Evaluate TIP35C/TIP36C as a complementary pair instead of TIP35/TIP42. Not a drop-in assumption. KiCad uses embedded TIP41/42 graphics with B/C/E pin order 1/2/3 and explicit candidate values. No land pattern selected. |
| C9/C10, C12/C13, C16/C17 | Nonpolar signal/feedback capacitors at existing capacitances; verify leakage, sizes and ratings. Capacitor voltage and resistor power ratings are not encoded as a production BOM. |
| C18/C19, C22/C23 | Change Miller compensation from 47 to 33 pF; add 3.3 pF across R11/R12. Rejected 82 pF + 4.7 pF trial: better margin but 0.113% THD at 10 kHz near 20 W. Keep these paths short and free of layer changes; stray pF matter. |
| R32/C24, R33/C25 | Add series 6.8 Ω / 100 nF from each output to return. Worst estimated margin across the [load and stray-capacitance sweep](simulation/results/parasitics.csv) rose from 18.8° to 62.3°. Verify actual resistor HF loss and return routing. |
| Supply boundary | Remove J1/J2, F1/F2, PS1/PS2, L1–L4 and C1/C2 from this DC-only study. J7/J8/J9 are +24 V, return and −24 V respectively. No connection to AC. These labels do not establish original spade positions. |

[All old/new schematic fields](values.json) · [R02 pin assignments](pins.json) · [ERC](erc.json). KiCad 10.0.8 read the independent 20211123-format sheet: **0 ERC errors, 37 library warnings** (34 mismatches, 3 symbol issues). All 185 exported pins across 85 references and 50 nets matched the deck-derived map including the stated connector, pot, diode, transistor and loop-injection conversions. This checks transcription, not the historical intent. Fontconfig warning during export; rendered sheet visually checked. No PCB DRC or parity claimed. Through-hole only is the intended assembly; footprints are deliberately blank pending dimensions, cooling and pinout review.

## Why layout is on hold

1. **Thermal tracking:** R28 idle current is 36.2 mA nominal. With output devices alone +40 °C it becomes 122.2 mA. At the same output rise, forcing the diode strings to track half or all of it yields 66.1 or 26.2 mA. Forced temperature is not a runaway test. Design a repeatable sensing mount or evaluate a thermally coupled bias spreader; test hot restart, open sensor and device variation. Do not select bias from this table.
2. **Turn-on:** 20 ms rail ramps with up to 10 ms skew produce up to 1.82 V on the loaded output. Add and verify speaker disconnect/delayed connection with DC fault and rail-loss detection, including shutdown, before attaching speakers.
3. **Power and layout:** [Device stress](simulation/results/stress.csv) at the 8 Ω high-drive point gives ≈6.51 W average Ic×Vce per left output device. Same drive into 4 Ω raises it to ≈11.8 W each and ≈4.46 A peak; not a 4 Ω approval. Require independent qualified review of safe operating area, bias, short-circuit protection, heatsink, live tabs, insulation and supply fault energy. Check drivers, bootstrap capacitor ratings, output resistors and damping network. Keep the high-current returns separate from input reference routing. Confirm the heatsink and THT envelopes before compacting. No hardware testing performed.

## Reproduction and limits

- Cases: `split` already includes the DC repair, new pair, fixed bias and pot correction; it is **not the failed original**. `trial82` is rejected. Only `final` corresponds to the KiCad sheet. Tiny 1e−18 F trial capacitors represent omitted branches.
- ngspice 46, ideal rails, 27 °C, 100 Ω sources, full volume, 8 Ω loads unless noted. [AC/noise](simulation/results/ac.csv) integrates 20 Hz–20 kHz; [loop](simulation/results/loop.csv) estimates −V(OL)/V(SENSE) using a series test source in the left feedback returns with input muted, local bootstrap intact. This is not a multiloop proof. [Startup](simulation/results/startup.csv), [bias](simulation/results/bias.csv), [area sensitivity](simulation/results/spread.csv) and [tones](simulation/results/thd.csv) are separate tests. Area scaling is artificial sensitivity, not production statistics.
- THD: both channels, final six of 24 cycles, interpolated to 32768 samples with periodic Hann window, harmonics 2–10. At 10 kHz this includes components to 100 kHz. Halving the maximum step to 0.25 µs at 1 kHz and 0.025 µs at 10 kHz reproduced the 20 W results. Not THD+N. Short runs exclude warm-up.
- [onsemi TIP35/D Rev. 7, p. 1](https://www.onsemi.com/pdf/datasheet/tip35a-d.pdf) and [TIP41A/D Rev. 12, p. 1](https://www.onsemi.com/pdf/datasheet/tip41a-d.pdf) for device families; [BC546](https://www.onsemi.com/pdf/datasheet/bc546-d.pdf) and [BC556](https://www.onsemi.com/pdf/datasheet/bc556b-d.pdf) for driver review. Vendor models are not redistributed.
- Use matching 64-bit Python, NumPy 2.1.3, Matplotlib 3.10.0 and ngspice 46. Prepare `cards.inc` per the [shared local instructions](../../Lynx%20amp%20Mini/Review%20variant%20-%20compact/simulation/README.md). Only Qucs BC546BP/BC556AP proxies and Nexperia 1N4148 proxy for D2–D7 are retained. Save onsemi [TIP35C](https://www.onsemi.com/download/models/lib/TIP35C.LIB) and [TIP36C](https://www.onsemi.com/download/models/lib/TIP36C.LIB) as `TIP35C.lib` and `TIP36C.lib` beside it. From `simulation/` run:

```sh
python prep_models.py MODEL_DIR
python run.py NGSPICE_LIBRARY MODEL_DIR/desktop.inc
python corners.py NGSPICE_LIBRARY MODEL_DIR/desktop.inc
python stress.py NGSPICE_LIBRARY MODEL_DIR/desktop.inc
```

Windows `desktop.inc` SHA-256: `2a48399a348903012cd02447e6a08bc951634a4467b903d4d9600a56a3381e6f`. Missing `spinit` warning; built-in primitives and explicit options used. Generated results replace local CSVs and chart. The schematic is editable independently; use the companion deck for simulation.
