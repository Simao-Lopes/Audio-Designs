# NS-01 / R03-A • Isolated supply, Portugal value build

**C — nominal bench screen only. HOLD for hardware review.** This is a separate corrective experiment for [NS-01 R02](../Corrective-02-Shared/), not an integrated amplifier, a drop-in replacement or a USB accessory. No original or prior variant changed. No fabrication, energization or listening approval.

[KiCad 10 project](NS03.kicad_pro) · [Schematic PDF](checks/schematic.pdf) · [PCB](NS03.kicad_pcb) · [Copper](checks/cu.png) · [Pin map and BOM](checks/pins.csv) · [Simulation](simulation/screen.py)

![Assembly face and rear service panel](checks/silk.png)

## Sourcing decision • 22 December 2026

Prioritize singles over reel pricing and parts that can be reordered in Portugal. Listed stock is a snapshot, not reserved. Distributor pages may be cached; recheck exact suffix, delivery, checkout VAT and shipping. No purchase. Candidate prices below are for one prototype; combine small orders with other projects.

| Ref | Exact part / link | Listed stock | Each | Notes |
|---|---|---:|---:|---|
| U4 | [Aimtec AM2DS-0509DLPZ](https://www.tme.eu/pt/en/details/am2ds-0509dlpz/dc-dc-converters/aimtec/) | 17 | €2.19 | TME PT net, MOQ 1; modest stock, recheck before layout reuse. Not H30. |
| U5 | [ST L7805CV](https://www.tme.eu/pt/en/details/l7805cv/fixed-voltage-regulators/stmicroelectronics/) | 62,016 | €0.70 | TME PT net, 1 pc, vertical TO-220 |
| U6 | [ST L7905CV](https://www.tme.eu/pt/en/details/l7905cv/voltage-regulators-fixed/stmicroelectronics/) | 1,134 | €0.43 | TME PT net, 1 pc, vertical TO-220 |
| C1, C2, C4 | [Panasonic ECA-1HM4R7](https://www.digikey.pt/en/products/detail/panasonic-industry/ECA-1HM4R7/245036) | 2,349 | €0.21 | DigiKey PT, single, 4.7 µF 50 V |
| C3, C5 | [Panasonic ECA-1EM330](https://www.digikey.pt/en/products/detail/panasonic-industry/ECA-1EM330/245009) | 6,004 | €0.21 | DigiKey PT, single, 33 µF 25 V |
| J1, J2 | 2 and 3 positions cut from one straight 2.54 mm single-row header, or solder test leads | — | — | Verify pin or wire fit and strain relief. Not keyed. Use existing bench stock. |

**Three active parts €3.32 net** (€4.08 assuming 23% VAT). Five capacitors €1.05 at displayed prices. **€4.37 combined line-item estimate**, not delivered cost: DigiKey tax treatment unconfirmed, excludes headers, wiring, external loads, shipping, PCB and assembly. Do not incur a second shipping fee just for capacitors. Local equivalents: radial Al, Ø5 mm, 2 mm pitch, adequate voltage, ESR, ripple and tolerance, verify exact parts. Do not substitute MLCC blindly. DigiKey marked the 1 µF ECA-1HM010 obsolete; C2/C4 use the same 4.7 µF as C1 instead. See stability restrictions below.

[RECOM R05P209D](https://www.tme.eu/pt/en/details/r05p209d/dc-dc-converters/recom/) €14.11 net and [TPS7A3901DSCR](https://www.tme.eu/pt/en/details/tps7a3901dscr/ldo-adjustable-voltage-regulators/texas-instruments/) €4.54 net: both zero at TME. The €18.65 pair is not the selected build. These cheaper ST parts do **not** duplicate the low-noise/tracking LDO. [Murata MEJ2D0509SC](https://www.digikey.pt/en/products/detail/murata-power-solutions-inc/MEJ2D0509SC/3179564) (€9.03, 47 listed) is a redesign fallback only: do not fit to U4. Its [datasheet p.4](https://www.murata.com/-/media/webrenewal/products/power/datasheet/kdc_mej2.ashx) recommends at most 10 µF, below C3. No second source approved. Lifecycle of the selected TME parts not independently confirmed.

**Host watchlist:** [OPA1678IDR](https://www.digikey.pt/en/products/detail/texas-instruments/OPA1678IDR/7034940) out at DigiKey PT and TME; [LCSC C192421](https://www.lcsc.com/product-detail/C192421.html) listed 80 at US$0.9911 each, Portugal landed cost unverified. [ACJS-MHD985](https://www.digikey.pt/en/products/detail/amphenol-sine-systems-corp/ACJS-MHD985/10443364) 305 listed €4.10; [Molex 47590-0001](https://www.tme.eu/pt/en/details/mx-47590-0001/usb-ieee1394-connectors/molex/47590-0001/) 514 listed €0.70 net. SJ1-3533NG stock not verified. Do not treat the whole amplifier as sourced.

## What the fixture tests

Two layers, 49 × 34 mm, through-hole, no routing vias. J1.2 → U4.1 +5 V; J1.1 → U4.2 primary return. U4.4/5/6 = raw negative / isolated COM / raw positive. U5.1/2/3 = raw positive / COM / PLUS. U6.1/2/3 = COM / raw negative / MINUS. **Tabs differ electrically.** J2.1/2/3 = PLUS / COM / MINUS. No copper connection between returns, no cross-barrier capacitor, no USB connector or L1 filter. Functional isolation experiment only, not a safety barrier. External supply must be regulated and current-limited; no on-board reverse or overvoltage protection. The unkeyed J1 is deliberately not the host connector.

- [Aimtec R0 09/24/A pp.3–7](https://aimtec.com/site/Aimtec/files/Datasheet/HighResolution/AM2DS-LPZ.pdf): 4.5–5.5 V input, unregulated ±9 V, 11–111 mA per branch, 2 W total, 506 mA listed full-load input. Non-H30 dual pin map. Layout uses 1 mm nominal drill, verify finished holes, pin-1 marking and case fit. C2/C3 exceed the typical 1 µF application but are below the 560 µF per-output limit; unequal startup must be measured.
- [ST L78 DS0422 Rev 38 fig.2 and table 10](https://www.st.com/resource/en/datasheet/l78.pdf) and [L79 DS0428 Rev 24 fig.2, L7905C row p.6 and application circuit](https://www.st.com/resource/en/datasheet/l79.pdf): use 7 V and 8 V magnitude as input screening thresholds respectively, not dropout predictions. C3 33 µF at −20% gives 26.4 µF vs 22 µF minimum implied by ST’s aluminium guidance. C5 uses the same 33 µF rather than a marginal 10 µF nominal part. Verify ESR/stability and reverse protection before integration. Positive leads of C3 and C5 go to COM. Check power-down, one-rail loss, reverse bias and need for protection diodes before any fault testing.

## Results and limitations

[90 DC cases](simulation/corners.csv) · [Transient proxy](simulation/reservoir.csv) · Run `python simulation/screen.py` using standard Python. Calculations interpolate the p.6 “Others” tolerance envelope, adding 1.2%/1% line stress; this combination is a sensitivity test, not a guaranteed worst case. The separate p.4 voltage-accuracy entry is not assumed to be another independent error. Use actual measured raw rails. The dynamic model steps an equivalent load from 390 to 68 Ω and back with a first-order source impedance inferred from load slope and ±20% C2/C3. It does not simulate switching, loop response, ripple, cross-regulation, actual output voltage or startup. No measured results.

| Input at module | Calculated negative margin, 68 Ω per rail | Decision |
|---|---:|---|
| 4.50 V | −522 mV | Fails input screen |
| 4.75 V | +18 mV | Insufficient practical reserve |
| 5.00 V | +558 mV | Nominal test candidate only |

Largest calculated single-regulator loss at 5.00 V input in this sweep is 401 mW. R02-derived 32 Ω stereo estimate at 1 V RMS each: positive branch 48.7 mA average but 108.9 mA instantaneous demand for aligned peaks including assumed idle and regulator currents. At 2 V RMS, 197.3 mA peak. Neither 150 mA transient delivery nor generic USB operation is demonstrated. Do not infer the regulator current rating from an average. Reject host integration pending independent hardware tests, USB current allocation, isolation and noise checks. A low-dropout negative alternative or different converter is needed if measured headroom fails. No rating upgrade for R02.

### Bench review gates • not assembly approval

1. Independently verify polarity, pin fit, PCB shop limits and no unintended shorts. With power removed fit **two** equal external 1% 1 W loads, one from each output to COM. Start at 390 Ω each. Do not connect host, USB, headphones or tie tabs together. Never change loads live.
2. After review only: use a 5.00 V regulated bench source, initially 150 mA current limit for 390 Ω; stop on current limiting, missing rail, oscillation, excessive heating or reversed polarity. Confirm voltage at U4, not only the supply. Use isolated/differential instruments so probing does not join returns. Black DMM lead J2.2, voltage mode. Screen J2.1 and J2.3 for correct sign and 4.75–5.25 V magnitude, not an assurance of regulation.
3. After successful idle checks, separate runs with 120 Ω and 68 Ω pairs under reviewed limits, no more than 500 mA input for this test. Each resistor at 5.25 V and −1% dissipates at most 0.072 / 0.233 / 0.410 W for 390 / 120 / 68 Ω respectively. Keep loads off-board. Check startup, raw minima, output ripple at switching frequency and in band, rail decay and temperatures. No short testing. Require actual audio noise and transient measurements before approving a host revision.

**CAD:** KiCad 10.0.8 new standalone board. [ERC](checks/erc.json), [saved DRC](checks/saved.json), [refilled DRC](checks/refill.json): zero reported errors, warnings, unrouted or parity items. Stock KiCad libraries plus included NS03 tables; no added waivers. Visual review of schematic, both copper faces and mirrored rear silk. Not a manufacturing package.
