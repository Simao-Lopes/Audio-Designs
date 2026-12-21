# Lynx AMP · full-size #61 | Corrective revision 01

**Maintenance of the original design, not a new amplifier.** Original authorship and source files remain unchanged. Review this folder separately; older Gerbers, XML and BOM do **not** describe this revision.

**C → B for nominal audio only · HOLD: 8 PCB errors.** This is an electrical and annotation correction, not a fabrication package. The simulated population is **Q8/Q9 only**. Never populate both alternatives. Q10/Q11 remain drawn and routed as in the original; no automatic BOM filtering is implied. TO-3 performance is **unrated**.

[Schematic](checks/corrective.pdf) · [Editable project](Lynx%20AMP.kicad_pro) · [KiCad checks](checks/) · [Raw simulation](simulation/results.csv)

![Full-size Lynx AMP comparison](simulation/comparison.png)

## First check: power and assembly

**J3.1 is −VDC, J4.1 is +VDC.** The original value fields contradicted the copper and the existing V−/V+ board legends. Corrected both schematic and PCB fields; no rail was rerouted. With power disconnected confirm continuity J3→Q9.2/Q7.1/R13.2 and J4→Q8.2/Q6.1/R14.1, verify ground and check for rail shorts. Do not connect a supply using the legacy parts list.

| Location | Correction | Verification / open issue |
|---|---|---|
| C1 / C5 | 10 nF each → 150 / 100 nF, nonpolar symbols | Full-range response below. The legacy multi-pitch radial land patterns and polarity artwork remain; select actual through-hole film bodies and correct the markings before layout release. Do not use the Mini’s 2.5 mm parts by assumption. |
| R2 / R9 | 56 → 43 kΩ; range → 3.3 kΩ | Lower nominal offset at lower input impedance; R9 fixed at the comparison value. |
| RV2 | 1 kΩ → 100 Ω | Maximum modeled cold R16 current 328 → 82 mA. Not fail-safe; no trim recommendation. |
| R3–R15 | Replace `R_US` placeholders with schematic values, including R9 above | [All PCB field changes](checks/board-values.json). R13–R15 footprint mismatch remains. |
| Power inputs and notes | Declare external power on ±VDC and GND with flags; update component note and mark TO-3 choice | Flags do not validate the PSU. Retain B-grade small-signal devices per original note. |
| J1–J7, Q10/Q11 | Close seven broken spade outlines and two TO-3 courtyard outlines at existing adjacent endpoints | Malformed markers 22 → 0. Two genuine alternative-package overlaps now visible, not waived. |
| Anonymous nets | Rename 21 board nets after matching every schematic pin to the corresponding copper group | [Mapping](checks/mapping.json); no electrical split or merge. TP1 and unnumbered TP2 are board-only on Q10.1/Q11.1 base nets. |

## KiCad 10.0.8 · no source-format migration

| Check | Original | Corrective |
|---|---:|---:|
| ERC errors / warnings | 3 / 224 | 0 / 230 |
| Refilled DRC errors / warnings | 28 / 46 | 8 / 46 |
| Unconnected | 0 | 0 |
| Parity warnings | 116 | 28 |

Legacy schematic 20211123, PCB 20211014. Same 30 schematic pin groups. Compared pad count (133 including alternate/mechanical pads), positions, sizes, drills, attributes and net codes; 217 tracks with identical endpoints, widths, layers and net codes, no routing vias. Outline unchanged at 197.995 × 44.305 mm. No exclusions or rules changed. Extra ERC warnings are three off-grid markers and three symbol mismatches after adding flags. Custom spade library not supplied; embedded board geometry retained. CLI reported missing fontconfig defaults, but drawings exported.

![Before left, after right; front and rear from front, schematic below](checks/review-final.png)

**Outstanding layout decisions:** R15 overlaps Q6, Q7 and TP2; mounting keepouts overlap C1, C4 and R1; Q8/Q10 and Q9/Q11 share space. Verify chassis hole/washer and device envelopes, separate the output populations into distinct physical variants before manufacture and recheck all clearances. Resolve R13/R14/R15 vertical versus horizontal packages, Q11 whitespace, mounting references, test-point numbering and library/field warnings. Clear R15/Q7 and Q9/Q11 silk. Do not move heatsink or mounting holes just to remove markers.

## Simulation · illustrative ±18 V, 8 Ω, 27 °C, 100 Ω source

These are comparison assumptions, not confirmed full-size ratings. The TO-264 circuit matches the Mini electrically after removing the unpopulated TO-3 option: both XML pin sets were compared before and after correction. The passive values also match (excluding original C5 voltage suffix and corrected rail labels). Thus similar modeled audio results are expected; they cannot establish equal PCB behavior.

| Metric | Legacy | Corrective |
|---|---:|---:|
| 1 kHz gain | 27.87 dB | 28.00 dB |
| 20 Hz / 38 Hz relative to 1 kHz | −11.28 / +5.82 dB | −0.21 / −0.17 dB |
| DC offset | +42.27 mV | +2.02 mV |
| THD at 1 kHz, ≈1 W | 0.00673% | 0.00630% |
| THD at 1 kHz, ≈10 W | 0.01273% | 0.01216% |
| THD at 1 kHz, ≈14 W | 0.07793% | 0.04933% |
| R16 idle current, Q8/Q9 only +40 °C | 129.1 mA | 126.6 mA |

**Rubric:** C amplifies but misses a nominal screen. B meets nominal ±0.5 dB audio response, ±20 mV offset, <0.01% at 1 W and <0.05% at 10 W. A additionally needs verified thermal and stability margins. No continuous power claim. The hot-output test versus 47.6 mA nominal remains unacceptable as evidence of thermal tracking. The [Mini stability tests](../../Lynx%20amp%20Mini/Review%20variant%20-%20compact/Corrective-01/README.md) flag a shared capacitive-load risk, not a measurement of this board.

### Reproduce

From `simulation/`, use the [shared local model preparation instructions](../../Lynx%20amp%20Mini/Review%20variant%20-%20compact/simulation/README.md) and run `python compare.py LIBRARY CARDS` with the ngspice 46 shared library and local model file. [Deck](simulation/lynx.cir) uses effective RV2=80 Ω for both nominal cases; [runner](simulation/compare.py) applies the corrective overrides. THD uses harmonics 2–10, 18 cycles from 81 ms, Hann window, 1 µs grid. Halving the max solver step at 10 W reproduced the reported THD. Missing spinit warning; built-in models only. onsemi MJL21193/94 cards, Qucs BC546BP/BC556AP proxies (not a verified B-grade pair), Nexperia 1N4148 instead of 1N4149 for simulation only. No parasitics, thermal coupling, speaker model or physical measurements.

Before power require qualified independent [output SOA](https://www.onsemi.com/pdf/datasheet/mjl21193-d.pdf), insulation, heatsink, driver and fault-energy review. After resolving layout errors, verify current-limited idle operation without speakers, offset, emitter drops, hot drift and oscillation; stop on abnormal current or drift. Validate protection and reactive loads before connecting speakers.
