# Series-M simulations

Circuit-block simulations for the Series-M Board, run with **KiCad's own simulator engine** (the `ngspice.dll` KiCad ships, which KiCad's Simulator window also uses). No extra software to install: standard-library Python plus KiCad 10.

## VREFHI reference buffer stability (MC-07, O-34)

[redacted R-03: product architecture change and its decision record]

**Question:** does the OPA328 follower stay stable driving the four VREFHI capacitors? Theory: `docs/Part Selection Theory - How Each Kind of Part Is Chosen.md`, Section 5.3. Circuit: `../docs/Series-M Board - Plaintext Schematic.md`, sheet 3.

**Run:**

```
python hardware/series-m/sim/run_vref_sim.py
```

The script:
1. Downloads TI's OPA328 PSpice model (`SBOMC39`) into `models/` if it's missing. **TI copyright: `models/` is gitignored, never commit it.**
2. Writes a SPICE netlist per case into `out/` (gitignored, regenerated every run).
3. Runs each case through ngspice and writes `results.md`, `bode_gain.svg`, `bode_phase.svg` and `step.svg` here.

**What it measures:**
- **Loop gain T(f).** The follower's feedback is broken at the op-amp's IN− with a 1 kH inductor (shorts at DC, so the bias point stays right; opens at AC) and driven through a 1 kF capacitor from an AC source. Then T = −V(out)/V(in−). **Phase margin = 180° + phase of T where |T| = 1.** Aim for ≥ 45°.
- **Load step.** 1 mA switched onto VREFHI (about 4 ADCs' average reference current, rounded up), and the resulting dip and ringing on VREFHI.

**Model of the parts:**
- The REF5030 is an ideal 3.0 V source behind R301 (1 kΩ).
- The op-amp is TI's OPA328 macro-model on a 3.3 V supply.
- Each 22 µF capacitor is modelled with 3 mΩ ESR and 0.5 nH ESL (typical 0805 X7R), plus the added series resistor.

**Results** (`results.md`):

| Case | Phase margin | Reading |
|---|---|---|
| 1 × (22 µF + 0.2 Ω) | **79°** | **Matches TI's SBOA558 figure exactly**, so the model and method are trustworthy |
| **4 × (22 µF + 0.2 Ω): the Series-M design** | **58°** | **Stable with margin** (≥ 45°). 1 mA step: ~63 µV dip, settles within tens of µs |
| 4 × 22 µF, no added R | **3°** | **On the edge of oscillating.** The step plot shows it ringing at ~40 kHz for over 0.5 ms. This is why the 0.2 Ω resistors exist |
| 4 × (2.2 µF + 0.56 Ω), 12-bit option | 51° | Also stable, but a larger dip (~154 µV) because there's less stored charge |

**How to read the step-dip column:** it's only the first dip. The no-R case has a *smaller* first dip but rings for a long time, which is worse for the ADC. Always look at `step.svg`, not just the number.

**Limits of this simulation:**
- The REF5030 is ideal. Its own output impedance sits behind 1 kΩ and the buffer's high input impedance, so it doesn't affect the loop.
- PCB traces aren't modelled. At these frequencies (crossover ~55 kHz) a few nH of trace inductance doesn't move the result. The real check is a scope on VREFHI during ADC conversions at bring-up.
- **One ngspice workaround:** TI's model uses PSpice "VSWITCH" switches, which ngspice fails to translate inside the model's subcircuits. The script writes a local copy (`models/OPAx328_ngspice.lib`) with each one replaced by ngspice's native switch, using the same on/off thresholds. TI's original file is left untouched.

**To try a change:** edit the `CASES` list at the top of `run_vref_sim.py` (number of capacitors, series R, C) and re-run.

## Same simulation in KiCad's GUI, or TINA-TI

- **KiCad:** the netlists in `out/*.cir` are plain SPICE. KiCad's Simulator works from schematics, so a GUI version would need a sim schematic with the TI model attached to the op-amp symbol. That's possible later, but the script is the reproducible version.
- **TINA-TI** (free, TI models built in): TI also publishes an OPAx328 TINA-TI reference design (`SBOMC38`) to compare against.
