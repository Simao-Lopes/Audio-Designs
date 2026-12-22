# LynxZ desktop THT · R04 | Protection and shutdown

**Corrective study of the original stereo amplifier, not a replacement design.** Keep the original and R01–R03 as history. **Do not use the legacy PCB.** This is a through-hole schematic proposal only; no PCB, fabrication data or energization approval.

**Rating: B for simulated audio; C overall — HOLD.** B means near target stereo power and useful stability margin but >0.1% simulated distortion in the low-power 10 kHz test. C means the model works under nominal conditions but safety-critical faults and physical implementation remain unqualified. Not a listening score.

[Editable schematic](LynxZ-R04.kicad_sch) · [PDF](schematic.pdf) · [ERC](erc.json) · [Pin map](pins.json) · [Raw results](simulation/results/)

![Simulation results](simulation/results/review.png)

## What changed from R03

| Problem | Correction | Evidence and limits |
|---|---|---|
| Excessive drive into a short | Q20–23, D12–15, R62–73 sense each 0.47 Ω drop and rail headroom. 100 Ω / 82 Ω / 2.7 kΩ networks divert base drive. | [36 short cases](simulation/results/fault.csv), left channel. Not a sustained shutdown mechanism. |
| Voltage amplifier overload | Q5/Q6 gain 47 Ω emitter resistors R74/75 and Q26/27 clamps. R7/8 change from 1.5 kΩ to 2 kΩ to recover DC centering. | Q5 peak 15.68 mA; nominal output offset about +0.45 mV for matched models. Check gain spread, heat and offset with real parts. |
| Q7–10 collector spikes | R76–79 add 270 Ω in series with each collector. Rejected 150 Ω trial exceeded 100 mA. | Final Q7/Q8 peaks 88.87/88.84 mA. Pulse-rated resistors required; current alone does not establish safe dissipation. |
| Disconnecting the speaker alone leaves a hot amplifier powered | J11 series external NC thermal/stop chain supplies **both** K1 and K2. K2 contact 23–24 commands J13 isolated low-voltage supply enable; open must disable both rails. Contact 13–14 and Q24 hold only with OK. D16 clamps the coil. | [Integrated run](simulation/results/full.csv): after the thermal chain opened at 5 s, neither relay re-engaged when it closed at 6 s. Also exercised early opening, no START and absent negative rail. |
| Held START could restart after cooling | J12, Q25, R80–84, nonpolar C36 and D17–18 form an edge pulse with thermal discharge. | [Separate fixture](simulation/results/lock.csv) includes early and late held-button trips. Not a safety-rated latch. A held key during AUX restoration, brief interruptions, welded contacts and Q25 shorts need independent protection. |
| Abstract coil and switch pins | K1/K2 G2RL-2A A1/A2 coils, 13–14 and 23–24 NO pairs. Q19/24/25 use 2N7000 1=S, 2=G, 3=D. J10 adds AUX return. | KiCad 10.0.8: 169 references, 87 nets, 398 pin assignments compared with expected map, 0 ERC violations. Local symbol library freezes the definitions; not an independent pinout or package proof. No added exclusions. |

## Audio and protection results — simulation, not measurements

External ±24 V and independent regulated +12 V AUX with common return. Stereo 8 Ω resistors, full volume, 100 Ω sources, 30 mΩ contact model. Nominal 27 °C. Both channels driven for tones. [THD](simulation/results/thd.csv) uses the last six cycles of 24, Hann window and harmonics 2–10, not THD+N.

| Test | Result |
|---|---:|
| 1 kHz, nominal 20 W per channel | 19.993 W each; 0.01702% THD |
| 1 kHz, 1 W | 0.00645% THD |
| 10 kHz, 20 W / 1 W targets | 0.0828% / 0.1150% THD |
| 20 Hz–20 kHz relative to 1 kHz | −0.0803 to +0.0046 dB |
| Integrated model noise / SNR at 1 W | 31.77 µV RMS / 98.99 dB |
| Lowest sampled loop margin | 67.0° near 501 kHz; closed contact, 10 nF |

[AC](simulation/results/ac.csv) · [Loop injection](simulation/results/loop.csv) · [Bias and faults](simulation/results/bias.csv). The warm case imposes +40 °C at outputs, +30 °C at trackers and +12 °C at drivers, not a thermal feedback solution. At this point R28 current rose from 48.26 to 105.33 mA with R22 open. Do not rely on matched models for production bias.

[Supply sequences](simulation/results/system.csv) and [live tests](simulation/results/live.csv) exercise K1 separately with SAFE tied to AUX. Abrupt negative-rail loss still reaches 195 mV at the load. Substituting ±24 V DC at the contact and detector gave 26.24–26.85 ms release and up to 1.914 J in 8 Ω. **Not guaranteed speaker protection.** The integrated deck uses a 3 s START, AUX already on, a 5 ms supply filter and ideal controlled rails. START temporarily bypasses OK for K2, not K1. A failed rail can therefore leave the other powered during startup. The independent supply must enforce tracking, overcurrent cutoff and latched fault shutdown even if J13 sticks closed. No mains switching on this circuit.

## Remaining release blockers, in order

1. **Sustained short and hot safe operating area.** 4 ms transients at 0/27/65 °C, ±21.6/24/26.4 V, 10 mΩ at speaker, sine, signed steps and live insertion. Q11 reached 2.952 A and 68.94 W peak; Q12 reached 39.71 W mean during a negative step after the edge. A short can keep output voltage near zero, so the DC window may never trip. Require an independent time-limited overload latch and prove cutoff including energy in C3–8 against hot SOA. Do not extrapolate these traces to a continuous short. Initial convergence failures: final fault runner uses Gear, reltol 0.0003, 0.2 pF node shunts and direct feedback instead of the zero-volt injection branch. It checks transient completion. Peak sensitivity to parasitics still needs validation.
2. **Cooling and insulation.** [24 operating points](simulation/results/heat.csv): at ±26.4 V worst sampled heating occurred near 15.18 W/channel. Calculated sink 56.76 °C and junction 69.36 °C assuming 40 °C local ambient, shared 0.5 °C/W sink and 1.5 °C/W junction-to-sink per device. Uses average collector dissipation only; excludes adjacent heat and mounting gradients. Verify isolated live collector tabs, Q15–18 attachment, driver temperature and two independent 70 °C NC sensors near the hottest positions. Check tolerance, lag, loss of contact and cooldown. No physical thermal measurements.
3. **Interruption.** Verify actual coil suppression, gate thresholds, contact bounce, weld and DC break with reactive loads. The relay's resistive rating does not qualify speaker interruption. Confirm K2 minimum load against the actual enable interface. Comparator, FET, contact, diode and travel models are proxies. No verified external supply or mechanical assembly is supplied.
4. **PCB still required.** Select exact THT parts and confirm lead order, pulse curves and dimensions first. Keep Q11–14 along the sink edge, Kelvin-route R28–31 to the limiters without shared load copper, keep C18/19 and C22/23 at their gain stages, separate input/feedback returns from relay and speaker currents. Keep high-current loops short without unnecessary vias. Verify net parity, DRC, thermal clearances and measured stability before shrinking the board. No DRC or prototype claims. Qualified independent review required before power testing.

## Reproduction

Use [R03's model preparation](../Corrective-03-Thermal-Guard/simulation/prep_models.py) and its model sourcing notes. External cards not redistributed. Tested with shared ngspice 46, NumPy 2.1.3 and Matplotlib 3.10.0; desktop.inc SHA-256 `2a48399a348903012cd02447e6a08bc951634a4467b903d4d9600a56a3381e6f`. Missing spinit and Fontconfig warnings occurred; check local plots. Run in `simulation/` with absolute paths:

```bash
for test in validate fault system_test live lock full heat; do
  python "$test.py" "$NGSPICE_LIBRARY" "$MODEL_DIR/desktop.inc" || exit 1
done
python report.py
```

`stereo.cir` is the audio equivalent, `combined.cir` includes the K1 guard, `lock.cir` isolates K2 and `interlocked.cir` connects both. Runners inject analyses and fixtures. Raw CSVs and charts are model outputs only.

### References

[onsemi TIP35C/TIP36C, Fig. 6 and package](https://www.onsemi.com/pdf/datasheet/tip35a-d.pdf) · [BC546](https://www.onsemi.com/pdf/datasheet/bc546-d.pdf) · [BC556](https://www.onsemi.com/pdf/datasheet/bc556b-d.pdf) · [TI LM339](https://www.ti.com/lit/ds/symlink/lm339.pdf) · [Vishay 2N7000](https://www.vishay.com/docs/70226/70226.pdf) · [Omron G2RL, bottom view](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g2rl.pdf) · [Sensata 6700 series](https://sensata.com/sites/default/files/a/sensata-6700-series-subminiature-bimetal-disc-thermostats-datasheet.pdf). Local symbol snapshot includes modified legacy [KiCad library symbols](https://www.kicad.org/libraries/license/) and review-specific blocks; retain applicable CC BY-SA terms and KiCad exception.
