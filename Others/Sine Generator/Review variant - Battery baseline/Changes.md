# #10 Battery Sine Generator — review candidate

Use `candidate/Sine Generator.kicad_pro` in KiCad 10. The legacy checkout, both USB variants and the mains-powered variant are unchanged. This is a review candidate for the battery baseline, not a calibrated source or manufacturing release.

| Original issue | Correction and verification |
|---|---|
| U1B (LM358 pins 5/6/7) was absent from the schematic and left floating on the PCB. | Added U1B as a DC-biased follower: pins 6/7 tied, and pin 5 at the midpoint of R9/R10 (47 kΩ each, 0805, on B.Cu) between the **actual U1.8 supply after RV1** and ground. The added branch is about 95.74 µA and its ideal midpoint is 4.50 V **if 9 V is measured across the divider**, not merely because the battery says 9 V. This follows the unused-amplifier approach of [TI SLOA277B §7](https://ti.com/lit/pdf/sloa277). Measure the bias and output on first power-up. |
| ERC did not recognize the switched external supply and ground. | Added flags to the existing power/return nets, applying a name to the existing supply node, `/OSC_VSUP`. No change to switch, potentiometer or oscillator power topology. Confirm voltage at U1.8 versus U1.4 before signals; do not assume every setting of RV1 keeps the [exact LM358 variant](https://www.ti.com/lit/ds/symlink/lm358.pdf) within its recommended operating conditions. |
| Three mechanical courtyard overlaps: J3 with J1/J2, and J1 with R7. | Moved J3 and its connected trace endings **+0.40 mm in KiCad Y** (97.235, 111.839894 → 97.235, 112.239894). Extended only the main board's lower edge 0.40 mm (Y 119.18 → 119.58) to retain copper-to-edge spacing at the mounting lands. The daughterboard outline and both mating J1/J2 header positions stayed fixed. Moved R7 from (99.9975, 92.86), 180° to (99.40, 94.90), 90° on F.Cu and reconnected both nets without changing its value. This clears KiCad courtyards, **not** the enclosure: check the BNC barrel/cutout and board guides with the intended part. The [TE 1478035-family product drawing](https://www.te.com/en/product-1-1478035-0.html) is a reference for the saved footprint; confirm the actual orderable BNC variant and mating dimensions. |
| PCB refs `Power`, `10K`, and `22K` obscured assembly notes and parity. | Reannotated `SW1`, `RV1`, and `R6`, preserving their pins and physical locations. Reconciled the other net labels by pad membership. Exported baseline/candidate net comparisons confirm no changed connectivity among the original active pins. |

## KiCad 10.0.8 results

| Check | Original | Candidate |
|---|---:|---:|
| DRC, errors / warnings | 3 / 59 | 0 / 57 |
| Unconnected items | 0 | 0 |
| ERC, errors / warnings | 2 / 116 | 0 / 119 |
| Schematic–PCB parity | 43 | 3 |

Remaining parity findings are datasheet-field text differences at U1/D1/D2. Legacy footprint/library and silk warnings remain; review the native marker register before manufacturing. C1/C3/C4/C5 are capacitor symbols on resistor-named 0805 lands in the legacy design: retain the capacitor values and check the exact capacitor part's terminal geometry before changing the library entry or ordering parts. The candidate PCB was saved in KiCad 10 format. The schematic format and original project rules/exclusions are unchanged.

## Bench acceptance before adopting as a reference

1. With power off, verify battery polarity, enclosure fit, BNC centre/shell, and J1-to-J2 **actual mated contact order**. J1 logical nets: 1=output, 2=R3/R7 junction, 3=GND, 4=U1A inverting feedback. J2 logical pins go to C5.2, C4.2/C1.2, daughterboard return, and C3.1 respectively. Check the mating connector drawing/continuity rather than assuming physical orientation from symbols. These are two outlines for separate pieces; review the separation and assembly before any CAM export.
2. Start on a current-limited battery-equivalent supply. Verify U1 supply, U1.5 midpoint and U1.7 proximity to U1.5. At J3 use a **high-impedance** input first; a 50 Ω BNC body does not imply the LM358 can drive a 50 Ω termination. Check DC output bias before connecting a receiving instrument or circuit; this output has no added DC-blocking capacitor.
3. For each intended range and representative battery voltage, record frequency, settled amplitude, DC offset, THD or THD+N (specify bandwidth and load), and startup/restart behaviour. Use the same probe/load to compare a USB candidate later. No simulation or hardware measurements were performed on these revised files.
