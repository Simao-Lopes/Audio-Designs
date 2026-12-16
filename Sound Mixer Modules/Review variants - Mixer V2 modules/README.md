# Mixer V2 modules — second review batch

Native review variants (open in KiCad 10), not fabrication releases:

| Board | Change log | Before/after |
|---|---|---|
| #33 Dummy Hat | [Changes](33%20Dummy%20Hat/Changes.md) | [Image](33%20Dummy%20Hat/images/before-after.png) |
| #40 TL084 RIAA Module | [Changes](40%20RIAA%20MODULE/Changes.md) | [Image](40%20RIAA%20MODULE/images/before-after.png) |
| #46 Testing Hat | [Changes](46%20Testing%20Hat/Changes.md) | [Image](46%20Testing%20Hat/images/before-after.png) |

See the [Headphone Module power hold](Headphone%20Module%20-%20POWER%20HOLD.md) before powering an original #35 board. The Pacific #39 uses different power pins and is not a substitute for #40. No hardware testing was performed.

## Passive interface test order

1. With power off, trace the actual mating connector contacts. Each CAD logical position on the connector represents two physical pads. Do not assign wires using a generic 24-pin connector numbering chart. The backplane uses separate power, input and output headers and requires a separately verified harness.
2. Test the Dummy Hat in isolation: only positions 7–10, 8–11 and 9–12 are linked; no rail pins should connect to any loop. Use it as a continuity fixture, not between two active sources. Test the Testing Hat separately; verify J1.1 positive, .2 negative and .3 power return (via J11/J10/J9), and `.4–.6` left undriven for #40/#44. Verify left/right and return mapping on the RCA contacts. Do not assume the input and output return test paths can be tied together inside unrelated equipment.
3. Start with one module and a known low-voltage, current-limited split supply after verifying the actual voltage range. Check rails, idle current and output DC; then inject a low-level signal at the appropriate input and verify the corresponding output. Do not use the headphone module as a load for this check. Use the project logs for module-specific bench gates.
