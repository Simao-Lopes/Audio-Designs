# NS-01 · R04 | One-board USB headphone amplifier

**C — corrective review candidate. Hold fabrication and power.** The stereo signal model passes the nominal audio tests. The original 1 V RMS/channel into 32 Ω supply target does **not** pass. C means usable design evidence with a significant unresolved performance limit, not a listening score. No physical measurements.

[KiCad](NS-01%20SMD.kicad_pro) · [Schematic PDF](checks/schematic.pdf) · [PCB](NS-01%20SMD.kicad_pcb) · [BOM](BOM.csv) · [Placement](checks/placement.csv) · [Pin map](checks/pins.json)

**J1 → U4 → U5/U6 → stereo amplifier, all on the same board.** Use case: dedicated regulated 5 V USB charger or power bank rated ≥1 A, short cable, target 4.90–5.25 V at U4 under load. Analogue input J2; use only one of J3’s parallel sockets. No data, negotiation, USB audio, second supply board or external bipolar supply. Not qualified for an arbitrary computer port. U4 is a soldered SIP DC/DC component, not a daughterboard. Functional separation only, not safety isolation.

![Front and mirrored rear](checks/silk.png)

## What changed from [R02](../Corrective-02-Shared/)

| Problem | Correction | Evidence / trade-off |
|---|---|---|
| 1 W PESE1-S5-D12-M exceeds 42 mA/rail at the stress point | U4 → non-H30 Aimtec AM2DS-0509DLPZ, 2 W, nominal ±9 V, 11–111 mA per rail | Calculated average 46.66 mA now inside converter range; nominal regulator loss per side falls from 357 to 217 mW at that hypothetical load. Not a regulator pass. |
| Unqualified filter and C9 coupling USB return to raw negative | Delete L1, C5, C9, C18 and redundant USB power flag. Route J1.1 directly to U4.1, J1.5/shield to U4.2. Move C6 across U4 input and C12/C13 beside outputs. Notch audio return plane under primary. | Aimtec typical circuit, **not** the EMI filter. C6 4.7 µF ≥16 V; C12/C13 1 µF ≥25 V. Verify effective C, inrush and conducted noise; no compliance claim. |
| Larger module conflicted with J2 | Custom SIP land pattern: 2.54 mm grid, 1 mm holes; 4 negative, 5 audio common, 6 positive, no 7. Printed face toward regulators. Bottom edge extended 1.50 mm. | Approx. 73.79 × 30.58 → 73.79 × 32.08 mm; 21 vias unchanged. Check enclosure and sample fit, especially pin setback and module height. Do not copy the standalone fixture footprint. |
| Preserve audio performance | Keep R02 gain, shared coupling, 2.2 Ω sharing resistors and local bypasses. Specify ST suffixes on U5/U6. Shift rear service text clear of pads; mark pin 1. | 50 fitted components; only C6/C12/C13/U4 moved among retained parts. Checked 129 distinct numbered pin identifiers including repeated pad checks. |

[R02 copper](checks/before-cu.png) → [R04 copper](checks/cu.png) · [Before schematic](checks/before-schematic.png) → [After](checks/schematic.png) · [Before silk](checks/before-silk.png)

## Performance | simulated, not measured

![TI macro comparison](simulation/comparison.png)

[ngspice 46 AC, DC and noise](simulation/comparison.csv) · [Stereo sine](simulation/sine.csv) · [Rail injection](simulation/rejection.csv)

TI OPA167x Final 1.6 adapted model, ideal ±5 V, 27 °C, equal signals through 100 Ω per channel. R04 retains R02 nominal performance; the noise improvement is versus R01, **not** evidence of quieter USB power. 32 Ω + 100 pF: gain 1.914 V/V at 1 kHz (target 1.90–2.10), −0.335 dB at 20 Hz, within ±1 dB from 20 Hz to 20 kHz. Left DC 0.481 mV; integrated output noise 2.301 µV RMS vs R01 2.979 µV. Offset stress of 2 mV on U2B gives 0.454 mA circulation. Shared-only is a discarded comparison. Noise/DC columns repeat nominal 32 Ω results. Worst wideband peak +0.927 dB at 1 MΩ / 2 nF, close to the 1 dB flag; not a phase margin test.

| Stereo 1 kHz target | Ideal-rail output per channel | Peak supply draw + / − | Conclusion |
|---|---:|---:|---|
| 0.25 V / 32 Ω | 0.250 V RMS · 1.95 mW | 34.12 / 34.37 mA | Candidate bench point |
| 1 V / 150 Ω | 1.000 V RMS · 6.67 mW | 31.31 / 31.57 mA | Candidate bench point |
| 1 V / 32 Ω | 1.000 V RMS · 31.25 mW | 100.39 / 101.59 mA | **Reject as a rating** |

Five sine cycles, last cycle AC RMS; ideal sources can supply current the PCB may not. No claim for THD, clipping, startup, production spread or capacitive stability. Injecting AC on one regulated rail at a time gives 82.8 dB output rejection at 1 kHz but just 36.4 dB near U4’s typical 220 kHz. Measure ripple and intermodulation; switching pickup is absent from the model.

### Supply limits

[Aimtec R0 09/24/A, pp. 3–7](https://aimtec.com/site/Aimtec/files/Datasheet/HighResolution/AM2DS-LPZ.pdf) · [Calculated budget](simulation/budget.csv) · [First-order simulation](simulation/dynamic.csv)

- ST’s relevant ±5% range is 1–40 mA with 7–20 V magnitude input. Do not apply a 70 mA test at 10 V to nominal 9 V. Budget assumes 12.03 mA idle per side + 0.5 mA allowance, aligned stereo peak `2√2 Vrms/R` (average divided by π), plus 6 mA per regulator. Verify minimum load at idle and unbalanced loads. Do not extrapolate rows outside 11–111 mA or 2 W. USB average estimates use assumed 70% efficiency, not startup limits.
- At 4.75 V the p.6 lower slope with 1.2%/% line sensitivity gives 8.26 V minimum for 0.25 V / 32 Ω in the 20 Hz RC proxy (0.4–1 µF). A separate conservative stack of −16% accuracy, line and 100 mV ripple trough gives **6.92 V**, below 7 V. At 4.90 V it gives 7.244 V. These are sensitivity screens, not guaranteed distributions. At 506 mA catalogue full-load input a 5.00 V source allows only ~0.20 Ω total loop resistance for 4.90 V. Check actual cable and connector losses.
- No switching or regulator control-loop model. Improving 32 Ω drive calls for better guaranteed peak regulation on both rails, not simply a bigger USB charger. Check thermal copper, regulator stability and raw bypass placement before release.

## Portugal sourcing · 2026-12-22 snapshot

TME PT single-unit net EUR, one each unless indicated. Stock is a snapshot, not reserved. Lifecycle and replacements not verified; treat exact mechanical parts and U4 as single-source risks.

| Ref | Part | Stock | Unit |
|---|---|---:|---:|
| U4 | [AM2DS-0509DLPZ](https://www.tme.eu/pt/en/details/am2ds-0509dlpz/dc-dc-converters/aimtec/) | 17 | €2.19 |
| U5 | [L78L05ABUTR](https://www.tme.eu/pt/en/details/l78l05abutr/fixed-voltage-regulators/stmicroelectronics/) | 99962 | €0.24 |
| U6 | [L79L05ABUTR](https://www.tme.eu/pt/en/details/l79l05abutr/fixed-voltage-regulators/stmicroelectronics/) | 1625 | €0.33 |
| J1 | [47590-0001](https://www.tme.eu/pt/en/details/mx-47590-0001/usb-ieee1394-connectors/molex/47590-0001/) | 514 | €0.70 |
| J2 | [SJ1-3533NG](https://www.tme.eu/pt/en/details/sj13533ng/jack-connectors/same-sky-r/sj1-3533ng/) | 1497 | €1.03 |
| J3 | [ACJS-MHD985](https://www.tme.eu/pt/en/details/acjs-mhd985/jack-connectors/amphenol/) | 47 | €3.43 |
| U1–3 ×3 | [OPA1678IDR SOIC-8, LCSC](https://www.lcsc.com/product-detail/C192421.html) | 80 | US$0.9911 single, tax unknown |

**€2.76** conversion/regulation; **€7.92** with jacks and USB, plus US$2.97 for three amps. Not a delivered BOM. No TME PT or DigiKey PT stock confirmed available for the fitted amps; imported shipping may erase the saving. [OPA1688IDR](https://www.tme.eu/pt/en/details/opa1688idr/rtv-audio-integrated-circuits/texas-instruments/) at €2.26, 2157 listed, is **not** a validated substitution. Recheck availability, passives, D1, MOQ, effective capacitance, VAT, freight and PCB cost before buying. No order placed.

## Verification and release gates

KiCad 10.0.8 [full reports](checks/USB4/): ERC 0 errors, 221 off-grid warnings. Saved and refilled DRC each 0 errors, 43 library footprint differences, zero opens and zero parity differences. No new exclusions; inherited rule settings, not fab rules. Inspect differences before any library refresh. Reviewed schematic, both copper faces and mirrored rear legend.

- ST [L78L rev 30, figs 2–3, tables 13/29](https://www.st.com/resource/en/datasheet/l78l.pdf) and [L79L rev 19, fig 2, table 3](https://www.st.com/resource/en/datasheet/l79l.pdf): SOT-89 candidates U5 L78L05ABUTR 1 OUT, 2/tab GND, 3 IN; U6 L79L05ABUTR 1 GND, 2/tab IN, 3 OUT. Pin roles agree with CAD; confirm land patterns, capacitors and thermal copper before purchase.
- [Amphenol ACJS-MHD985 drawing 55010386-001-1 rev 1](https://www.amphenol-sine.com/pdf/datasheet/ACJS-MHD985.pdf): the board straps switch and signal contacts by function: sleeve 1/4/7/10, ring 2/5/8/11, tip 3/6/9/12. Twelve 1.3 mm drills. Check physical fit, switch action, both plug sizes and J1 edge geometry against samples; this is not a mechanical sign-off.
- **Unpowered only:** remove USB, input and both plugs, discharge and verify zero volts before measuring Ω. Rear A (J2.S) to B (J3.S) should approach shorted-probe resistance. Not USB ground. No bias trim.

After independent design review only: qualify on the same board with current-limited USB, no headphones, monitoring both raw and regulated rails. Stop on abnormal current, overshoot, missing rail, regulated magnitude outside 4.75–5.25 V, oscillation, excessive DC or heating. Verify idle, plug events, cable droop, short protection, thermal soak, DC offset, THD+N and spectrum into dummy loads first. No bias trim.

### Replay

[TI model download SBOMAC5D](https://www.ti.com/lit/zip/sbomac5) · [OPA1678 datasheet](https://www.ti.com/lit/ds/symlink/opa1678.pdf) · [Runner](simulation/run.py) · [Generated signal deck](simulation/final.cir)

Extract OPA167x.LIB locally, not redistributed. From `simulation` run `python -B run.py "path/to/ngspice.dll" "path/to/OPA167x.LIB"` with 64-bit Python, NumPy 2.1.3 and Matplotlib 3.10.0. The runner checks the model SHA-256, builds from the R01 stage template, injects the adapted library in memory in place of `desktop.inc` and writes the comparison, plot, budget and final deck. Use the runner, not the deck alone. PSpice compatibility, explicit 27 °C parameter, logical OR translation, clamped piecewise-linear table equivalents and midpoint SW approximations for VSWITCH were needed because the local shared library lacked XSPICE models. The missing spinit warning did not prevent the runs. This conversion is not vendor validated, especially near limiting. No model or binary bundled.
