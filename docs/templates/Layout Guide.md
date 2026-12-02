# <BOARD>: Layout Guide (v0.1)

**What this is:** layout rules block by block, each with its reason and source, plus the release checklist. **Update in the same commit as any stack-up or placement change.**

**Board:** <size>, <layers>, parts on <top/both>.

## 1. Stack-up (as built)

| Layer | Use |
|---|---|
| F.Cu | |
| In1 | |
| In2 | |
| B.Cu | |

Net classes: default <track/clearance>, vias <..>; power <..>; analog <..>. Fab capability: <link>, margin kept: <..>.

## 2. Placement priority

1. Switching hot loops (buck input caps).
2. Analog supply / reference caps and filters.
3. Clock source.
4. Decoupling at pins (own GND via each).
5. Everything else.

Pairs that must sit together (encode in the placement script): <ESD cap ↔ array, …>. **Every "next to" rule below needs a pair in the placement config and a row in Section 6**, or the placer ignores it.

## 3. Blocks

### 3.0 Main IC orientation

| IC side | Pins | What's there | Nearest edge |
|---|---|---|---|
| Left | | | |
| Bottom | | | |
| Right | | | |
| Top | | | |

Analog corner: <pins>. Switch node and clock go on the opposite side.

### 3.1 <Regulator>
Rule · reason · source (datasheet § layout example)

### 3.2 <Clock source>

## 4. Keepouts
Switch node vs. analog nets: <distance>, all layers.

## 5. Silkscreen, fab, coating
Refdes size; pin-1 and polarity marks visible after placement; fiducials ×3; panel/tabs; coating keep-outs.

## 6. Release checklist

Measured on the board before release, pad to pad, by a score script kept in the repo (re-run after every hand pass). Add one row per pair from Section 2.

| # | Check | Target | Measured | OK |
|---|---|---|---|---|
| 1 | `kicad-cli pcb drc --refill-zones --schematic-parity` | 0 / 0 / 0 | | |
| 2 | Hot loop length | < ~3 mm | | |
| 3 | Analog near/under switch node, any layer | none | | |
| 4 | Clock trace | ≲ 10 mm, no vias | | |
| 5 | Every decoupling cap has its own GND via | yes | | |
| 6 | Pin-1 / polarity silkscreen visible | yes | | |
| 7 | Update PCB from Schematic shows no changes | yes | | |

## Revision log

|Version|Date|Change|
|---|---|---|
