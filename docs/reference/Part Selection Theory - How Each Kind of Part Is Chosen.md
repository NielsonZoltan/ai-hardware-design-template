# Part Selection Theory: How Each Kind of Part Is Chosen (v0.5)

**What this is:** the theory behind choosing each kind of support part. For each kind it covers what the part physically does, which numbers decide the choice, and how to read them off a datasheet. The worked examples use the Series-M Board's real numbers (`hardware/series-m/docs/`).

**Companions:**
- `Component Rationale - Why Each Part Exists.md` says **why** a part is there.
- `Parts Selection - What to Shop and What Drives Each Choice.md` lists **which** parts to shop and their inputs.
- This doc explains **how** to choose one.

**Sources** are at the end of each section. **[DS]** = from a datasheet already read in this project. **[Practice]** = standard engineering practice.

---

## 1. Input protection: reverse polarity, TVS, fuse

**The threats at a power input:**

| Threat | Cause | What it does without protection |
|---|---|---|
| Reversed supply | Bench leads swapped | Every IC's internal ESD diodes conduct from GND to VIN, and the supply's full current flows through the chips. Usually fatal in milliseconds |
| Overvoltage spikes | Hot-plugging, long leads (inductance), other loads switching | A brief spike above the regulator's absolute maximum punches through it |
| Short / overload | A fault downstream | Traces and connectors overheat; the supply's fault current flows wherever it can |

### 1.1 Reverse-polarity protection: three ways

| Method | How it works | Cost |
|---|---|---|
| **Series diode** | Only conducts the right way | Drops ~0.3–0.7 V and turns that into heat: 0.5 V × 0.5 A = 0.25 W. On a 5 V input, that drop also eats into the LDO's headroom |
| **P-channel MOSFET** (Series-M choice) | Placed in the + line with its gate to GND (below) | Drops only I × RDS(on), e.g. 0.5 A × 50 mΩ = 25 mV |
| **Ideal-diode controller IC** | A controller drives a MOSFET, and also blocks reverse current if the input sags | The most parts, but the best behaviour |

**How the P-FET trick works:**
1. **Supply the right way round:** current first flows through the MOSFET's built-in body diode. That pulls the source up to ~VIN. The gate is at GND, so VGS ≈ −VIN, and the channel turns fully on, shorting out its own diode.
2. **Supply reversed:** the body diode points the wrong way and blocks. The gate is now *above* the source, so VGS is positive and the channel stays off. Nothing conducts.

**What to check on the datasheet:**
- **VDS rating** above the max input.
- **VGS max** (usually ±8 V or ±20 V) above the max input. If the input can exceed it, add a zener from gate to source plus a gate resistor. That isn't needed at 5 V, but is at 24 V.
- **RDS(on) at your VGS** (5 V, not the 10 V headline).
- Power: I² × RDS(on).

### 1.2 TVS diode

A TVS (transient voltage suppressor) is a zener built to absorb big, short energy pulses. Below its threshold it barely leaks. Above it, it conducts hard and clamps the voltage.

**The four numbers, in order:**

| Number | Meaning | Series-M (SMAJ5.0A, 5 V input) |
|---|---|---|
| **VRWM** (reverse working voltage) | The highest voltage it can sit at forever without conducting. **Pick ≥ your maximum normal input** | 5.0 V |
| **VBR** (breakdown) | Where it starts to conduct (at 1 mA) | ~6.4 V min |
| **VC** (clamping voltage) | What the voltage rises to **while** it's carrying the rated pulse current. Always well above VBR | ~9.2 V |
| **PPP** (peak pulse power) | How big a pulse it survives (SMAJ = 400 W, SMBJ = 600 W, for a 10/1000 µs test pulse) | 400 W |

**The squeeze:** VRWM must be above your normal input, and VC must be below the absolute maximum of everything behind it. Here:
- the LDO (TPS7A26) is rated 18 V, comfortably above 9.2 V;
- **the 1.2 V buck is rated only ~6 V absolute maximum**, below 9.2 V.

So a big spike that gets past the TVS could still hurt the buck. On a 5 V rail the realistic threat is a modest bench overshoot, which the TVS plus the input capacitors soak up. For a harsher input, add a series element (a ferrite or small resistor) before the TVS, or pick a buck with more input headroom. **[Practice]**

**Unidirectional vs. bidirectional:**
- **Unidirectional** for DC rails. It also conducts forward, like a diode, if the rail goes negative.
- **Bidirectional** for signals that swing both ways (CAN, RS-485).

### 1.3 Fuses and PTCs

- **Hold current:** the current it carries forever without tripping. Pick it above the normal load.
- **Trip current:** where it reliably opens, usually ~2× hold. A PTC takes seconds to trip at small overloads, so it protects wiring and connectors, not chips.
- **Voltage rating:** at or above the circuit voltage. A fuse rated for less may arc across when it opens.

**The Series-M has no fuse:** VIN comes from a supply or power module that has its own current limit. A fuse belongs where power enters from the outside world. **[Practice]**

Sources: SMAJ datasheets (Littelfuse, Bourns: VRWM/VBR/VC tables); TI [SLVA139](https://www.ti.com/lit/an/slva139/slva139.pdf) "Reverse current/battery protection circuits"; [TI SSZB130, "System-Level ESD Protection Guide"](https://www.ti.com/lit/pdf/sszb130) (TVS parameters).

---

## 2. Ferrite beads

**What it physically is:** a bit of wire through lossy ferrite material.
- At DC it's just a wire, with small resistance (DCR).
- At high frequency, the ferrite turns current changes into **heat**.

So it's a frequency-dependent **resistor**, not just an inductor. That's the key difference from an inductor, which stores energy and gives it back, and can ring.

**How it's specified:** impedance at 100 MHz, e.g. "600 Ω @ 100 MHz". That single number hides a curve. Look at the curve in the datasheet:
- Below ~10 MHz most beads are mostly inductive, with low impedance.
- The resistive (useful) region is typically 30 MHz – 1 GHz.

**The traps:**
1. **DC current kills impedance.** The ferrite saturates. A "600 Ω" bead can drop to a fraction of that at its rated current. Murata and TDK publish curves for impedance against DC bias. Size the bead so the real current is a small fraction of its rating. For VDDA (~15 mA) on a bead rated 1 A+, this is a non-issue.
2. **Resonance.** Bead + capacitor = an LC filter with a resonant peak. Near that frequency the filter can **amplify** noise instead of cutting it. Keep the capacitor value modest, or check the peak, and the bead's resistance damps it.
3. **DCR × current = voltage drop.** At 15 mA × 0.1 Ω it's 1.5 mV, which is irrelevant.

**Why on VDDA but not on VDD (1.2 V core):**
- VDDA's job is quiet supply for the analog front end. The bead plus a capacitor on each side (a "pi filter") keeps the digital rail's switching noise out.
- The core rail draws large, fast current steps. A bead there would make the voltage sag on every step.

The F2838x datasheet says the analog has high PSRR, so a separate VDDA supply gains little, but a pi filter is acceptable (7.10.1.4.1) **[DS]**.

Sources: [Murata, "Basics of noise countermeasures" / chip ferrite bead lectures](https://www.murata.com/en-global/products/emc/emifil/library/knowhow/basic); [Analog Devices, "Ferrite Beads Demystified"](https://www.analog.com/en/resources/analog-dialogue/articles/ferrite-beads-demystified.html).

---

## 3. Crystals

### 3.1 How the oscillator works

The MCU contains an amplifier between X1 and X2. The crystal plus two load capacitors to ground form a filter that only passes one exact frequency back to the amplifier's input, in phase. This is a "Pierce" oscillator. The loop keeps ringing at that frequency.

```
       ┌──── amplifier (inside MCU) ────┐
       X1                               X2
       │────────── crystal ─────────────│
      CL1                              CL2
       │                                │
     OSC_GND (VSSOSC: not board ground on this MCU)
```

### 3.2 The numbers that matter

| Number | Meaning | MCU limit [DS 7.10.3.4] | Series-M pick (ECS-200-8-30Q-VY) |
|---|---|---|---|
| **Frequency** | – | 10–20 MHz (20 for USB boot) | 20 MHz |
| **ESR** (equivalent series resistance) | The crystal's internal loss. The amplifier must overcome it to start and sustain oscillation | **≤ 50 Ω** at 20 MHz | 40 Ω ✔ |
| **CL** (load capacitance) | The capacitance the crystal must "see" to oscillate at its marked frequency. It's part of the crystal's spec, not a part you buy | **6–12 pF** | 10 pF (preferred variant) ✔ |
| **Drive level** | Power the crystal dissipates. Too much ages or cracks it | Checklist: crystal rated ≥ 1 mW, or add a series damping resistor (Rd). The 1 mW is the most the oscillator *can* deliver | 300 µW max. Estimated actual ~0.15–0.2 mW (3.3a) |
| **Tolerance / stability / aging** | ppm at 25 °C / over temperature / per year | Set by the application: UART and CAN need ~0.5–1 %, which is easy. USB and Ethernet need ~±50–100 ppm | ±30 ppm |

**The startup margin rule:** the amplifier's negative resistance (Rneg, how hard it can "push") should be **3–5× the crystal's ESR**. The datasheet's Rneg curves depend on CL and the crystal's shunt capacitance C0. A lower ESR means more margin, so the oscillator is more likely to start at cold, at end of life, and on every board. **[DS 7.10.3.4.3]**

**Why small crystals fail here:** a smaller quartz blank has higher ESR. Most 3.2 × 2.5 mm 20 MHz parts are 60–100 Ω, above this MCU's 50 Ω limit. That's why the Series-M uses a 5.0 × 3.2 mm part.

### 3.3a Drive level, and the damping resistor

**Drive level** is the power burned in the crystal's internal resistance: **DL = I² × ESR**. The current is what charges and discharges the load capacitance every cycle, so:

**DL ≈ ESR × (π × f × C × Vpp)² / 2**, with C = CL + C0 (the crystal's own shunt capacitance) and Vpp the swing at the pins (at most the 3.3 V supply). Source: ST AN2867.

**Series-M numbers:** ESR 40 Ω, f = 20 MHz, CL = 10 pF, C0 ≈ 5 pF, Vpp ≤ 3.3 V → (π × 20e6 × 15e-12 × 3.3)² × 40 / 2 ≈ **0.19 mW**, against a 300 µW crystal rating.

**What to notice in the formula:**
- **Drive rises with the square of frequency, capacitance and swing.** Bigger load caps give more startup margin on this MCU, but also more drive. That's the trade-off.
- **The datasheet's "≥ 1 mW" is the worst case**, the most the oscillator can push. Real dissipation is usually well under it, so the estimate and a bench measurement decide.

**The damping resistor Rd** (series, between X2 and the crystal):
- It drops part of the swing, so it cuts the drive level.
- **But** to the oscillator it looks like extra ESR, so it eats startup margin: Rneg must stay ≥ 3–5 × (ESR + Rd).
- So: fit a footprint with 0 Ω, measure on the first boards, and only fit a real value if the measurement says so.
- The same footprint is where the datasheet's negative-resistance test puts its potentiometer (7.10.3.4.5).

**How to measure on the bench:**
- **Frequency:** route the clock to XCLKOUT and measure there. Never probe X1/X2 with a normal scope probe, because its ~10 pF shifts the oscillator. Use an active probe under 1 pF if you must.
- **Drive level:** clip a current probe around the crystal lead and measure I(rms), then DL = I² × ESR.
- **Margin:** turn a pot in the Rd position up until oscillation stops. That resistance + ESR = Rneg. You want ≥ 3 × ESR.

### 3.3 Load capacitor calculation

The two capacitors are in series as far as the crystal sees, plus the board's stray capacitance:

**CL = (C1 × C2) / (C1 + C2) + C_stray**, and with C1 = C2 = C: **C = 2 × (CL − C_stray)**

- C_stray (pins + traces) is typically 3–5 pF.
- Series-M: CL = 10 pF, C_stray ≈ 4 pF, so C = 2 × (10 − 4) = **12 pF C0G.** That lands on the datasheet's characterized row (Table 7-4: ESR ≤ 45 Ω with 12 pF caps), which is why the 10 pF crystal is preferred over the 8 pF one (8.2 pF caps would be outside the table).
- **C0G/NP0 only:** X7R capacitance drifts with temperature and voltage, which drifts the frequency.

**Wrong CL** "pulls" the frequency: too little capacitance runs fast, too much runs slow, usually by tens of ppm. Measure the frequency on the first board (output the clock on XCLKOUT), and adjust the capacitors if needed.

### 3.4 Layout

- **Crystal and caps within a few mm of X1/X2.** These are high-impedance nodes, and long traces pick up noise and add stray capacitance.
- **The caps' ground is VSSOSC, a local island,** not the board plane (this MCU's datasheet Table 6-4) **[DS]**.
- **No other signals under or beside the crystal.** Guard it with the OSC_GND copper.

Sources: F2838x datasheet SPRSP14E Section 7.10.3.4 (the crystal checklist, in the project folder); [TI SPRACN0, "The Essential Guide for Developing With C2000 Real-Time MCUs"](https://www.ti.com/lit/pdf/spracn0) (clocking and board design sections); [ST AN2867, "Oscillator design guide"](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf), vendor-neutral theory of Pierce oscillators, gain margin and drive level.

---

## 4. Linear regulator (LDO) vs. switching regulator (buck)

| | LDO | Buck |
|---|---|---|
| **How** | A transistor drops the excess voltage, like a variable resistor | Switches the input on and off fast into an inductor; averages to the output |
| **Efficiency** | VOUT / VIN. 3.3 / 5 = 66 % | 85–95 %, almost regardless of the ratio |
| **Heat** | **(VIN − VOUT) × I** | Small |
| **Noise** | Quiet. Also filters input noise (PSRR) | Ripple and switching spikes at its switching frequency |
| **Parts** | Chip + 2 caps | Chip + inductor + caps; layout-sensitive |

**When an LDO is right:** a small voltage drop, modest current, and a quiet output wanted. Series-M 3.3 V: 5 V → 3.3 V at ~0.25 A = 0.43 W.

**When a buck is right:** a big drop, or big current. Series-M 1.2 V core: an LDO from 3.3 V would burn 2.1 V × 0.5 A ≈ 1 W.

### 4.1 Thermal check, the step that's easy to skip

**TJ = TA + P × θJA**, where θJA is the package's thermal resistance (°C/W) from the datasheet. The board's copper area changes it a lot, so the datasheet figure is only a starting point.

| | Value |
|---|---|
| P | 0.43 W |
| θJA, WSON-6 2×2 mm with thermal pad (typical) | ~70 °C/W **[Practice; read the TPS7A26 datasheet's figure]** |
| Temperature rise | 0.43 × 70 ≈ **30 °C** |
| At 85 °C ambient | TJ ≈ 115 °C, under the 125 °C limit, with little margin |

**This is why VIN matters (MC-09):** at 12 V in, P ≈ 2.2 W, which would be a 150 °C rise in the same package. The thermal pad must be soldered to a copper area with vias to the inner planes.

### 4.2 Other LDO numbers

- **Dropout:** the minimum VIN − VOUT at which it still regulates. From 5 V to 3.3 V there's 1.7 V, more than enough.
- **PG (power-good):** an open-drain flag once the output is in regulation. The Series-M uses it to start the 1.2 V buck, enforcing the datasheet's "3.3 V first" order.
- **Output capacitor stability:** older LDOs needed a capacitor with some ESR (tantalum). Modern ones state "stable with ≥ 1 µF ceramic". Check the minimum and maximum capacitance the datasheet allows.

Sources: [TI SLVA079, "Understanding the terms and definitions of LDO voltage regulators"](https://www.ti.com/lit/an/slva079/slva079.pdf); [TI SPRA953, "Semiconductor and IC package thermal metrics"](https://www.ti.com/lit/an/spra953c/spra953c.pdf).

---

## 4A. How a buck converter works (the Series-M's 1.2 V supply)

**The idea:** chop the input on and off fast, then smooth the result.

```
VIN ──[high-side switch]──┬── SW node ──[L inductor]──┬── VOUT
                          │                           │
                   [low-side switch]              C_OUT
                          │                           │
                         GND                         GND
```

1. **High-side switch on:** SW = VIN. The inductor sees VIN − VOUT across it, so its current ramps **up**, and it stores energy in its magnetic field.
2. **High-side off, low-side on:** SW = GND. The inductor keeps the current flowing (an inductor resists any change in current), now with −VOUT across it, so the current ramps **down** while it delivers its stored energy to the output.
3. **Repeat at the switching frequency** (2.25 MHz on the Series-M). The output capacitor smooths the small ripple that's left.

**The one equation:** in steady state the inductor's ramp-up and ramp-down must cancel each cycle, which gives **VOUT = D × VIN**, where D (duty cycle) is the fraction of time the high side is on. Series-M: 1.2 V from 5 V means D = 0.24.

**Why it's efficient:** the switches are either fully on (tiny voltage across them) or fully off (no current), so they waste little power, unlike an LDO, which burns (VIN − VOUT) × I continuously. The losses that remain are switching losses and the inductor's resistance, which is why it's ~85–95 % efficient.

**What each external part does, on the Series-M's U102:**

| Part | Job | How it's sized |
|---|---|---|
| **L101 inductor, 0.47 µH** | Stores and releases energy each cycle | Ripple current ΔI = (VIN − VOUT) × D / (L × f) = (5 − 1.2) × 0.24 / (0.47 µH × 2.25 MHz) ≈ **0.86 A** peak-to-peak. **Saturation current** must exceed the load + half the ripple (~0.5 + 0.43 ≈ 1 A); pick ≥ 2–3 A for margin |
| **CIN, 2 × 10 µF** | Supplies the pulsed input current (the switch draws current only while on) | From the datasheet; place right at VIN–GND, because the loop VIN → switch → GND carries the fastest current edges on the board |
| **COUT, 2 × 10 µF** | Smooths the output ripple; holds VOUT up during load steps | From the datasheet's table for the chosen compensation setting |
| **FB pin** | Senses VOUT so the controller can adjust D | Fixed version: tied straight to VOUT at the output caps |
| **EN, PG** | Turn on / "output is good" flag | EN from the 3.3 V LDO's PG (sequencing); PG releases the MCU's reset |
| **MODE/SYNC** | PFM at light load (efficient, but the frequency wanders) vs. forced PWM (fixed frequency) | Series-M: forced PWM, so the noise sits at one known frequency away from the ADC's band |

**Layout matters more than for any other part here.** The SW node swings 0 ↔ 5 V in nanoseconds, so it radiates. Keep the SW trace short and away from analog and crystal traces, and keep CIN tight to the IC. The datasheet's layout section shows the exact pattern; copy it.

**To learn more:** [TI SLVA477, "Basic Calculation of a Buck Converter's Power Stage"](https://www.ti.com/lit/pdf/slva477) works through every equation above with an example. The part's own datasheet is the [TPS62850x datasheet](https://www.ti.com/lit/ds/symlink/tps628502.pdf): Section 9.2 (typical application and part sizing) and Section 11 (layout).

---

## 5. Voltage reference and its buffer (the ADC circuit)

### 5.1 Why the ADC needs a reference at all

An ADC reports the input as a fraction of VREFHI: **code = Vin / VREFHI × 4096** (12-bit).
- If VREFHI is 1 % high, every reading is 1 % low.
- If VREFHI is noisy, every reading is noisy.

The F2838x has **no internal reference** [DS], so the board must supply one. TI's app note puts it plainly: 2.4 V instead of 2.5 V makes a reading of "almost 2.5 V" actually 100 mV lower (SPRABY5 Section 1.5).

### 5.2 Why the reference chip can't drive the ADC directly

- **The ADC is a SAR (successive approximation) type.** For each of its 12 or 16 bits, it switches a capacitor array onto VREFHI and compares. Each bit decision pulls a **sharp current spike** from VREFHI. The average is only 130–190 µA [DS], but the spikes are fast.
- **The capacitor at the pin is the real source of those spikes:** 22 µF for 16-bit mode, 2.2 µF for 12-bit [DS]. The reference circuit only has to **refill** it between bits.
- **A reference IC like the REF5030** is optimised for accuracy and low drift, not for refilling large capacitors fast. **Four ADCs** (A–D) on one reference is more than it should drive alone. TI's note recommends a buffer above three ADCs, and always for 16-bit differential mode (SPRABY5 Sections 2–3).
- **So:** reference IC (accuracy) → op-amp buffer (current) → capacitor at each pin (instant charge).

### 5.3 Why the buffer can oscillate, and the 0.2 Ω fix

An op-amp in a follower is a feedback loop. A capacitor on its output adds a delay (a "pole") inside the loop. A big capacitor adds so much delay that the correction arrives out of phase, and the loop rings or oscillates. **Phase margin** measures how far from that edge it is: aim for **≥ 45°**.

**The fix:** a small resistance in series with the capacitor, either its own ESR or a real resistor. That adds a "zero" which cancels part of the delay. TI's OPA328 note shows **22 µF + 0.2 Ω → 79° phase margin** (SBOA558). TI's characterized C2000 circuits use the same idea:
- OPA320 + 560 mΩ + 2.2 µF;
- OPA350 + 100 mΩ + 22 µF (E2E).

**Simulated for the Series-M** (`hardware/series-m/sim/`, KiCad's ngspice with TI's OPA328 model). The app note analyses **one** 22 µF; the Series-M's buffer drives four.
- One branch: **79°**, matching TI, so the method checks out.
- Four branches with 0.2 Ω each: **58°**, stable.
- Four without the 0.2 Ω: **3°**. The load-step plot shows it ringing for over half a millisecond.

That last case is the whole lesson of this section in one picture: open `hardware/series-m/sim/step.svg`.

**Decompensated op-amps are a trap:** some fast op-amps are only stable at a gain of 2 or more, and they oscillate as followers. TI's first F2837x controlCARD used one, the LMP7709, and a TI engineer called it a mistake (E2E 521504).

### 5.4 Buffer specs, in order (SPRABY5 Section 1.4)

1. **Stable driving the capacitor** (5.3).
2. **Offset voltage and drift:** add straight onto VREFHI. Drift matters more, because the initial offset is calibrated out.
3. **Bandwidth and output impedance:** how fast it refills the capacitor.
4. **Input range near the rail.** The Series-M buffer outputs 3.0 V from a 3.3 V supply. Ordinary rail-to-rail-input op-amps switch between two input stages near the top rail, and their offset jumps there. The **OPA328 has a zero-crossover input**, which is why SPRABY5 recommends it.

### 5.5 The power-up rule that set the buffer's supply

- **VREFHI must stay below VDDA** for spec, and below VDDA + 0.3 V to work at all. Above that, an internal blocking circuit can float the ADC's reference to 0 V [DS 7.11.2.3].
- **The Series-M's fix:** the buffer runs from +3V3A, the same rail as VDDA. An op-amp can't output above its own supply, so VREFHI can never exceed VDDA, even during power-up.

Sources: **[TI SPRABY5, "VREFHI Driver Design for C2000 ADCs"](https://www.ti.com/lit/pdf/spraby5)**; [TI SBOA558, OPAx328 reference-buffer applications](https://www.ti.com/lit/pdf/SBOA558); [TI E2E 521504](https://e2e.ti.com/support/microcontrollers/c2000-microcontrollers-group/c2000/f/c2000-microcontrollers-forum/521504/adc-vrefhi-settings-for-f28377-with-ref3030); [TI E2E 508087](https://e2e.ti.com/support/microcontrollers/c2000-microcontrollers-group/c2000/f/c2000-microcontrollers-forum/508087/tms320f2837xs-delfino-adc-vref); [TI Precision Labs, ADCs](https://www.ti.com/video/series/precision-labs/ti-precision-labs-analog-to-digital-converters-adcs.html); F2838x datasheet Section 7.11.2.3.

---

## 6. ESD protection arrays

### 6.1 Two different kinds of "ESD rating"

| Rating | What it tests | Typical level | Who it protects against |
|---|---|---|---|
| **HBM / CDM** (chip datasheets, JEDEC) | Handling during manufacture, in an ESD-controlled factory | F28386D: ±2000 V HBM, ±500 V CDM [DS 7.2] | Assembly line |
| **IEC 61000-4-2** (system level) | A charged person touching a finished product's connector | **±8 kV contact**, ±15 kV air, with ~30× the current of HBM | Users and cables in the real world |

**A chip's own rating doesn't cover a connector.** Wherever a cable or a finger can touch a line, add an external TVS array rated to IEC 61000-4-2.

### 6.2 Which lines need it

**Rule:** a line needs a channel if it **reaches an MCU (or IC) pin and an exposed connector**.
- Lines that only connect a connector to ground, a power rail or a pull-up resistor don't need one. The rail's capacitors and the resistor absorb the pulse.
- Lines between boards inside an assembly (the Series-M's castellations) don't need one. Nobody touches them in use, and the carrier protects its own external connectors.

**One channel per line. Unused channels can be left unconnected.**

### 6.3 Choosing the array

| Spec | Why | Series-M (TPD4E05U06) |
|---|---|---|
| **VRWM** | Above the signal's highest level, so it doesn't leak | 5.5 V for 3.3 V signals |
| **Capacitance per line** | It loads the signal. Fast edges (TCK, SDFM clocks, USB) need < 1–2 pF; slow lines don't care | 0.5 pF |
| **IEC 61000-4-2 level** | ±8 kV contact minimum | ±12 kV |
| **Clamping voltage** | Lower is better: what the chip actually sees during the zap | Datasheet |
| **Package / channel count** | Matches the routing | 4 lines, flow-through USON-10 |

### 6.3a ESD-only arrays vs. surge-rated steering arrays

| | ESD-only (e.g. TPD4E05U06) | Surge-rated steering array (e.g. SC3051, SRV05-4) |
|---|---|---|
| Built for | IEC 61000-4-2 ESD: nanoseconds, a few amps of real current | ESD **plus** IEC 61000-4-5 surge: microseconds, 10–25 A (long cables, Ethernet, outdoor wiring) |
| Capacitance | Very low (0.3–0.5 pF) | Higher (2–5 pF) |
| Structure | A TVS from each line to GND | Each line steers through small diodes to a VCC pin and GND; one larger TVS clamps VCC to GND |
| Extra connection | None | **VCC pin** to the supply (with a capacitor) |
| Use when | Fast signals: USB, SDFM clocks, high-speed serial | Cables that can carry surge energy; or when slower lines can take a few pF |

**Rule of thumb:** match the part to the **threat** (ESD only, or surge too) and to the **signal speed** (how many pF it can tolerate). For a bench debug header, either type works.

### 6.4 Placement

**Close to the connector, before anything else, with the shortest possible path to ground** (a via right at the GND pin). The zap must take the TVS path before it reaches a trace that runs toward the chip. A trace between the TVS and its ground adds inductance, and at ESD rise times (~1 ns), 1 nH can mean tens of volts. **[Practice]**

Sources: [TI SLVA680, "ESD protection layout guide"](https://www.ti.com/lit/an/slva680/slva680.pdf); [TI SSZB130, "System-Level ESD Protection Guide"](https://www.ti.com/lit/pdf/sszb130); [TPD4E05U06](https://www.ti.com/product/TPD4E05U06); F2838x datasheet Section 7.2.

---

## 7. Series resistors and pull resistors on debug lines

- **22 Ω series on TCK and TDO:** a fast edge on a trace + ribbon cable reflects at the far end and rings. A resistor at the **driving** end, sized so the driver's own resistance + R ≈ the line's impedance (~50 Ω), absorbs the reflection. TCK is driven by the probe, so its resistor goes near the header. TDO is driven by the MCU, so its resistor goes near the MCU (SPRACK9).
- **Pull-ups and pull-downs:** they set the line's state when nothing drives it (no probe plugged in). TRSTn low means JTAG is held in reset, so stray noise can't take over the debug port. TMS high means the JTAG state machine idles. The MCU datasheet's values win over generic guides.
- **100 Ω on VTRef / target sense:** the probe only measures the voltage there. The resistor stops a fault on the cable from shorting the 3.3 V rail.

Sources: [TI SPRACK9, XDS connector design](https://www.ti.com/document-viewer/lit/html/SPRACK9/xds-connector-design-t5712847-22); [TI SPRU655, emulation and trace headers](https://www.ti.com/lit/pdf/SPRU655).

---

## Revision log

|Version|Date|Change|
|---|---|---|
|v0.5|2026-10-27|5.3: Series-M buffer simulation results|
|v0.4|2026-10-27|New 4A: how a buck converter works, with the Series-M's 1.2 V numbers|
|v0.3|2026-10-27|ESD-only vs. surge-rated steering arrays (6.3a), from Mik's SP3051 choice|
|v0.2|2026-10-27|Crystal: drive level calculation, damping resistor trade-off, bench measurements (3.3a); 10 pF load preferred|
|v0.1|2026-10-27|First version: input protection, ferrite beads, crystals, LDO vs. buck, reference + buffer, ESD arrays, debug-line resistors, with Series-M worked examples|
