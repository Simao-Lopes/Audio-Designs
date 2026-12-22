# NS-01 / R02 — shared drive, lower noise

**C · Corrective variant for review only. Do not fabricate or power.** This is a refinement of [R01](../Corrective-01-Mixed/), not a new amplifier design or a THT conversion. Original projects #50/#67/#68 and R01 remain untouched. The signal path passes the proposed nominal tests, but the power budget fails the 1 V RMS stereo / 32 Ω stress case. No hardware measurements.

[KiCad project](NS-01%20SMD.kicad_pro) · [Schematic PDF](checks/schematic.pdf) · [Layout](NS-01%20SMD.kicad_pcb) · [Parts and placement](checks/placement.csv) · [Pin map](checks/pins.json)

![Current sharing and noise comparison](simulation/comparison.png)

## Why change a circuit that passed the earlier simulation?

The first test used identical parts. R01 had two independent high-pass networks driving followers whose outputs join through low resistances. Capacitance differences create a phase difference. The amplifiers can then exchange current even when the headphones require little current.

| Change from R01 | Purpose and trade-off |
|---|---|
| Remove C25, C26, R10, R11 and their obsolete branches. Join U2.3 to U2.5 and U3.3 to U3.5 on the front under their SOIC bodies. | C23/R8 and C24/R9 now each feed a matched pair of inputs. Eliminates differential RC error, not intrinsic op-amp offset. Both followers now depend on one bias return per channel. |
| R3–R6 10 kΩ → 4.7 kΩ; C16/C17 4.7 → 10 µF | Lower resistor noise while retaining nominal gain ratio and low-frequency time constant. More feedback loading; verify 1206 effective capacitance and dielectric linearity. C19/C20 remain 68 pF; the HF pole changes. |
| R12–R15 1 → 2.2 Ω | Reduce offset-driven current and light-load peaking. Nominal parallel series resistance increases from 0.5 to 1.1 Ω, reducing damping and loaded gain. A 3.3 Ω trial missed the 1.90 V/V minimum into 32 Ω (1.883 V/V). |
| Rear and front revision marks updated, supply text separated on the schematic. | Preserve probe locations, no-bias instruction and power lockout. No connector or outline moves. |

**Layout:** 58 → 54 fitted footprint records; 21 vias unchanged. Existing front and rear bypass capacitors retained. The pin comparison removed only the eight pins of the four deleted components, and only U2.5 and U3.5 changed net among surviving pins. All 137 mapped identifiers agreed with the PCB, including checks of repeated pads; U4.10 is unused. Verify package clearance and return paths on the assembled board.

![Front and mirrored solder side](checks/silk.png)

[Before copper](checks/before-cu.png) · [R02 copper](checks/cu.png) · [Before schematic](checks/before-schematic.png) · [R02 schematic](checks/schematic.png) · [Before legend](checks/before-silk.png)

## Signal model — both revisions rerun under identical conditions

TI OPA167x Final 1.6 adapted for ngspice 46, ideal ±5 V, 27 °C, equal input signals through 100 Ω per channel. Values below use 32 Ω / 100 pF unless noted. Acceptance screens: gain 1.90–2.10 V/V, 20 Hz–20 kHz within ±1 dB of 1 kHz; additional diagnostic flag at 1 dB wideband peaking. These are review targets, not specifications.

| Simulation | R01 | R02 |
|---|---:|---:|
| Gain at 1 kHz, 32 Ω | 1.950 | 1.914 |
| Gain at 1 kHz, 300 Ω / 1 nF | 1.977 | 1.973 |
| 20 Hz relative to 1 kHz | −0.335 dB | −0.335 dB |
| Left output noise, integrated 20 Hz–20 kHz | 2.979 µV RMS | 2.301 µV RMS |
| Differential current at 20 Hz under capacitor stress | 6.60 mA peak | ≈0 in matched model |
| Circulating DC with 2 mV extra offset on U2B | 0.999 mA | 0.454 mA |
| Nominal left output DC | 0.490 mV | 0.481 mV |
| Peak above 1 kHz reference, 1 MΩ ∥ 2 nF | 2.35 dB | 0.93 dB near 7.85 MHz |

AC sweep 1 Hz–100 MHz at 200 points/decade. Differential current is half the branch-current difference, scaled to 100 mV peak input. Stress uses +20% C23/C24 and −20% C25/C26 where present. The shared-only trial isolates the effect of deleting the second RC: it cures that imbalance but barely changes noise. The 22.8% reduction is modeled output voltage noise, partly due to lower gain; it excludes supply noise and physical pickup. DC and noise columns in the [raw comparison](simulation/comparison.csv) repeat each design’s nominal 32 Ω test, not the swept AC loads. The identical paired macromodels do not represent production variation. Peaking is not phase margin. No THD, clipping, startup, maximum power or thermal claims.

## Power is still the limiting factor

[Calculated scenarios](simulation/budget.csv) use the positive-rail model idle current (12.03 mA for six sections) as a symmetric estimate, plus 0.5 mA allowance, 6 mA regulator current and ideal class-B stereo sine demand `2√2 × Vrms / (π R)` per rail. This is an average estimate, not a worst-case bound. Nominal regulator loss uses 7 V drop plus 12 V times regulator current. [CUI PESE1-S5-D12-M dual table](https://www.mouser.com/datasheet/2/670/pese1_m-1596013.pdf): 5–42 mA per rail; 1 W total. Neither the converter nor the regulators are simulated dynamically.

| Stereo demand | Estimated per raw rail | Estimated loss per regulator |
|---|---:|---:|
| Idle | 18.53 mA | 160 mW |
| 0.5 V RMS each / 32 Ω | 32.60 mA | 258 mW |
| 1 V RMS each / 32 Ω | **46.66 mA — exceeds 42 mA** | 357 mW theoretical |
| 1 V RMS each / 300 Ω | 21.53 mA | 181 mW |

Do not infer a safe output level from this table. One output socket at a time; J3 sockets are parallel. Before host integration, independently qualify a separate current-limited dummy-load supply fixture for startup, load steps, dropout, USB current allocation, input filter ringing, ripple and temperature. For sustained 1 V / 32 Ω stereo, revise the supply or load requirement; do not rely on the candidate as rated. Review C9 across USB return and raw negative; no safety isolation assumed. Then verify output DC, plug transients, oscillation, sharing, temperature and distortion on dummy loads before headphones. Stop on abnormal DC, heating, oscillation, current limiting or a missing rail.

### Parts and service checks

- ST [L78L rev 30, figs 2–3, tables 13/29](https://www.st.com/resource/en/datasheet/l78l.pdf) and [L79L rev 19, fig 2, table 3](https://www.st.com/resource/en/datasheet/l79l.pdf): SOT-89 candidates U5 L78L05ABUTR 1 OUT, 2/tab GND, 3 IN; U6 L79L05ABUTR 1 GND, 2/tab IN, 3 OUT. Pin roles agree with CAD; confirm land patterns, capacitors and thermal copper before purchase.
- [Amphenol ACJS-MHD985 drawing 55010386-001-1 rev 1](https://www.amphenol-sine.com/pdf/datasheet/ACJS-MHD985.pdf): the board straps switch and signal contacts by function: sleeve 1/4/7/10, ring 2/5/8/11, tip 3/6/9/12. Twelve 1.3 mm drills. Check physical fit, switch action, both plug sizes and J1 edge geometry against samples; this is not a mechanical sign-off.
- **Unpowered only:** remove USB, input and both plugs, discharge and verify zero volts before measuring Ω. Rear A (J2.S) to B (J3.S) should approach shorted-probe resistance. Not USB ground. No bias trim.

## Verification and replay

[KiCad 10.0.8 reports](checks/R02/): 0 ERC errors, 236 off-grid warnings; saved and refilled DRC each 0 errors, 48 library mismatches, 0 opens, 0 parity differences. Same legacy formats and inherited rule settings as R01, no new waivers. Inspect the ignored-check lists in the JSON; do not bulk-update library geometry.

[TI model download SBOMAC5D](https://www.ti.com/lit/zip/sbomac5) · [OPA1678 datasheet](https://www.ti.com/lit/ds/symlink/opa1678.pdf) · [Runner](simulation/run.py) · [Generated signal deck](simulation/final.cir)

Extract OPA167x.LIB locally, not redistributed. From `simulation` run `python -B run.py "path/to/ngspice.dll" "path/to/OPA167x.LIB"` with 64-bit Python, NumPy 2.1.3 and Matplotlib 3.10.0. The runner checks the model SHA-256, builds from the R01 stage template, injects the adapted library in memory in place of `desktop.inc` and writes the comparison, plot, budget and final deck. Use the runner, not the deck alone. PSpice compatibility, explicit 27 °C parameter, logical OR translation, clamped piecewise-linear table equivalents and midpoint SW approximations for VSWITCH were needed because the local shared library lacked XSPICE models. The missing spinit warning did not prevent the runs. This conversion is not vendor validated, especially near limiting. No model or binary bundled.
