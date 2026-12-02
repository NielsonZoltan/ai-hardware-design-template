# <BOARD>: Scope and Decisions (v0.1, draft)

**What it is:** one paragraph. What the board does, the key IC(s) and package(s), where it sits in the system.

**This doc records only what's specific to this board.** Shared facts live in: <standard / shared docs>. Datasheet facts with citations: `<BOARD> - Datasheet Facts.md`. Pin list: `<pinlist>.csv` (N/N pins, checked against the pinout figure).

Decision IDs for this board: **XX-nn**. Open items: **O-nn**.

---

## 1. Requirements (with numbers)

| Requirement | Value | Source |
|---|---|---|
| Input voltage | | |
| Rails and max currents | | datasheet § |
| Operating ambient | e.g. −40 to 85 °C | |
| Size / outline / layers | | |
| Interfaces (connectors, edge, buses) | | |
| Fab / assembly / reflow cycles | | |

## 2. Boundary

| On this board | Not on this board (and where it goes) |
|---|---|
| | |

**Rule:** a part goes on this board if <criterion>.

## 3. Datasheet pass (before reusing any circuit)

| Topic | Requirement found | Section | How the design meets it |
|---|---|---|---|
| Supply sequencing / ramp limits | | | |
| Supervisor / power-on reset | | | |
| Minimum load | | | |
| Clock input type, edge-rate limit | | | |
| ROM bootloader clock assumptions | | | |
| Boot straps | | | |
| ADC reference | | | |
| Debug connector / pulls | | | |

## 4. Blocks

One section per block (power, clock, reset, debug, I/O…): circuit summary, why, decision IDs.

## 5. Decisions

| ID | Decision | Status | Who / date |
|---|---|---|---|
| XX-01 | | Proposed / **Approved** / Superseded by XX-nn | |

## 6. Open items

| ID | Question | Why it matters | How to close / where to look | Blocks |
|---|---|---|---|---|
| O-01 | | | | |

## 7. Parts and stock

Working parts list lives in `<BOARD>_mpn.csv` (with stock-check dates). Reel count: N reels (N passive) on <date>.

## 8. Next steps

| # | Step | Owner (You / Agent / External) |
|---|---|---|
| 1 | | |

## 9. Rev-2 list

Deviations accepted for this rev, consolidations, fixes.

## Revision log

|Version|Date|Change|
|---|---|---|
|v0.1| | First draft |
