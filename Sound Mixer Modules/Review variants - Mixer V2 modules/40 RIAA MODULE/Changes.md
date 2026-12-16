# #40 RIAA MODULE — TL084 split-rail phono card

Use `candidate/RIAA MODULE.kicad_pro` in KiCad 10. Review candidate only. Originals, project rules and exclusions are unchanged; the candidate PCB uses KiCad 10 format and the schematic retains the legacy format.

| Finding | Correction / disposition |
|---|---|
| ERC found externally supplied V+, V− and GND undriven. | Added three power flags to the existing external rails/return and documented the J1 mapping. No electrical shorts or new wires were introduced. |
| The DIP footprint was annotated `TL084` on the board but the schematic used `U1`; parity treated the part as missing and extra. | Changed the board reference to U1 and reconciled board net identifiers to the exported schematic using pad membership. The package, both channel circuits, routing, pad/drill positions and outline are unchanged. |
| Schematic names for U1 and D1 footprints disagreed with the embedded board lands. | Matched schematic footprint selections to the existing board: `Package_DIP:DIP-14_W7.62mm` for U1, `Diode_SMD:D_1206_3216Metric` for D1. No footprint geometry changed; confirm the chosen socket and LED MPN against those lands before ordering. |
| Bypass, grounding and equalization need performance validation, not a speculative reroute. | Retained C7/C8 (0.1 µF per rail) and the equalization network. [TI TL08xx Rev. O](https://www.ti.com/lit/gpn/TL084) is the baseline; U1.4 and U1.11 are positive and negative rails respectively. Verify actual TL084 grade and actual rail swing, headroom and socket placement. |

**KiCad 10.0.8:** DRC **0 errors / 56 warnings → 0 / 56**, no unconnected items. ERC **3 errors / 138 warnings → 0 / 144**. Parity **23 → 1**; remaining item is the U1 datasheet text field. Native reports and marker register include legacy library, silk and schematic annotation warnings. Exported net memberships of all existing electrical pins are unchanged. No hardware testing or equalization measurements performed.

**Interface and bench gate:** J1 1/2 = supply +/−; 3/9/12 = GND; 7/8 = L/R input; 10/11 = L/R output; 4–6 unused. Verify actual mated connector and rail voltage before power. This matches the #44 electrical numbering but does not establish a physical drop-in assembly. The Pacific #39 has a different power-pin arrangement and was not edited. Measure DC output, input loading, 1 kHz gain, RIAA response relative to 1 kHz, overload and both-channel hum/noise using a suitable cartridge emulator and documented test conditions.
