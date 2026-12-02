# <BOARD>: Plaintext Schematic (v0.1)

**Source of truth for connectivity.** KiCad sheets are generated from (or checked against) this file. A sheet is done when: ERC 0 errors, render reviewed, netlist diff = 0.

**Refdes ranges:** 1xx Power · 2xx Main IC · 3xx <..> · 4xx Debug · 5xx Connectors/Edge

**Passive set:** caps <100 nF, 10 µF, …>; resistors <0 Ω, 22 Ω, 10 k, 100 k, …>. One footprint per value. A value outside the set needs a reason in its row.

**Net naming:** IC pin primary names or functions; never an IC power-pin name (`VDDA`, `VSSA`); no `[ ]`.

---

## Sheet 1: Power (1xx)

```
ASCII sketch of the block (optional but useful for review)
```

### Parts

One row per part (no ranges like C101–104: generators break on them).

| Ref | Value | Footprint | MPN | Why (one line) |
|---|---|---|---|---|
| U101 | | | | |
| C101 | 10 µF | 0603 | | LDO input cap, DS ≥ 1 µF |

### Netlist

```
NET +3V3: U101.5, C102.1, ...
NET GND:  U101.3, C101.2, C102.2, ...
```

## Sheet 2: <Main IC> (2xx)

(same structure)

## Revision log

|Version|Date|Change|
|---|---|---|
