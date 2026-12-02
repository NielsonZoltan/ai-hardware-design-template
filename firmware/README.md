# Bring-up and test firmware

Plan it in Phase 4 (before boards arrive), alongside the Bring-up Plan. Pattern from Board-M-F28386D (`Board-M-F28386D`, `firmware/series_test`, commits 91cd097 → 6ae65ab).

## Per-board self-test (one image)

Reports through a struct (`test`) read in the debugger's Expressions window, so it needs no UART.

| Check | How | Field |
|---|---|---|
| Clock | Measure the external clock against the internal oscillator (clock-compare peripheral, e.g. C2000 DCC); fall back to the internal oscillator and carry on | `xtalOk`, `pllOk` |
| Shorts on every I/O | Pull-up on every pin; check none reads low (short to GND); drive each low in turn — it must read low (else shorted to a supply) and no other pin may follow (bridge) | `nStuckLow`, `nNoDrive`, `nShorts` + lists |
| Analog | Scan every ADC input + die temperature | `adcVolts[]`, `tempC` |
| Summary | | `done`, `pass` |

**Modes** (write `test.mode` from the debugger): idle / rerun; all I/O toggling (find **opens** with a scope probe — a short test can't); walk one pin at a time; continuous ADC + raw clock on a clock-out pin for a frequency counter. Modes that drive pins are for bare boards only.

Build the pin list from the repo's pin CSV (the same one the edge map / bring-up checklist come from), not by hand. A script can seed the IDE's pin config from that CSV (Series-M: `firmware/series_test/tools/add_edge_gpios_to_syscfg.py`).

**Toggle all pins with port-mask register writes** (one SET/CLEAR per port), not a per-pin driver call in a loop: 97 driverlib calls took ~75 µs; 5 register writes took nanoseconds.

## Debug setup lessons

- Keep the target config (`.ccxml` or equivalent) in the repo. Connection names in launch files must match it exactly.
- Multi-core parts: connect and load one core first. If the launch doesn't load, load the program manually.
- Use the vendor's device-init path (e.g. SysConfig Device Support + `Device_init()`); a hand-copied `device.h` with the wrong crystal frequency silently wins.
- **Disconnect before unplugging the probe.** A stale debug server process (`DSLite.exe`) holds the probe afterwards (error -215); end it.
- "Pin is dead / flat 3.3 V" after load: check the CPU isn't halted or sitting at a breakpoint first.
- Optimised builds: lines merge, variables are "optimized out", flash breakpoints use the limited hardware ones. Per-file optimisation overrides in the project beat the project-level setting.

## Measurement lessons

- **Scope aliasing:** at ms/div a cheap scope samples at kS/s, and a MHz clock appears as a slow "sine" (beat with the scope's timebase). Check the actual sample rate; view clocks at ns/div.
- **Ringing on fast edges is usually the probe's ground lead.** Use a spring ground tip; the bandwidth limit hides it but doesn't fix it.
- **Compensate ×10 probes** on the scope's calibration square wave, per probe + channel pair.
- Reset the scope's measurement statistics between tests.
- Fine-pitch pads: a slipping probe tip can short neighbours (one debugger dropout was blamed on that).
