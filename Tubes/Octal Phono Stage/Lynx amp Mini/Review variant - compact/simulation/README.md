# Lynx Mini · #63 | Through-hole amplifier

**Historical first trial.** See [Corrective revision 01](../Corrective-01/README.md) for the actual KiCad values, extended simulation, Grade B device requirement and classification. The 470 nF trial was not adopted.

**Classification: C — revise before prototyping** · **Trial: B — promising, bias unresolved**

The [KiCad candidate](../candidate/) amplifies a 1 kHz sine in simulation, but its low-frequency response is not flat. For a full-range amplifier, advance the four-value trial to design review, **not fabrication**. If the bass contour was deliberate speaker equalization, assess it with the intended speaker before changing it.

![Gain versus frequency and bias versus resistance](comparison.png)

## What changed in the simulation

| Test | As drawn | Trial |
|---|---:|---:|
| Gain at 1 kHz | 27.87 dB | 28.00 dB |
| 20 Hz relative to 1 kHz | −11.28 dB | −0.37 dB |
| 38 Hz relative to 1 kHz | +5.82 dB | −0.11 dB |
| Output DC, nominal | +42.27 mV | +2.02 mV |
| THD at 1 kHz, ≈1 W | 0.00673% | 0.00630% |
| THD at 1 kHz, ≈5 W | 0.00950% | 0.00897% |
| R16 idle current, 27 °C | 50.2 mA | 47.6 mA |
| R16 idle current, only Q8/Q9 at 67 °C | 129.1 mA | 126.6 mA |

**Trial only:** C1 input and C5 feedback 10 nF → 470 nF each; C2 feedback return 10 µF → 47 µF; R2 input bias 56 kΩ → 43 kΩ. The first three retune the coupled input and feedback response. R2 reduces the nominal base-current offset at the cost of lower input impedance. The small THD difference is not evidence of audible improvement. No parts added. No board, schematic or BOM change: verify through-hole capacitor size, voltage, C2 polarity during transients and clearance to R13 before adopting. See [layout record](../Changes.md).

## Decision and next checks

Grades are engineering screens, not listening scores. **A** requires passing the nominal screens and validated bias, load stability and thermal margins. **B** passes nominal screens but has outstanding validation. **C** amplifies but misses a nominal screen. **D** fails to amplify under test. **Unrated** means insufficient simulation. Review targets, not manufacturer specifications: ±0.5 dB from 20 Hz to 20 kHz relative to 1 kHz, offset within ±20 mV, THD below 0.05% at both tone levels. The as-drawn circuit misses response and offset. The trial passes nominally only.

1. **Bias is the blocker.** D3–D6 and RV2 set the drive spread. Heating just Q8/Q9 more than doubles R16 current; heating everything together to 60 °C leaves the trial near 47.5 mA. These imposed temperatures do not predict thermal runaway. Changing all proxy diode areas to 0.5× and 2× moves trial R16 current to 141.6 and 7.4 mA respectively. This is sensitivity, not a tolerance distribution. Verify actual 1N4149 curves, transistor grades, thermal tracking, a restricted safe adjustment range and wiper faults. Do not copy the simulated trim to hardware.
2. Confirm rails, intended output, speaker impedance, heatsink and insulation. Check [onsemi MJL21193/94 SOA](https://www.onsemi.com/pdf/datasheet/mjl21193-d.pdf), driver dissipation and supply fault energy with a qualified independent reviewer before power. Run mismatch, startup, clipping, reactive-load and loop-stability tests before committing the trial. No guarantee of 4 Ω operation: only DC was checked there.
3. After independent clearance, use current-limited supplies without a speaker. Stop on abnormal DC, rising idle current or oscillation. Check hot bias and distortion into a rated dummy load. No hardware, noise, THD+N, PCB parasitic or self-heating measurements are represented here.

## Reproduction · ngspice 46

[Deck](lynx.cir) from KiCad XML at candidate `0b8fe6c`, with C/B/E ordered by pin function. Ideal ±18 V, 8 Ω, 27 °C, 100 Ω source, RV1 full, R9 assumed 3.3 kΩ, RV2 effective 80 Ω chosen for comparison only. [DC scenarios](bias.csv) vary one condition at a time except the paired trim/temperature sweeps. [AC data](response.csv): 1 Hz–10 MHz, 200 points/decade, interpolate band edges. [Tone results](tones.csv): adjust drive by AC gain for matched output, 100 ms run, Hann-windowed FFT over 18 cycles from 81 ms resampled at 1 MHz, RMS sum of harmonics 2–10 relative to fundamental. Halving the 1 µs maximum step at 1 W reproduced the displayed THD. Not a clipping-power test.

Use a separate local model directory. Vendor cards are not redistributed. Obtain the plain text files with these names:

- onsemi [mjl21193.lib](https://www.onsemi.com/download/models/lib/mjl21193.lib) and [mjl21194.lib](https://www.onsemi.com/download/models/lib/mjl21194.lib), Q9 and Q8.
- Nexperia [1N4148.prm](https://assets.nexperia.com/documents/spice-model/1N4148.prm): diode model card only, **proxy** for D1–D6, not the physical BOM. Auxiliary reverse resistor omitted.
- Qucs [Transistors.lib](https://raw.githubusercontent.com/Qucs/qucs/master/qucs/qucs-lib/library/Transistors.lib) and [bjtsub.cpp](https://raw.githubusercontent.com/Qucs/qucs/master/qucs/qucs/components/bjtsub.cpp): BC546BP and BC556AP parameter sets for unspecified grades. [Conversion](prepare.py) uses the Qucs property order, excluding zero values and nonportable fields. Check the source format if it changes.

From this directory with [Python dependencies](requirements.txt) and a matching-architecture shared library (tested with KiCad 10.0.8 on Windows):

```sh
python prepare.py /path/to/models
python run.py /path/to/ngspice.dll /path/to/models/cards.inc
```

The first command requires a new `cards.inc`; the second regenerates the CSVs and chart. The reviewed local card file SHA-256 was `4eff7acaf5ee6547baf983a471849c02333c4ef604b8351f27742654e75902b9`. Whitespace and source revisions may change it. The standalone DLL warned that `spinit` was absent; these tests use built-in primitives and explicit options.
