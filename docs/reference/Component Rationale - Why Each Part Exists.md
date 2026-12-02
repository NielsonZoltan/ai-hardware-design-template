# Component Rationale: Why Each Part Exists (v0.1)

**Purpose:** a learning reference. It lists every component on the control board (and the planned power-board parts) and explains, for each one, **what it does, what goes wrong without it, and why that value or part.** Reference designators match `Plaintext Schematics - Control Board.md`; deeper reasoning lives in the pin-map doc (section numbers given as "PM 12.1" and so on).

**Starting point:** the MCU (TMS320F28386D) is fixed: it has the motor-control peripherals needed and it's what the client uses. Everything below exists to **power it, clock it, protect it, connect it to the outside world, or let you debug it.**

**How to use it:**

1. Read Section 1, the ten patterns. They explain ~87 % of the parts (216 of 250 are resistors, capacitors or test pads).
2. Then walk one sheet at a time (Sections 2–7). Each entry points back to a pattern where one applies.
3. For any part, you should be able to answer: *What does it do? What breaks without it? Why this value? Why this part? Where's the source?* If an entry here can't answer one of those, that's a gap to raise.

**Confidence markers:** **[DS]** = from a datasheet already checked in this project. **[PM]** = reasoned in the pin-map doc. **[Practice]** = standard engineering practice, not tied to one source. **[TBD]** = value or part not chosen yet.

---

## 1. The ten patterns

### P1. Decoupling (bypass) capacitors

**What:** a small capacitor (usually 100 nF) right at each IC power pin, plus a few larger "bulk" capacitors (µF) nearby.

**Why:** digital chips draw current in sharp spikes, nanoseconds long, every clock edge. The regulator is centimetres away, and the trace between them has inductance, which resists sudden current changes. Without a local charge store, the pin voltage dips on every spike, which causes logic errors, resets and noise on the analog side. The small cap answers the fast spikes; the bulk caps answer slower load steps.

**Rule of thumb:** one 100 nF per power pin, as close to the pin as possible, plus bulk per rail. The MCU datasheet sets specific values for some pins.

**Where:** C201–C240 (MCU), C101–C102, C301, C304, C401, C510, C670–C673.

### P2. Pull-up and pull-down resistors

**What:** a resistor (typically 4.7–10 kΩ) from a signal to the supply (pull-up) or to ground (pull-down).

**Why:** two reasons.

- **Defined state when nothing drives the line.** During reset and boot the MCU's pins are inputs, so they "float" and can read as anything. A pull-down on an enable line keeps the thing it enables **off** until firmware decides otherwise. This is the main safety use here: power stage off, gate drivers disabled, chip-selects deselected.
- **Open-drain signals need one to work.** Some outputs (I2C, fault flags, power-good, reset) can only pull **low**; they never drive high. The resistor supplies the "high". Several such outputs can share one line ("wire-OR"): any of them can pull it low.

**Value:** low enough to beat leakage and noise, high enough not to waste current. 10 kΩ is the usual default. I2C uses 4.7 kΩ because the bus needs faster rising edges.

### P3. Series resistors on signal lines

**What:** a small resistor (0–100 Ω) in line with a digital signal.

**Why:**

- **Damps ringing.** A fast edge on a long trace or connector reflects back and forth and overshoots. A series resistor near the driver absorbs it ("source termination"). This matters for the 20 MHz SD clock.
- **Limits current into a pin.** If the other end is powered while this end isn't, or a cable carries a spike, the resistor limits the current into the MCU's internal protection diodes.
- **A rework point.** A 0 Ω link can be swapped for a value on the bench, or removed to isolate a signal while debugging.

**Where:** all 24 digital J1 signals (R6nn), UART (R404, R405), DAC outputs (R325, R326).

### P4. RC filters on inputs

**What:** a series resistor plus a capacitor to ground at an input pin.

**Why:**

- **Removes noise.** A motor controller is electrically loud: switching edges couple into every cable. The filter blocks fast noise while passing the real, much slower signal.
- **ADC inputs: a charge reservoir.** When the ADC samples, it suddenly connects an internal capacitor to the pin, which pulls a quick gulp of charge. The external capacitor supplies that gulp, so the reading isn't disturbed. The resistor also isolates the source and limits fault current.

**Sizing:** the corner frequency (1 / 2πRC) sits well above the real signal and well below the noise.

**Where:** 12 analog inputs (R3nn/C3nn), Hall inputs (R504–R506 with C501–C503), rail monitors.

### P5. Voltage dividers

**What:** two resistors scale a voltage down: Vout = Vin × R2 / (R1 + R2).

**Why:** ADC pins accept 0–3.0 V here. To measure a 5 V rail, or a 270 V bus (on the power board), you scale it into range first.

**Where:** rail monitors (R321/R322, R323/R324), PS_ID, the DNP Hall dividers, and the power board's Vbus and phase dividers.

### P6. ESD and transient protection (TVS diodes, ESD arrays)

**What:** diodes that do nothing at normal voltages, but clamp anything above a threshold to ground.

**Why:** anything connected to the outside world by a cable can see static discharges (thousands of volts, nanoseconds long) and surges. Without a clamp at the connector, that energy goes into the first chip it reaches.

**Rule:** put clamps on every external connector, with the clamp voltage above the normal signal level and below the protected chip's absolute maximum.

**Where:** D101 (power input), D401 (CAN), D501 (Halls), D502 (encoder).

### P7. Fuses and current limits

**What:** fuses, resettable PTC fuses ("polyfuses") and electronic load switches.

**Why:** if something downstream shorts, the supply delivers as much current as it can. That melts traces, burns connectors, or browns out the rest of the board. A current limit contains the fault to the part that failed.

**Where:** F101 (whole board), F501/F502 (Hall and encoder supplies going out to the motor cable), U601/U602 (power-board supplies).

### P8. Line termination

**What:** a resistor matching the cable's characteristic impedance (about 120 Ω for twisted pair), across the differential pair at the end of the line.

**Why:** a fast signal travelling down a cable reflects off an unterminated end, like an echo, and the echo corrupts the next bits or edges. Matching the impedance absorbs the signal at the end instead.

**Where:** CAN (R401, jumper-selectable, because only the two physical ends of a CAN bus are terminated), encoder lines (R520–R522).

### P9. Interface ICs (transceivers and receivers)

**What:** chips that convert between the MCU's 3.3 V logic and a cable standard.

**Why:** the MCU's pins are designed for short on-board traces. Cables need differential signalling (noise cancels out), higher drive, and tolerance of wiring faults and ground shifts between devices. The interface IC provides all three, and gets damaged instead of the MCU when something goes wrong on the cable.

**Where:** U401 (CAN), U501 (RS-422 encoder).

### P10. Test points, jumpers and LEDs

**What:** pads for scope probes, removable jumpers, indicator LEDs.

**Why:** they're for **you**, during bring-up and debugging. A test pad on every J1 signal means you can probe any interface signal without lifting a pin. Jumpers select modes, such as boot source and CAN termination. LEDs show at a glance that power is on and firmware is running. An LED always needs a series resistor to set its current.

**Where:** TP6nn (×36 on J1), TP201, TP301–TP303, JP201/JP202/JP401, D102, D201.

---

## 2. Power_Cold (1xx): making the supply rails

**Why this sheet exists:** the MCU needs **two** supplies (3.3 V and 1.2 V). Other parts need 5 V. They must come up **in a specific order**, and the board must survive bad input power.

| Part | What it does | Without it | Why this value / part |
|---|---|---|---|
| **J101** input connector | Brings power onto the board | – | **[TBD]** O-20: depends on what supply you'll plug in |
| **F101** fuse | Opens if the board draws far too much current (P7) | A short anywhere draws whatever the supply gives: burnt traces or worse | Rating set once the input range is chosen **[TBD]** |
| **Q101** reverse-polarity protection | Blocks current if the input is wired backwards | One reversed connection destroys every regulator and IC on the board | P-channel MOSFET rather than a plain diode: a diode drops ~0.5 V and gets hot; a MOSFET drops millivolts **[Practice]** |
| **D101** TVS diode | Clamps input spikes (P6) | Plugging in a live supply, cable inductance or nearby motors put spikes on the input above the regulator's absolute maximum | Must not conduct at the highest normal input voltage **[TBD]** |
| **U101** 5 V buck regulator | Converts the input to +5V for Halls, encoder, reference, op-amps, the next regulators and +5V_PS | No 5 V rail | **Buck, not linear:** from 24 V at 0.5 A, a linear regulator would burn (24 − 5) × 0.5 ≈ 9.5 W as heat. A buck converts at ~90 % efficiency **[PM 13.1A]** |
| **U102** 3.3 V regulator | Makes +3V3 for MCU I/O, flash, oscillator, CAN, encoder receiver and the power board's cold side | MCU can't run | ≥ 500 mA from the power budget **[PM 13.1A]**. Its **power-good (PG)** output starts the 1.2 V regulator |
| **R101** 10 k | Pull-up on PG_3V3 (P2) | PG is open-drain; without a pull-up it never reads "good", so 1.2 V never starts | – |
| **U103** 1.2 V buck | Makes +1V2 for the MCU core | MCU can't run. **This chip has no internal core regulator** **[DS]** | **Buck, not linear:** an LDO from 3.3 V would dissipate ~1 W next to the MCU **[PM 13.1]**. **EN from PG_3V3** gives the datasheet's order: 3.3 V first, then 1.2 V. **Its PG holds the MCU in reset** (nXRS) until the core voltage is good |
| **FB101 + C101 + C102** pi filter | Ferrite bead between two capacitors: cleans +3V3 into +3V3A for the MCU's analog supply (VDDA) | Digital switching noise on 3.3 V gets into the ADC supply and shows up as measurement noise | The datasheet recommends **one** 3.3 V source for all MCU rails, and allows a filter to VDDA **[DS 7.10.1.4.1, PM 13.1]** |
| **D102 + R102** power LED | "Board is powered" (P10) | – | 1 kΩ sets ~1–2 mA, plenty for an indicator |

---

## 3. MCU_Core (2xx): keeping the MCU alive

**Why this sheet exists:** the MCU itself, plus everything it can't run without: clean power at every pin, a clock, a controlled reset, a way to program it, and a way to choose how it boots.

| Part | What it does | Without it | Why this value / part |
|---|---|---|---|
| **U201** F28386DPTPS | The controller | – | Fixed choice (functionality, and the client's platform). 176-pin HLQFP rather than the 337-ball BGA: it exposes every peripheral this design needs, and a QFP is easier to assemble, inspect and rework **[Practice]** |
| **C201–C210** 100 nF (×10) | Decoupling at each of the 10 VDD (1.2 V core) pins (P1) | Core voltage dips on every clock edge: random crashes | One per pin **[DS]** |
| **C211, C212** 10 µF | Core bulk capacitance (P1) | Load steps (e.g., when the CPU wakes) dip the rail | Datasheet asks for ~20 µF total on VDD **[DS, PM 13.1]** |
| **R201** 56 Ω | Bleeds a small current from +1V2 to ground | At light load, internal leakage pushes VDD **above** 1.2 V, because a buck can source current but often can't sink it | Value from the datasheet **[DS, PM 13.1]**. It costs ~21 mA, counted in the budget |
| **C213–C236** 100 nF (×24) | Decoupling at each 3.3 V pin: 21 VDDIO, VDD3VFL (flash), 2 VDDOSC (oscillator) (P1) | I/O and flash glitches | One per pin **[DS]** |
| **C237, C238** 10 µF | 3.3 V bulk (P1) | – | – |
| **C239, C240** 2.2 µF | Decoupling at the two VDDA (analog supply) pins | ADC noise | 2.2 µF per pin, from the datasheet **[DS, PM 13.1]** |
| **Y201** 20 MHz crystal | Accurate clock source; the MCU multiplies it up to 200 MHz internally | The internal oscillator works, but isn't accurate enough for CAN bit timing | 20 MHz: within the 10–20 MHz range, and the **USB bootloader requires 20 MHz** **[PM 13.3]** |
| **C241, C242** load caps | A crystal only oscillates at its marked frequency with the right capacitance across it | Clock runs slightly off-frequency: CAN errors | C = 2 × (CL − Cstray), with CL from the chosen crystal **[TBD]** |
| **OSC_GND** (net, not a part) | The crystal circuit's own ground island | – | **The datasheet forbids connecting VSSOSC to board ground** when a crystal is used **[DS Table 6-4]**. It keeps ground noise out of the oscillator |
| **R202** 4.7 k | Pull-up on the reset pin XRSn (P2) | XRSn is open-drain (the watchdog pulls it low); without a pull-up the chip stays in reset | 2.2–10 kΩ **[PM 13.4]** |
| **C243** 100 nF | Filters the reset line | A noise spike resets the MCU mid-operation | **≤ 100 nF [DS 7.10.2]:** with the 2.2–10 k pull-up, this lets the watchdog pull XRSn low within its 512-OSCCLK reset pulse. A bigger cap could make a watchdog reset fail to take effect |
| **SW201** | Manual reset button | – | Development convenience |
| **J201** TI 14-pin JTAG header | Connects the XDS110 debug probe: programming, breakpoints, live variables | No way to program or debug | TI's standard header. Pin 5 (PD) to +3V3: the probe senses target power through it, and reports "no target" without it **[PM 13.5]** |
| **R203** 2.2 k | TMS pull-up | – | The datasheet recommends 2.2 kΩ to keep JTAG in reset during normal running **[DS]** |
| **R204** 2.2 k | TRSTn pull-down | **Mandatory:** if noise lifts TRSTn high, the chip hands control to its test logic and stops behaving normally | 2.2 kΩ **[DS Table 6-12, PM 13.5]** |
| **R205, R206** 4.7 k | EMU0/EMU1 pull-ups on the header | The probe may see those lines in the wrong state | **[PM 10B O-18]** |
| **R207, R208** 10 k + **JP201, JP202** | Boot-mode pins GPIO72/84: pulled high = boot from flash; a jumper to GND selects SCI or CAN boot | Can't recover a board whose flash is corrupted | Table in **[PM 11]**. No jumpers fitted = normal flash boot |
| **R209** 10 k + **TP201** | ERRORSTS pull-down and test pad | The pin floats and can falsely signal an error | **The datasheet requires an external pull-down** when ERRORSTS is used **[DS Table 6-5]** |
| **R210 + D201** status LED | Firmware heartbeat/status (P10) | – | 330 Ω from 3.3 V ≈ 3 mA |
| Pin 119 to +3V3 | – | – | On sibling chips this pin enables an internal regulator; tying it high keeps the board compatible with them **[DS Table 6-5]** |

---

## 4. MCU_Analog (3xx): making measurements trustworthy

**Why this sheet exists:** every current and voltage the control loop uses is an ADC reading. An ADC reading is only as good as its **reference** (the ruler it measures against) and the **cleanliness of the signal** arriving at its pin.

| Part | What it does | Without it | Why this value / part |
|---|---|---|---|
| **U301** REF5030 | Precise, low-drift 3.000 V reference | ADC readings follow whatever the reference does: drift with temperature, noise from the 3.3 V rail | **3.0 V:** below the 3.3 V analog supply with headroom, and inside the isolated amps' REFIN range (2.7 V to their supply) **[PM 10B O-11]**. Runs from +5V because it needs input headroom above 3.0 V |
| **C301** 1 µF | Reference input decoupling (P1) | – | – |
| **C302** 1 µF | Reference noise-reduction pin cap | Higher reference noise | Datasheet feature of the REF50xx **[TBD: confirm value]** |
| **C303** | Reference output cap | The reference may oscillate | From its datasheet **[TBD]** |
| **U302** dual op-amp (OPA2325 candidate) | **Buffer A** drives the MCU's four VREFHI pins; **buffer B** drives REF_3V0 out to J1 | The reference chip alone can't drive four large capacitors plus eight amplifier REFIN pins over a connector. And connector noise would reach the MCU's own reference | **Two buffers, one reference:** both copies track the same 3.0 V, so the power board's amps and the MCU's ADC measure against the **same** ruler (ratiometric: drift cancels), while noise on the J1 copy can't reach VREFHI **[PM 10B O-10]** |
| **R301, R303** Riso | Isolation resistors between each op-amp and its capacitive load | **Op-amps tend to oscillate when they drive large capacitors directly** | Value from the chosen op-amp's datasheet **[TBD, O-34]** |
| **R302, R304, C305, C306** | Split feedback: DC accuracy from after Riso, AC stability from the op-amp output | Riso alone would add a load-dependent error | Standard capacitive-load circuit **[Practice; values TBD]** |
| **C304** 100 nF | Op-amp supply decoupling (P1) | – | – |
| **C310–C313** | One capacitor at each VREFHI pin | **Each conversion draws a burst of charge from VREFHI;** without a local cap the reference dips mid-conversion and the result is wrong | 2.2 µF (12-bit mode) or 22 µF (16-bit mode) **[PM 13.2, O-32]** |
| **C314** | REF_3V0 output cap | – | **[TBD]** |
| **R343–R357, C343–C357** (×12 pairs: 51 Ω + 2.2 nF) | RC filter at each J1 analog input (P4) | Signals that crossed a connector carry noise; the ADC's sampling gulp disturbs the reading; a power-board fault could push current into the pin | Starting values (~1.4 MHz corner). Final size depends on the ADC's acquisition time **[PM 12.1]** |
| **R320** 10 k | Pull-up for PS_ID | – | With the power board's ID resistor it forms a divider (P5). The voltage tells firmware **which** power stage is attached. Pulled up to REF_3V0 so the reading doesn't depend on the 3.3 V rail **[PM 9A]** |
| **R321/R322, R323/R324 + C321, C323** | Rail monitors: 5 V → 2.02 V, 3.3 V → 1.65 V (P5) + cap (P4) | Firmware can't detect a sagging supply | Ratios keep the reading inside 0–3.0 V |
| **R325, R326 + TP301–TP303** | DAC test outputs: firmware writes any internal variable (rotor angle, current) to a pin you can scope | Debugging FOC means guessing | 100 Ω protects the DAC output from probe capacitance and accidental shorts (P3) **[PM 12.6]** |

---

## 5. Comms (4xx): talking to the outside world

| Part | What it does | Without it | Why this value / part |
|---|---|---|---|
| **U401** CAN transceiver (TCAN334 candidate) | Converts the MCU's CAN logic signals to the differential CANH/CANL bus (P9) | The MCU's pins can't drive a CAN bus, and a bus fault would hit the MCU directly | 3.3 V supply version, so no level shifting **[PM 9]** |
| **C401** 100 nF | Decoupling (P1) | – | – |
| **L401** common-mode choke (optional) | Blocks noise that appears equally on both CAN wires (common-mode), while passing the real signal (the difference between them) | Worse EMC: noise in and radiation out | Optional; R402/R403 0 Ω links bypass it if not fitted **[Practice]** |
| **D401** CAN TVS | Clamps surges and ESD on the CAN cable (P6) | A static zap on the connector kills the transceiver | Must suit CAN levels **[TBD]** |
| **R401** 120 Ω + **JP401** | Bus termination (P8) | Reflections corrupt CAN frames | A CAN bus is terminated at its **two physical ends** only, so it's a jumper: fit it if this board is at an end |
| **J401** | CAN connector | – | **[TBD]** |
| **R404, R405** 100 Ω | Series resistors on the UART lines (P3) | An exposed header pin connected to the wrong thing, or zapped, damages the MCU pin | – |
| **J402** | Debug UART header (also an SCI boot path) | – | Placeholder until the USB-UART decision |

---

## 6. Position (5xx): knowing where the rotor is

**Why this sheet exists:** field-oriented control needs the rotor's angle. Halls give a coarse angle (six steps per electrical turn) that works from standstill; an encoder gives a precise angle. Both arrive on a cable from the motor, the noisiest place in the system.

| Part | What it does | Without it | Why this value / part |
|---|---|---|---|
| **J501** Hall connector | +5V, GND, A, B, C from the motor | – | **[TBD]** |
| **F501** PTC | Current-limits the Hall supply (P7) | A pinched motor cable shorts +5V and browns out the whole board | Sized above the Halls' current (~30 mA) **[TBD]** |
| **D501** ESD array | Protects the three Hall lines (P6) | – | – |
| **R501–R503** 4.7 k | Pull-ups (P2) | Most Hall sensors are open-collector: they only pull low, so without a pull-up the line never goes high | **To 3.3 V, not 5 V:** the signal then arrives at MCU-safe levels with no level-shifting stage |
| **R504–R506 + C501–C503** (1 k, 1 nF) | RC filter (P4) | Motor switching noise couples into the cable; a false edge looks like a rotor step, which corrupts the angle and speed | ~160 kHz corner, far above the ~500 Hz Hall rate **[PM 3]** |
| **R510–R512** (DNP) | Divider footprints for 5 V push-pull Halls (P5) | – | Fitted only if a motor has push-pull 5 V Hall outputs |
| **J502** encoder connector | +5V, GND, A±, B±, Z± | – | **[TBD]** |
| **F502** PTC | Current-limits the encoder supply (P7) | Same as F501 | Encoders draw more, ~150 mA **[TBD]** |
| **D502** ESD array | Protects the six encoder lines (P6) | – | – |
| **R520–R522** 120 Ω | Termination across each differential pair (P8) | Reflections at high count rates cause miscounts | Matches twisted-pair impedance |
| **U501** AM26LV32 RS-422 receiver | Turns each A+/A− pair into one clean 3.3 V signal (P9) | The MCU can't read differential signals; noise picked up equally on both wires would get through | Differential signalling rejects common-mode noise. 3.3 V supply, but accepts 5 V inputs **[PM 5]** |
| **C510** 100 nF | Decoupling (P1) | – | – |

---

## 7. J1_Interface (6xx): the contract with the power board

**Why this sheet exists:** J1 is the only connection to a swappable power board. Three rules shape everything here **[PM 0A]**:

- The control board must **survive any power board,** even a faulty one.
- Nothing may push voltage into the MCU's pins before the MCU is powered.
- Every J1 pin must be wired to a real MCU pin, or it can't be used later.

| Part | What it does | Without it | Why this value / part |
|---|---|---|---|
| **J601** 64-position connector | All control ↔ power board signals | – | Part **[TBD, O-01]**; position map in **[PM 9A.3]**. About 1 GND per 2 signals, so every fast signal has a return path right beside it |
| **R6nn** series resistors (×24) | One on every digital J1 signal (P3) | Ringing across the connector; fault current into MCU pins | **33 Ω** on outputs (damping); **R609 on SD_CLK_OUT is the 20 MHz clock's source termination and must sit at the MCU**; **0 Ω** on the SD returns (the power board already has 33 Ω; the 0 Ω is a tuning point); **100 Ω** on slow inputs (more fault protection) |
| **TP6nn** test pads (×36) | A probe point on every J1 signal (P10) | Debugging the interface means probing connector pins | – |
| **R670** 10 k | PS_nFAULT pull-up (P2) | The fault line is open-drain; with a power board that doesn't use it, it would float and could trip the PWM randomly | – |
| **R671** 10 k | PS_nPRESENT pull-up (P2) | – | The power board ties this pin to GND, so **high = no power board**. Firmware checks it before powering anything |
| **R672** 10 k | SPI_nCS pull-up (P2) | A floating chip-select can select a device during reset and clock garbage into it | – |
| **R673, R674** 4.7 k | I2C pull-ups (P2) | I2C doesn't work at all; it's open-drain by specification | – |
| **R675–R681** (DNP) | Optional pull-downs on the PWM and brake lines at the MCU side (P2) | – | The **real** pull-downs are on the power board, so it's safe unplugged. These are only for bring-up with J1 open |
| **R682** 10 k | PS_PWR_EN pull-down (P2) | During reset the enable floats, and the power board could power up before firmware is ready | Keeps the power board **off** until firmware turns it on |
| **U601, U602** TPS2553 load switches | Switch and current-limit +3V3_PS and +5V_PS to the power board | (1) a shorted power board drags down the MCU's own 3.3 V, so the MCU browns out with a motor running; (2) the power board's isolator outputs could drive the MCU's pins before it's powered, which the datasheet forbids; (3) firmware couldn't check *which* board is attached before powering it | Adjustable current limit, enable pin, fault flag, SOT-23-6 **[PM 10B O-09]** |
| **R683, R684** | Current-limit setting resistors | – | From the TPS2553 datasheet equation: targets ~300 mA (3.3 V) and ~1.2 A (5 V) **[TBD]** |
| **C670–C673** | Input and output caps for the switches (P1) | Switch instability, input dips at turn-on | From its datasheet **[TBD]** |
| **R685** 10 k | PS_nOC pull-up (P2) | – | Both switches' FAULT outputs are open-drain and share this line (wire-OR) |

---

## 8. Power board (planned): what each part will be for

Not drawn yet (it waits on 10.11, O-28 and O-29), but the list of parts is clear. Hot side = connected to the high-voltage bus; cold side = connected to the control board.

| Part (per board) | What it does | Without it | Why this part |
|---|---|---|---|
| **MOSFETs ×6** (or GaN/SiC) | Three half-bridges: each connects a motor phase to +Vbus or to DC− | – | Voltage class set by the bus: ~600 V class for 270 V **[PM 10B O-05 sizing]** |
| **DC bus capacitors** | Store energy right at the switches and supply the current pulses each PWM edge demands | The bus voltage collapses at each switching edge, causing huge ringing and EMI | Sized for ripple current and voltage **[TBD]** |
| **UCC21520 ×3** gate drivers | Take 3.3 V PWM from the cold side, carry it **across an isolation barrier**, and drive each MOSFET gate with amps of current | The MCU can't drive a gate sitting at 270 V, nor switch it quickly | Isolation built in; DIS pin; hardware dead-time; under-voltage lockout **[PM 4A]** |
| **Gate resistors** | Set how fast each MOSFET switches | Too fast: ringing and EMI. Too slow: switching losses | Tuned on the bench **[Practice]** |
| **DT resistor** (per driver) | Sets a minimum dead time in hardware | If firmware misconfigures the dead time, high and low switches conduct together and short the bus | Backup to ePWM dead-band **[PM 4A]** |
| **Bootstrap diode + capacitor** (per phase) | Creates the high-side gate supply, which floats with the switch node | The high-side driver has no supply | Standard half-bridge technique **[PM 4A]** |
| **Gate-drive supply** (12 V) | Powers the drivers' output sides | – | Topology open: decision 10.11, options A/B/C **[PM 10B]** |
| **Shunt resistors ×3** (~6 mΩ, 4-terminal) | Turn phase current into a small voltage (±50 mV) | No current measurement, so no FOC and no overcurrent protection | Inline (in the phase wire) so current is seen at all times; 4-terminal for accuracy **[PM 12.0, O-05 sizing]** |
| **AMC0x06M05 ΔΣ modulators ×4** | Measure shunt voltage (and Vbus) across the isolation barrier, as a 1-bit stream to the MCU's SDFM | No isolated, low-noise primary current measurement | ±50 mV input matches the shunts; external clock keeps it synchronous **[PM 6]** |
| **AMC0x02R isolated amps ×3** | Second, independent current measurement into the ADC path | No redundancy, and no comparator-based hardware trip | Shares the same shunt; ratiometric output tracks REF_3V0 **[PM 12.1]** |
| **AMC0x11R isolated amps ×5** | Phase voltages ×3, Vbus, NTC temperature, across the barrier | No sensorless observer input, no bus-voltage compensation, no over-temperature protection | High-impedance input suits resistor dividers **[PM 12.2–12.4]** |
| **High-voltage dividers** | Scale the bus and phase voltages to ≤ 2.25 V (P5) | – | Several series resistors, each within its voltage rating **[PM 12.2]** |
| **NTC thermistor + resistor** | Heatsink temperature | Overheating goes unnoticed | **[PM 12.4]** |
| **LMK1C1106** clock buffer | Splits the 20 MHz SD clock to 4 modulators plus a return to the MCU | One MCU pin can't cleanly drive five loads | 6 outputs: 4 + return + 1 spare; low skew **[PM 10B O-12]** |
| **Hot-side LDOs** | 5 V for each phase's sensors from its bootstrap rail, and for the DC-side amps | Sensors unpowered | **[PM 10B O-07]** |
| **PWM pull-downs ×6, BRAKE pull-down, DRV_DIS pull-up** | Keep every switch **off** when J1 is unplugged or the MCU is in reset (P2) | A floating PWM input could turn on both switches of a leg and short the bus | On the power board so it's safe on its own **[PM 0A rule 1]** |
| **PS_ID resistor, PS_nPRESENT tie** | Identify the board to firmware | Firmware would have to assume shunt values and limits | **[PM 9A]** |

---

## 9. Gaps this walkthrough exposes

Entries marked **[TBD]** are waiting on a part choice. The ones that change *why* a part exists, not just its value:

- **O-20:** input supply. Sets F101, Q101, D101 and U101.
- **10.11:** gate-drive supply feed. Decides whether the power board needs isolated DC/DCs.
- **O-34:** reference op-amp. Sets the stability network.
- **Debug UART:** a header (J402) or a USB-UART chip.

## 10. Revision log

| Rev | Date | Change |
|---|---|---|
| v0.1 | 2026-10-26 | Created from the plaintext schematics doc v0.1 and pin-map doc v1.7: ten patterns, every control-board part, planned power-board parts |
