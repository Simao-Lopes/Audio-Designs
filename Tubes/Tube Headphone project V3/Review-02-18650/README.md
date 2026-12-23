# JAN6418 V3 · 02 / USB-C and 18650 feasibility

**Output-stage experiment only · complete amplifier unrated · do not build.** The [original board blockers](../Review-01-Baseline/) still apply. No original files changed. No PCB, enclosure or charging release.

## Design decisions

Two owner-supplied JAN6418s; USB-C 5 V charging and one protected standard 4.2 V Li-ion 18650. Analogue input, ordinary stereo TRS headphones, main target 1 V RMS at 32 Ω per channel. Separate 16 Ω stress test at 0.5 V. Do not connect this cell or USB to the original two-battery board.

- **Filaments:** [Raytheon CK6418 p.1](https://frank.pocnet.net/sheets/084/c/CK6418.pdf) shows 1 plate, 2 screen, 3 filament negative, 4 grid, 5 filament positive. [Tung-Sol 6418](https://frank.pocnet.net/sheets/127/6/6418.pdf) gives 1.25 V / 10 mA. The original connects the high end to U1.3. Replace the series chain with equal parallel DC feeds: a directly heated cathode at a different potential in each channel changes bias. A fixed [1.2 V LDO](https://www.ti.com/lit/ds/symlink/tlv755p.pdf) is a test candidate, not an exact 1.25 V supply. At 4.4 V and 20 mA total, nominal loss 64 mW. Verify cold inrush, lead polarity, operating point, matching and microphonics on the actual tubes. Do not assume a generic pentode model describes this triode connection.
- **Power:** candidate [BQ24074](https://www.ti.com/lit/ds/symlink/bq24074.pdf) power path, USB-C sink only, independent CC terminations, input-current policy, protection, cell temperature sensing, charge termination, reverse insertion, low-cell cut-off and thermal checks required. No charging current set until protected cell and holder are selected. Reserve a quiet battery-only mode. Separate heater LDO from a filtered plate boost; [TPS61040](https://www.ti.com/lit/ds/symlink/tps61040.pdf) is a low-current plate candidate only. No assumption it can also support headphone peaks. Output rail architecture still open. At 3.2 V, 80% assumed efficiency and 36 mA average from 9 V, output plus heaters alone need roughly 147 mA. Not a runtime estimate. Require qualified independent Li-ion and thermal review before hardware trials.

## Headphone drive | post-tube design study

![Output comparison](loads.png)

[56 load runs](loads.csv) · [Branch resistance trials](stability.csv) · [Damping trials](snubber.csv) · [Example SPICE deck](stage.cir)

Instead of claiming the OPA2134 will drive low impedances, test two shared-input followers per channel, each with a 2.2 Ω sharing resistor. **Experimental alternative**, not an OPA2134 substitution in the existing PCB. TI OPA167x Final 1.6 model, 27 °C, ideal midpoint input and 8/9 V single supply represented about zero, headphone return to the negative supply node. No tube, charger or boost model. At 9 V, 1 nF cable, 1200 µF effective coupling (1500 µF nominal minus 20%):

| Load | 1 kHz RMS per channel | 20 Hz vs 1 kHz | Peak positive supply |
|---|---:|---:|---:|
| 16 Ω | 0.500 V | −0.608 dB | 95.86 mA |
| 32 Ω | 1.000 V | −0.171 dB | 96.08 mA |
| 80 Ω | 1.000 V | −0.029 dB | 43.30 mA |
| 300 Ω | 1.000 V | −0.002 dB | 17.43 mA |

Using the original 220 µF value in the same experiment gives −3.41 dB at 32 Ω. Prefer 1000 µF if only 32 Ω and above are needed (−0.375 dB at 800 µF); 1500 µF accommodates 16 Ω within 1 dB. Check pop suppression, discharge path, ESR and space before selection. Each load uses its own 1 kHz gain compensation, not a common input sensitivity. Last-cycle RMS excludes DC. No distortion, noise or phase-margin claim.

**Iterated fix:** at 9 V and 1000 µF, sweeping 100–2000 pF at 32/80/300 Ω and 1 MΩ gave up to +7.88 dB peaking. Raising branch resistance sacrificed output impedance. A 10 Ω + 22 nF series shunt per channel after the output capacitor brought the same sweep below +0.001 dB. This is a linear-model screen, not proof of stability. Repeat with parasitics, mismatch, square waves, RF and plug transients on dummy loads. The initial unshifted simulation failed convergence; equivalent midpoint coordinates converged. Run `sweep.py`, `damp.py`, `run.py` separately with the two positional arguments `ngspice.dll OPA167x.LIB` as in the [model and adaptation notes](../../Octal%20Phono%20Stage/NS-01%20SMD/Corrective-05-RC/#replay). Python, NumPy, Matplotlib, ngspice 46, [TI model](https://www.ti.com/lit/zip/sbomac5) not redistributed. Switch/table approximations not vendor approved.

## Portugal screen · 2026-12-23 · one each unless indicated

| Candidate | Source | Stock | Qty 1 |
|---|---|---:|---:|
| BQ24074RGTR VQFN | [DigiKey PT](https://www.digikey.pt/en/products/detail/texas-instruments/BQ24074RGTR/2047269) | 6329 | €2.23 tax unverified |
| TLV75512PDBVR SOT-23 | [TME PT](https://www.tme.eu/pt/en/details/tlv75512pdbvr/ldo-fixed-voltage-regulators/texas-instruments/) | 93 | €0.37 net / €0.45 gross |
| TPS61040DBVR SOT-23 | [TME PT](https://www.tme.eu/pt/en/details/tps61040dbvr/voltage-regulators-dc-dc-circuits/texas-instruments/) | 1033 | €1.73 net / €2.13 gross |

Not a BOM. Freight, lifecycle, substitutes and actual cell dimensions pending. OPA1678IDR ×2 is a simulation candidate only: recent TME PT and DigiKey PT stock gap, so do not lock it into the layout. No order. Hold 3D handoff until design, safety, bench and mechanical checks are closed.
