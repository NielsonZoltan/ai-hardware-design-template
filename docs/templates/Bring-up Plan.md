# <BOARD>: Bring-up Plan (v0.1)

**Purpose:** the order to power, test and program the first boards. Each step has a pass criterion. **Stop at the first failure**: later steps assume earlier ones passed. Write this before the boards arrive.

**You need:** current-limited bench supply, DMM, scope (≥ 100 MHz, ×10 probes, ground springs), debug probe + cables, PC with <IDE>, microscope.

**Values come from:** plaintext schematic v<..>, datasheets <doc numbers>.

---

## 0. Before power

| # | Check | Pass |
|---|---|---|
| 0.1 | Microscope: fine-pitch leads (corners), polarity of diodes/LEDs/TVS, pin-1 of every IC | No bridges, all oriented right |
| 0.2 | Resistance each rail → GND | No short (> ~100 Ω, climbing as caps charge) |
| 0.3 | Resistance rail ↔ rail | Not shorted |
| 0.4 | Boot strap resistors present and correct | Matches schematic |

## 1. First power (current-limited)

| # | Step | Pass |
|---|---|---|
| 1.1 | <V>, limit <low mA>, nothing connected | No limit hit |
| 1.2 | Each rail at its output cap | Nominal ± tolerance (show the math) |
| 1.3 | Current with the MCU held in reset | <expected range from DS> |
| 1.4 | Raise the limit | Steady, no oscillation |

## 2. Sequencing (scope)
Power-up order, rise times, rail voltages when reset releases; same on power-down.

## 3. Clock
Frequency, swing, duty, edge rates vs. the input's limit, ppm error.

## 4. Programming and debug
Probe connects; load blink; reset via probe; flash program and boot after power cycle.

## 5. I/O and analog
Toggle-test firmware on every I/O (checklist generated from the pin CSV); known voltage into ADC inputs.

## 6. Thermal and steady-state current
Full-speed current (feeds the power budget); regulator temperatures.

## Per-board test (every board after the first)
Steps 0, 1.1–1.3, then the test firmware (`firmware/<test>`): clock check, GPIO short test, ADC scan. Opens need the toggle test + probe.

## Bring-up log

|Date|Board #|Step|Result|By|
|---|---|---|---|---|

## Revision log

|Version|Date|Change|
|---|---|---|
