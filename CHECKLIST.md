# Project Checklist: <PROJECT NAME>

Copy this file into the new repo and tick items as you go. Each phase ends with a **gate**: the conditions to move on. Items marked 🤖 are good to hand to an agent; ⚑ items need a person's decision or hands.

## Project header

| Field | Value |
|---|---|
| Project / board(s) | |
| Owner (decides) | |
| Reviewers | |
| Decision prefix | `XX-` (one per board; series-wide decisions get their own prefix) |
| Operating ambient | e.g. −40 to 85 °C (gives the temperature rule a number) |
| Fab / assembly | e.g. JLCPCB 4-layer, in-house LumenPnP + reflow oven |
| Solder / reflow cycles | e.g. SAC305, 2 cycles (module + carrier) |
| Target dates | scope freeze / order / bring-up |

---

## Phase 0 · Intake and setup

- [ ] Repo created from this template, private, **not** on a synced drive ⚑
- [ ] `.gitattributes` in place (LF line endings, CAD binaries marked binary) before the first CAD file
- [ ] Shared infra submodule added (if any), lib tables point into it
- [ ] Tool versions recorded in `CLAUDE.md`: KiCad, MCP server commit, CCS/IDE, target-machine software (PnP host etc.)
- [ ] 🤖 Prior-art search: existing reference designs, eval boards, app notes, open-source projects. Summarise in the scope doc before building anything
- [ ] Datasheet index started (`docs/datasheets/README.md`): doc number + revision for every key part

**Gate 0:** repo builds/opens on a second machine from the README alone.

## Phase 1 · Scoping

- [ ] Scope doc written from `docs/templates/Scope and Decisions.md`: boundary (what's on this board, what isn't, and why)
- [ ] Requirements with numbers: input range, rails and currents, ambient, interfaces, size, layer count
- [ ] Fab and assembly requirements chosen and recorded (scope doc Section 1, link + date of the fab's capability page): layer count, min track/space, via sizes, copper-to-edge, special processes (castellation, impedance, finish), max voltage between nets. Price thresholds (via hole, track/space) come from trying the options on the fab's quote form, not its help text (LEARNINGS P24). These become the board setup and `.kicad_dru` rules in Phase 3; nothing about them is pre-set in the template
- [ ] 🤖 **Datasheet pass before any circuit reuse**, for each key IC: supply sequencing, slew/ramp limits, supervisor/reset requirement, minimum load, clock input type and limits, **ROM bootloader clock assumptions**, boot strapping, analog reference, debug pins. Facts go in a Datasheet Facts doc with section citations
- [ ] Pin list CSV built from the datasheet, every package pin appears exactly once (check against the pinout figure)
- [ ] Decisions numbered `XX-01…` with status (Proposed / Approved / Superseded), date and who approved ⚑
- [ ] Open items numbered `O-01…`: why it matters, how to close it, where to look, what it blocks
- [ ] Interfaces to other boards defined by net name; net names identical on both sides
- [ ] 🤖 **Stock check #1** on every non-passive; record the date. Avoid NRND / single-source / zero-stock
- [ ] Location of anything that could live on either side of an interface (references, protection, filters) decided now, not after the schematic
- [ ] **Copper weights and stack-up picked from the fab's published options** (outer / inner oz, named stack-up, e.g. JLC06161H-3313), with the source page and date. Inner copper weight is chosen from the power-net currents (Phase 3 current check), and impedance widths come from this stack-up, not a guess. *(standard, from Board-M-STM32N6 MN-34 / MN-35, 2026-11-24)*

**Gate 1:** owner approves the decision list (terse yes/no per ID); no open item blocks the schematic.

## Phase 2 · Schematic

- [ ] Sheet style agreed with the owner: hierarchical sub-sheets, or one page with titled boxes ⚑
- [ ] Plaintext schematic written (sheets generated with `tools/gen_sheet_from_plaintext.py`; parts table with a one-line *why* per part, exact netlist per sheet). Reuse proven blocks verbatim
- [ ] Passives chosen from the **project passive set**; one footprint per value; round onto values already on the BOM. Run the reel-count check (`tools/bom_reels.py`) ⚑
- [ ] Every vendor symbol/footprint pin-checked against the datasheet (pin types, exposed pad paste, pad sizes vs. land pattern drawing). Fixes live in `tools/build_lib.py`, not in edited outputs
- [ ] Net names: from the IC pin's primary name or the function, never an IC **power-pin name** (`VDDA`, `VSSA`…) and no bus syntax (`[ ]`)
- [ ] KiCad project created fresh with `python tools/new_board.py <folder> --name "<Board>" --prefix XX` (new root UUID, lib tables, docs from the templates). **Never copy another board's `.kicad_pro`** (it carries the root-sheet UUID)
- [ ] `git commit` before every agent editing batch 🤖
- [ ] Per sheet: **ERC 0 errors** → **render reviewed by a person** ⚑ → **netlist diff vs plaintext = 0** (`tools/netlist_diff.py`) 🤖. A sheet isn't done until all three pass
- [ ] Cosmetic passes (moving labels, arranging) bracketed by netlist exports: diff must stay 0. The engineer's hand passes are committed as their own checkpoint, and parts/values/footprints/nets compared before anything derived (board, BOM) is reused
- [ ] **Final label pass** once the engineer says the arrangement is done (not before: it overwrites working colours): `python tools/label_style.py --board hardware/<BOARD> --legend X Y` colours global labels by net group and shapes them by direction from the main chip, with a colour key; groups and directions in `[schematic.labels]`. Netlist diff stays 0 🤖
- [ ] Merging or flattening sheets only by script (UUIDs and refs kept, instance paths rewritten); check local-label collisions first, then diff 0 and no duplicate refs/UUIDs 🤖
- [ ] MPNs written into the schematic from the MPN CSV; dielectric (X7R/C0G), voltage and temperature rating checked on every line
- [ ] 🤖 **In-board docs** *(standard since 2026-11-30)*: `apply_mpn.py` with `[mpn] fields` (DigiKey PN, Stock @ date, Notes = the P-/decision ID and any fit warning) and `[mpn.datasheets]` (Datasheet field → `${NZ_DATASHEETS}/<store path>`; every PC defines `NZ_DATASHEETS` in KiCad > Configure Paths, else ERC shows unresolved_variable). Risky parts (DNP-with-a-catch, voltage-limited pins, margin-critical diodes) get their own MPN row so the warning sits on that part. A short **power-tree note** on the schematic page (source → regulator → rail → balls, with decision IDs). `[release] bom_fields` adds the fields as BOM columns

- [ ] 🤖 **Datasheet audit at Gate 2, by independent reviewers, not before fab** *(standard; Board-M-STM32N6 found 4 datasheet violations the night before fab, LEARNINGS P16)*. Three read-only passes against the PDFs, each verdict cited (doc, page/table):
  1. **MCU connections:** every ball/pin vs the pinout table; decoupling per supply vs the hardware app note **and vs the vendor's eval-board schematics** (bulk per supply-ball pair, series filter parts, bulk values the app note leaves at the minimum; Board-M-STM32N6 found three after routing, MN-45e/f/g); unused-peripheral pin rules (e.g. USB DP/DM to VSS); reset pin cap limit; boot pins and **every pin the boot ROM drives in any boot mode** (no PWM / enable there); oscillator domain and levels; errata.
  2. **Every other part:** pinout and footprint pad numbering vs the package drawing; ratings where used (VIN, dropout, divider maths, inductor Isat vs current limit, TVS standoff); required external parts; **manufacturer land pattern vs the footprint** (generic KiCad footprints are often not the maker's); the datasheet actually stored is for the exact ordered part (e.g. -Q1 / PD variants).
  3. **Sources:** each decision / limit is cited-and-correct, an owner decision with name + date, or marked Suggested (not verified); list the unverified ones that could break function.
  4. **Margins across temperature** for any trick that eats a logic level (a diode in a reset line, a divider into a 1.8 V input): worst-case drop at the cold corner vs the receiver's VIL/VIH, with the datasheet figure cited (Board-M-STM32N6 MN-45d).
  Fix or decide every finding as a numbered decision before layout starts.
- [ ] 🤖 **BOM built and stock-checked at Gate 2** (`bom_check.py`: one row per distinct part, stock for the build quantity, lifecycle, package vs footprint) *(standard)*. Re-run at Phase 4.

**Gate 2:** all sheets ERC 0 / diff 0 / reviewed; BOM has an MPN on every line; reel count accepted; datasheet-audit findings fixed or decided; BOM in stock for the build.

## Phase 3 · Layout

- [ ] This board's own Layout Guide written **before** placement (not a copy of the last board's): stack-up, MCU pin-side table and analog corner, block rules on this board's pins, release checklist with numeric pad-to-pad targets. If the stack-up changes later, update the guide in the same commit
- [ ] Every "X next to Y" rule in the guide is a weighted pair in the placement config; net names in it checked against the current netlist (wired nets get auto names) 🤖
- [ ] Board size from a placement study at 2–3 sizes (overlap, ratsnest, where the largest part lands), recorded as a table with the decision 🤖
- [ ] 🤖 Early DRC on the first placed board (catches vendor-footprint copper shorts long before release)
- [ ] Board setup (stack-up, net classes, track/space, vias) and `<board>.kicad_dru` written from the Phase 1 fab requirements, with margin; every script reads rules from the board, never hard-codes them
- [ ] Placement priority: switching hot loops → analog/reference → clock → decoupling at pins → rest; parts grouped by **electrical pairing** (ESD cap with its array, cap with its pin), not by sheet
- [ ] Keepouts around switch nodes for analog nets, on every layer
- [ ] 🤖 **Current check before routing power** (`current_check.py`, `[pcb.currents]` from the datasheets' maximum supply currents): widths per layer and copper weight, vias per transition, IR drop to the farthest pin. Plan parallel layers early: widening in a BGA escape late is hard *(standard)*. Pass/fail: IPC-2221B shown, an IPC-2152-style reading may be accepted as a recorded decision.
- [ ] 🤖 **Fast nets: impedance and reference plane** *(standard since 2026-12-02)*: compute the width for the target Z0 from the chosen stack-up before routing (`tools/impedance.py`); after routing, re-check Z0 on the layers the traces actually use (P22), and check solid GND on the adjacent layer under the fast traces (`tools/ref_check.py`, `[pcb.ref_check]`). Short gaps in via fields are normal; a long gap under a clock is not.
- [ ] Proximity / crosstalk spacing (analog vs PWM and clocks, clock spacing, reset lines) checked as a **post-route study**: route with the fab/series rules, then run `tools/proximity_check.py` (rules in `[pcb.proximity]`, picture from `prox_map.py`), fix by moving or re-routing, log what's accepted. Never as live DRC rules (they make routing much harder and flood DRC)
- [ ] Placement (`tools/TOOLS.md` pipeline: `pcb_from_netlist` → `place` → `fixup_placement` → `layout_score`): annealing for rough regions → priority-ordered fix-up of the critical parts → **score script** against the release checklist (compare seeds by the score, not the annealer's cost) → engineer's hand pass → re-score 🤖
- [ ] ESD channels assigned so each array's pins are adjacent on its connector
- [ ] Routing: rough automation (fan-out, autorouter on inner layers) then hand cleanup. Treat the scripts as a rough start
- [ ] Fiducials (3), tooling holes, panel if needed (castellations need routed edges; tabs/mouse bites; no copper in tab corners)
- [ ] Silkscreen: refdes legible, **pin-1 / polarity marks visible after placement**, diode bands unambiguous
- [ ] **Board stamp** on the back silk with the other labels: text `${RELEASE_TAG}  ${GIT_HASH}  ${RELEASE_DATE}`; give the three placeholder values in the project's Text Variables. `release.py` fills the real values at plot time (the board never carries a stale hash)
- [ ] **Fab-notes layer** (User.Comments): stack-up name, layer order, controlled-impedance widths / gaps per net class, copper weights, finish, via filling / tenting notes. Refresh it at Gate 3 from the design rules; plotted with the Gerbers via `[release] extra_layers = ["User.Comments"]`
- [ ] Release checklist in the Layout Guide filled with measured pad-to-pad distances ⚑
- [ ] DRC: `kicad-cli pcb drc --refill-zones --schematic-parity` → 0 errors, 0 unconnected, 0 parity. "Update PCB from Schematic" shows no changes

**Gate 3:** DRC clean, release checklist signed, a person has reviewed layout intent (DRC 0 ≠ ready to build).

## Phase 4 · Release and order

- [ ] 🤖 **Stock check #2** right before ordering; substitutes checked for dielectric, voltage, temperature, **reflow-cycle limits**, footprint
- [ ] Reel count re-run on the final BOM
- [ ] 🤖 **DNP flags:** every part the docs call DNP has the symbol's `(dnp yes)` flag (`sync_sheet.py` sets it), else it lands in the release BOM / CPL (P21)
- [ ] 🤖 DigiKey order list from the checked BOM: `bom_check.py <board>_mpn_checked.csv --digikey-list <out>.csv --dnp <refs>` (per-assembly quantity, attrition % on passives, default 20); set **Assemblies** in the DigiKey list. Never add to cart automatically *(standard)*
- [ ] Bring-up Plan written from the template (needs the schematic values; write it now, not when boards arrive)
- [ ] Test firmware planned: clock check, GPIO short/open test, ADC scan, current at halt vs run
- [ ] Release tagged in git (`git tag -a <board>-rev1 -m ...`) ⚑
- [ ] 🤖 `python tools/release.py --board hardware/<BOARD>`: refuses unless the board is committed and tagged and ERC/DRC errors are 0 and unconnected/parity are 0 **at any severity** (KiCad reports a missing footprint as a warning); writes Gerbers + drill (zipped), BOM, CPL, PDF, STEP and a MANIFEST (commit, KiCad version, gates, hashes). Check the Gerbers in a viewer; set fab options (castellated holes, impedance, finish) at the order
- [ ] Outputs folder copied to the shared drive under the tag name ⚑
- [ ] Order placed; order CSV (what was actually bought, incl. substitutions) committed

**Gate 4:** tag exists, outputs archived, order CSV in the repo.

## Phase 5 · Assembly

- [ ] Paste alloy confirmed from the jar / part number before choosing a profile; profile verified with a thermocouple on a scrap board
- [ ] PnP job built from what was **ordered**, not the BOM. Short cut tape and fine-pitch parts planned as hand-place
- [ ] Target machine's tool version recorded; generated configs tested against that version. Config merges: backup, never overwrite existing entries, `--undo`, app closed, dry run on a copy
- [ ] Fiducials taught on the machine; board Z **measured**, not computed
- [ ] Dry run without paste; check pin-1 and polarity of every part on the first pick ⚑
- [ ] Hand-place fine-pitch parts first and inspect under magnification before the machine runs
- [ ] Handoff/State README updated whenever the machine state changes

**Gate 5:** boards reflowed; visual/microscope inspection logged in the ELN.

## Phase 6 · Bring-up

- [ ] Follow the Bring-up Plan in order; **stop at the first failure**
- [ ] Before power: visual, rail-to-GND resistance, rail-to-rail resistance
- [ ] First power current-limited; record current in reset/halted and running
- [ ] Sequencing captured on the scope (rise times, rail voltages at reset edges)
- [ ] Clock verified (frequency, edges, ppm); debugger connects; flash boot verified after power cycle (boot straps checked first)
- [ ] Every I/O exercised (toggle-test firmware + checklist generated from the pin CSV)
- [ ] ELN entry every hands-on day; reviewed by the person who did the work ⚑
- [ ] Per-board test for every board after the first; results logged in the plan's log table

**Gate 6:** all plan steps pass or have a logged deviation with a decision ID.

## Phase 7 · Rev close-out

- [ ] Lessons doc written: each lesson → the rule, tool or checklist item that prevents it next time
- [ ] Rules that apply beyond this project pushed to the shared standard / this template's `LEARNINGS.md` and `CHECKLIST.md`
- [ ] Rev-2 list (consolidations, fixes, deviations to remove) in the scope doc
- [ ] Docs match as-built (stack-up, values, substitutions)
