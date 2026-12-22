# LynxZ Desktop THT • 03 / Thermal bias and speaker disconnect

**B — nominal simulated audio at 8 Ω. Hardware and protection qualification: HOLD.**

[Editable KiCad](LynxZ-R03.kicad_sch) · [Schematic PDF](schematic.pdf) · [R02 comparison](../Corrective-02-Restored/) · [All field changes](changes.json) · [Simulation data](simulation/results/)

Corrective study of the original discrete stereo amplifier. The two signal paths, feedback, output devices and damping from R02 remain. This revision changes bias and adds a normally open disconnect outside feedback. It is not a drop-in PCB update. **Do not power the original or connect speakers.** No board, verified mechanical solution, manufacturer-approved BOM or physical measurements are supplied.

![Thermal sensitivity and speaker relay timing](simulation/results/study.png)

## Decisions and evidence

| Problem | Selected change | Verification and cost |
|---|---|---|
| Bias rises when the outputs heat faster than the sensors | Replace D2–D7 and the two 56 Ω settings with two fixed parallel VBE multipliers per channel. Q15/Q16 follow Q11/Q12; Q17/Q18 follow Q14/Q13. Each uses 1.74 kΩ collector–base and 680 Ω base–emitter. R22/R23 are repurposed; R34–R39 complete the dividers. | Warm R28 current 46.2 mA vs 62.0 mA with three tracking diodes, or 56.0 mA in the single-transistor trial. Same +40 °C output, +30 °C sensors, +12 °C drivers. No trim or wiper. Two sensors let one path still conduct if the other opens; they share nodes and are **not** independent safety channels. |
| Loud bass falsely disconnects speakers | U1 monitors each pre-contact output against a DC window. R40–R48 and C30/C31 provide level shifting and integration. Reject 22 µF filters and 22 µF timer; use 47 µF and 33 µF with negative sense clamp D11. | Rejected network dropped coil drive three times; selected circuit stayed on in the 20 V peak, 20 Hz burst test. Trade-off: slower DC action. Calculated thresholds −1.15 / +1.18 V at ideal 12 V. A smaller persistent offset can pass. |
| Startup, supply loss, one bad channel | J10 adds a **separate regulated 12 V auxiliary supply** sharing J8 return. U2 checks both main rails, delay and immediate fault inhibit. R49–R61, C32–C35, D8 and D11 implement sensing, timing, reset and bypass. | Nominal ideal thresholds +20.06 and −20.24 V. Check supply availability and brownout behavior before integration. No mains circuit. |
| Speaker exposure | Q19 switches the K1 coil, D9/D10 clamp its turn-off spike. K1 opens both speaker signal paths. J5/J6 now use SPKL/SPKR; feedback, damping and detection stay at OL/ORR. | Normally open, automatic recovery, **not latched**. A welded contact, stuck driver, broken sense wire or protection-supply malfunction is not covered. No internal overcurrent shutdown. |

### Bias margins

[Trial comparison](simulation/results/thermal.csv) · [Selected circuit and faults](simulation/results/bias.csv) · [Mismatch and rails](simulation/results/spread.csv)

R28 current is the current derived from the left upper 0.47 Ω emitter resistor. The other three branches are logged separately. Forced temperatures test sensitivity, not equilibrium or runaway.

| Condition | R28 current |
|---|---:|
| All at 27 °C | 35.6 mA |
| Outputs +40 °C, drivers +12 °C, sensors cold | 147.9 mA |
| Same, sensors follow 50% / 75% / 100% | 75.0 / 46.2 / 24.8 mA |
| Same 75% case, Q15 open proxy / R22 open | 83.4 / 104.1 mA |
| Same, R34 open / Q15 C–E short proxy | 0.25 / 0.24 mA — underbiased, not normal operation |
| Nominal temperature, opposing 0.1% divider errors | 34.4–36.9 mA |
| Opposing 5% errors | 3.9–126.2 mA — reject |

Use matched low-drift 0.1% through-hole resistors as a design constraint, not a guarantee. A separate ±21.6–26.4 V and artificial BJT-area sweep reached 119.1 mA with one sensor open. Small area is an approximation to lost transistor action, not every possible broken lead. At +60 °C output rise and +18 °C driver rise with detached sensors, 216 mA is possible in the model. **A speaker relay does not protect the transistors against that failure.** Require defined insulated sensor retention and a separately verified thermal shutdown of amplifier power. Check both channels, cold/hot restarts, load cycling, tab isolation, safe operating area and heatsink temperatures independently.

### Protection timing

[Combined circuit](simulation/combined.cir) · [Power sequences](simulation/results/system.csv) · [Live faults](simulation/results/live.csv) · [Coil tests](simulation/results/guard.csv) · [Sensitivity](simulation/results/margin.csv)

| Test | Result in model |
|---|---|
| 20 ms power ramps; both channels initially disconnected | ~10.77 V peak before contact, ~2.48 mV peak at load through startup. Contact closes at 3.805 s. Unloaded startup differs from R02’s permanently loaded test. |
| Normal 20 ms rail collapse | Contacts open ~8.45 ms after ramp begins. Peak at left dummy load ~3.53 mV. |
| Negative rail alone falls in 100 µs | **0.340 V** reaches load before opening; not click-free in every case. |
| ±24 V substituted at the left output while connected | Contact model opens after 26.85 / 26.24 ms. **1.91 / 1.87 J** still reach the 8 Ω resistor. Actual speaker survival unknown. |
| +2 V DC step | ~386 ms until coil current falls below 3.3 mA, not contact opening time. |
| Fault already present at boot | Coil stays off for tested +5 V and +24 V cases. |
| Timing/filter capacitance and selected comparator corners | Approx. 3.35–4.55 s to 20 mA. An interrupted fault can automatically reconnect; no lockout. |

Coil thresholds are not mechanical guarantees. The integrated model uses a 360 Ω, assumed 1 H coil and a first-order 5 ms travel proxy with hysteresis; contacts 30 mΩ closed, 1 GΩ open. Q19 uses a 5 Ω switch, not a transistor macro-model. Comparator outputs are idealized 45 Ω sinks with tiny numerical hysteresis. D9/D10 use a generic diode and 18 V clamp. No bounce, arcing, contact erosion, input common-mode failure, leakage distribution, comparator power sequencing or wiring inductance is validated. The combined test substitutes a DC fault ahead of K1, not a transistor destruction model. Validate fast rail loss and DC interruption into a noninductive dummy load with a qualified reviewer before considering speakers.

### Audio check after the contacts

[THD](simulation/results/thd.csv) · [Gain and noise](simulation/results/ac.csv) · [Estimated loop margin](simulation/results/loop.csv)

| 8 Ω per channel, ±24 V | Nominal | Warm as defined above |
|---|---:|---:|
| 1 kHz THD near 1 W | 0.00381% | 0.00396% |
| 1 kHz THD near 20 W | 0.01653% | 0.01655% |
| 10 kHz THD near 20 W | 0.0493% | 0.0560% |
| 10 kHz THD near 1 W | 0.0665% | 0.0650% |
| 20 Hz–20 kHz relative to 1 kHz | −0.078 to +0.003 dB | −0.078 to +0.006 dB |
| Unweighted SNR re 1 W | 99.71 dB | 99.71 dB |

A small 1 kHz THD penalty versus R02 is accepted for bias tolerance. The 0.05% target at 1 W is **not** met if extended to 10 kHz. The nominal B screen is 1 kHz THD below 0.05% at 1 W and 0.1% near 20 W, ±0.5 dB response, SNR above 90 dB, offset within ±30 mV and estimated phase margin above 60°. Nominal offset ≈2.36 mV. Worst sampled left loop margin 66.2° (contact open; 10 nF on the amplifier side, +3 pF at C22). This is series feedback injection with bootstrap intact, not a multiloop proof. No 4 Ω rating. Grade A requires verified thermal, mechanical and stability margins.

Both channels driven in phase, full volume, 100 Ω sources; final six of 24 cycles, interpolated 32768 samples, periodic Hann FFT, harmonics 2–10. Halving the time step to 0.25 µs at 20 W / 1 kHz reproduced the result. Short sine simulations do not establish continuous output. The audio deck uses closed contacts and an equivalent detector load; noise excludes auxiliary supply noise and relay pickup. The complete switch model is used separately for startup, rail loss, live bass, tone and fault tests.

## KiCad and reproduction

KiCad 10.0.8, legacy schematic format 20211123, independent candidate. **0 ERC errors, 45 warnings** (37 library mismatches and 8 symbol issues, [full ERC](erc.json)). [299 exported pins](pins.json) across 126 references and 64 nets matched the prepared connectivity map. Pot wipers collapse at full volume, the series feedback test source is shorted in the drawing, and simulator-only instruments and mechanical equivalents are omitted. J10, K1, Q19 and U1/U2 are explicit interfaces; **K1 and Q19 use functional names, not package numbers**. No footprint assignments or PCB parity/DRC claimed. Fontconfig warning during export; PDF and schematic preview checked. Keep high-current contact paths outside the small-signal return; do not shrink heatsink or terminal clearances for compactness.

References: [TI LM339, Rev. Z, Table 5-1, N package](https://www.ti.com/lit/ds/symlink/lm339.pdf), [Omron G2RL-2A 12 VDC, ratings and characteristics](https://www.omron.com/ecb/products/pdf/en-g2rl.pdf), [Vishay 2N7000 family, doc 70226](https://www.vishay.com/docs/70226/70226.pdf), [onsemi TIP35C/36C](https://www.onsemi.com/pdf/datasheet/tip35a-d.pdf). These are candidate references, not verified procurement or land patterns. Confirm DC interruption under the real inductive load, driver SOA, clamp pulse energy and unpowered comparator inputs. A relay’s resistive rating cannot establish speaker fault protection.

Use [R02 model preparation](../Corrective-02-Restored/#reproduction-and-limits) including BC546BP/BC556AP proxies, ngspice 46, 64-bit Python with NumPy 2.1.3 and Matplotlib 3.10.0. Vendor cards omitted. From `simulation/` in Bash:

```bash
python prep_models.py MODEL_DIR
python combine.py
for test in therm spread validate guard margin system_test live plot; do
  python "$test.py" NGSPICE_LIBRARY MODEL_DIR/desktop.inc || exit 1
done
```

`therm.py` uses `r02.cir` for rejected bias trials; `rejected.cir` is the failed filter trial only. `stereo.cir`, `guard.cir` and their merged `combined.cir` are the selected models. The Python runners inject the analysis commands and parameters. The local shared library warned of missing spinit; models and options were explicit. Review outputs under [results](simulation/results/). No fabrication, power-up or safety release.
