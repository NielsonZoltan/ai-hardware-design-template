# Simulation examples

Simulations run with **KiCad's own ngspice** (no extra install: standard-library Python + KiCad). Copy the folder into `hardware/<BOARD>/sim/` and adapt.

| Example | Method | Source |
|---|---|---|
| `adc_ref_buffer_stability/` | Op-amp reference buffer driving large ceramic caps: AC (Bode, phase margin) and step response, sweeping the isolation resistor (R_ISO) and cap ESR. Same method fits any amplifier driving a capacitive load | Series-Infra `sim/vrefhi_buffer/` @ cf05a56 (paths and refs inside are Series-M's) |

Rules carried over: vendor SPICE models are fetched by the run script, not committed (copyright); raw outputs regenerate and stay out of git; results are summarised in a `results.md` with the plots.
