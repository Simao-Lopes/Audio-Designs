# NS-01 R05 · Single-board USB headphone amplifier

**B · Nominal simulation pass. Hardware validation pending.** This corrective variant of [R04](../Corrective-04-USB/) clears its stereo current bottleneck without changing the amplifier, connectors, outline or USB-only power requirement. Not a fabrication or power release. No bench measurements.

[KiCad](NS-01%20SMD.kicad_pro) · [Schematic PDF](checks/schematic.pdf) · [PCB](NS-01%20SMD.kicad_pcb) · [BOM](BOM.csv) · [Placement](checks/placement.csv) · [Pin map](checks/pins.json)

## What changed

- **Power:** R04’s U5/U6 could not guarantee the simulated 100+ mA rail demand at their actual input voltage. A higher-current regulator pair would need guaranteed headroom at the low raw corner, thermal copper and two new qualified parts. Instead, use the [TI OPA1678](https://www.ti.com/lit/ds/symlink/opa1678.pdf) recommended ±2.25 to ±18 V supply range. **VCC/VEE are no longer regulated ±5 V.** Do not connect external 5 V loads or reuse R04 rail limits. No active current limit on these filters.
- **Filter:** U4.6 → R16 → VCC and U4.4 → R17 → VEE. Both 15 Ω 1% 250 mW, 1206. C21/C22 increase 2.2 → 22 µF 25 V X5R; retain C12/C13 and local 100 nF bypasses, specify ≥25 V on secondary supply capacitors. Two explicit ERC feeds after the resistors describe the DC path from U4, not new sources. The ±5 V Aimtec alternative had no TME PT stock and needs 20 mA minimum per rail; not selected.
- **Layout:** replace both SOT-89 footprints; remove obsolete ground spurs. Shorten negative feed. Move positive feed to front copper, exchanging a layer change for a local C21 ground via. 21 vias, 50 fitted components, approx. 73.79 × 32.08 mm. No extra board. R16/R17 identified on front; rear A/B are audio sleeves, **not** USB return. U4 is a soldered SIP, not a safety barrier.

![Stereo transient and filter input currents](simulation/drive.png)

## Stereo test | 32 Ω + 100 pF each, aligned channels

**Target:** 1 V RMS each (31.25 mW/channel), ±1% amplitude at each driven test point, under 111 mA per rail and 2 W total. Test input scaled from AC gain at each frequency, not a fixed-input flatness test. Results are last-cycle AC RMS and peak currents drawn from the modeled raw sources, not USB port currents.

| Test | Output each | Larger rail peak | Lowest filtered magnitude |
|---|---:|---:|---:|
| ±9 V, 22 µF, 1 kHz | 0.99994 V | 64.22 mA | 8.04 V |
| ±6.92 V, 4 µF, 1 kHz | 0.99993 V | 95.44 mA | 5.47 V |
| ±6.92 V, 4 µF, 20 Hz | 1.00027 V | 101.94 mA | 5.38 V |
| ±6.92 V, 4 µF, 20 kHz | 1.00012 V | 47.03 mA | 6.21 V |
| Drooping source, 4 µF, 20 Hz | 1.00027 V | 101.94 mA | 6.30 V |

[All nine transient runs](simulation/sine.csv) · [Generated deck](simulation/final.cir) · [AC, DC, noise](simulation/comparison.csv) · [Supply injection](simulation/rejection.csv)

Nominal 1 kHz rerun at 2 and 1 µs maximum step. Across tested final cycles, source peak ≤1.265 W combined and average loss <44 mW per filter resistor. Bass leaves only **9.06 mA** peak margin. Idle model draws ~12 mA on positive versus 11 mA minimum. Both margins require real samples. Do not infer a 16 Ω rating or use both parallel sockets.

[Aimtec AM2DS-LPZ pp. 3–7](https://aimtec.com/site/Aimtec/files/Datasheet/HighResolution/AM2DS-LPZ.pdf): non-H30 AM2DS-0509DLPZ. Assumed 4.75–5.25 V at U4; independent stress bounds `9 × (1 ± 0.16 ± 1.2 × 0.05) ± 0.10 V` stack accuracy, line and ripple, not a guaranteed joint envelope. Separate p.6 load-line approximation: ±8.535 V through 6.76 Ω per side. 4 µF effective is a sensitivity test, not a verified MLCC bias rating. LED/R7 approximated by 1 mA, bypasses lumped per rail. No switching, ESR/ESL, cross-regulation, temperature or startup model. Peak input inrush is **not** bounded by the steady-state results. Nominal 1 kHz source average 0.735 W. Even 0.905 W at assumed 70% efficiency and 4.75 V implies about 272 mA average; use a dedicated regulated 5 V ≥1 A USB source, short cable, no PC-port assumption, no USB negotiation or USB audio.

![Signal comparison](simulation/comparison.png)

TI OPA167x Final 1.6 adapted for ngspice 46, 27 °C, 100 Ω per input. Gain 1.914 V/V at 1 kHz (target 1.90–2.10), −0.3345 dB at 20 Hz, within ±1 dB over 20 Hz–20 kHz. Left DC 0.481 mV; integrated signal-model noise 2.301 µV RMS, effectively unchanged from R04. No-load 2 nF peaking +0.926 dB narrowly below 1 dB flag, not phase margin. DC/noise columns repeat nominal 32 Ω results. Single-rail positive raw injection gives 89.76 dB modeled rejection near 219 kHz with ideal 22 µF. Not comparable to injection after the old regulators and not evidence of actual switching noise, THD or listening quality.

**Grade rule:** C misses a nominal target; B passes those targets in simulation but lacks physical validation; A requires verified supply, stability and thermal margins. This is B, not an unconditional power rating.

## Layout and checks

![Front and mirrored rear](checks/silk.png)

[R04 copper](checks/before-cu.png) → [R05 copper](checks/cu.png) · [R04 schematic](checks/before-schematic.png) → [R05 schematic](checks/schematic.png) · [Original legend for comparison](checks/before-silk.png)

[KiCad 10.0.8](checks/USB5/): 0 ERC errors, 222 off-grid warnings. Saved and refilled DRC each 0 errors, 43 library footprint differences, zero opens and parity differences. Verified 127 numbered pin identifiers including repeated physical pads. No rule relaxation or format migration. Inspect library differences, footprint tolerances, mask/paste, fabricator rules and enclosure fit before release.

## Portugal · sourcing snapshot 2026-12-22

TME PT net, single units unless noted. J1–J3 carried from same-day R04 check. Lifecycle and replacements unverified. Stock can change.

| Ref | MPN | Stock | Price each |
|---|---|---:|---:|
| U4 | [AM2DS-0509DLPZ](https://www.tme.eu/pt/en/details/am2ds-0509dlpz/dc-dc-converters/aimtec/) | 17 | €2.19 |
| R16/R17 | [CRCW120615R0FKEAHP](https://www.tme.eu/pt/en/details/crcw120615r0fkeahp/smd-resistors/vishay/) | 41 | €0.12 at 10 |
| C21/C22 | [GRM31CR61E226KE15L](https://www.tme.eu/pt/details/grm31cr61e226ke15l/capacitores-mlcc-smd/murata/) | 99406 | €0.86 |
| J1 | [47590-0001](https://www.tme.eu/pt/en/details/mx-47590-0001/usb-ieee1394-connectors/molex/47590-0001/) | 514 | €0.70 |
| J2 | [SJ1-3533NG](https://www.tme.eu/pt/en/details/sj13533ng/jack-connectors/same-sky-r/sj1-3533ng/) | 1497 | €1.03 |
| J3 | [ACJS-MHD985](https://www.tme.eu/pt/en/details/acjs-mhd985/jack-connectors/amphenol/) | 47 | €3.43 |
| U1–3 ×3 | [OPA1678IDR SOIC-8, LCSC](https://www.lcsc.com/product-detail/C192421.html) | 80 | US$0.9911 single, tax unknown |

U4 plus ten resistors and two reservoirs: **€5.11 net / €6.21 gross** at displayed tiers. With connectors €10.27 net plus US$2.97 for three amps. Not a full BOM or landed quote; C6, small passives, D1, shipping, import and PCB not costed. No savings claim versus R04. Check capacitor bias curves; Samsung CL31A226KAHNNNE is a potential second source only. OPA1678IDR is a sourcing risk: TME PT and DigiKey PT out, LCSC listed 80; verify Portugal checkout before purchase. OPA1688 not qualified here. No orders.

## Hardware gate

- [Amphenol ACJS-MHD985 drawing 55010386-001-1 rev 1](https://www.amphenol-sine.com/pdf/datasheet/ACJS-MHD985.pdf): the board straps switch and signal contacts by function: sleeve 1/4/7/10, ring 2/5/8/11, tip 3/6/9/12. Twelve 1.3 mm drills. Check physical fit, switch action, both plug sizes and J1 edge geometry against samples; this is not a mechanical sign-off.
- **Unpowered only:** remove USB, input and both plugs, discharge and verify zero volts before measuring Ω. Rear A (J2.S) to B (J3.S) should approach shorted-probe resistance. Not USB ground. No bias trim.

After independent review, use current-limited USB without headphones. Check startup inrush, each raw rail vs U4.5, minimum loading at idle and unbalanced drive, effective C, rail tracking, reverse discharge and shutdown pops. Check 150 Ω then 32 Ω dummy loads, offset and plug transients, distortion, ripple, output sharing and oscillation with cable capacitance. Soak at high input and inspect U2/U3 temperature: higher rails shift heat into the amplifiers. Stop on abnormal DC, oscillation, missing rail, overheating, current limiting or excursion outside the screened operating range. Do not attach headphones before these checks.

### Replay

[TI model download SBOMAC5D](https://www.ti.com/lit/zip/sbomac5) · [OPA1678 datasheet](https://www.ti.com/lit/ds/symlink/opa1678.pdf) · [Runner](simulation/run.py) · [Generated signal deck](simulation/final.cir)

Extract OPA167x.LIB locally, not redistributed. From `simulation` run `python -B run.py "path/to/ngspice.dll" "path/to/OPA167x.LIB"` with 64-bit Python, NumPy 2.1.3 and Matplotlib 3.10.0. The runner checks the model SHA-256, builds from the R01 stage template, injects the adapted library in memory in place of `desktop.inc` and writes the comparison, plots, transients and final deck. Use the runner, not the deck alone. PSpice compatibility, explicit 27 °C parameter, logical OR translation, clamped piecewise-linear table equivalents and midpoint SW approximations for VSWITCH were needed because the local shared library lacked XSPICE models. The missing spinit warning did not prevent the runs. This conversion is not vendor validated, especially near limiting. No model or binary bundled.
