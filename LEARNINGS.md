# Learnings: hardware design with an AI agent

What the motor-control / Series-M projects (2026-10 to 2026-11) taught that applies to any hardware project. Each item ends with the rule it became; the rules are built into `CHECKLIST.md` and `CLAUDE.md`. Add to this file at every rev close-out.

---

## 1. Working together (engineer + agent)

| # | What happened | Rule |
|---|---|---|
| C1 | The agent over-built general tools; the engineer wanted "a good starting point" | Build the 80 % tool. Mark board-specific assumptions with `# AGENT:` comments where a person or agent must decide per board |
| C2 | The engineer was faster at some hand work (schematic wiring) than the agent's automation | Offer a handoff: commit a checked base, give per-part/per-pin steps, name the check the agent will run afterwards |
| C3 | Decisions were approved in one line ("approved on all") when presented as a numbered list | Present decisions as terse, numbered IDs with a recommendation each; record approval with name and date |
| C4 | "What's on my to-do list?" was answered best as You / Agent / External, in order | Keep a next-steps list in the scope doc split by owner |
| C5 | "Any doc say what I was thinking about for rev 2?" Intent only in chat is lost | Rationale, plans and rejected options go in docs, not chat. Docs are the log |
| C6 | The engineer relied on the agent saying what it had *not* verified ("haven't checked an actual print") | Every report separates verified from untested. In ELN entries: **Measured** vs **Suggested (Claude, not verified)** |
| C7 | Scope creep was fine once written down first | New tool or feature mid-project: write a short scope, then build |
| C8 | One-off exceptions (BOM out of date, order substitutions) were needed without breaking the normal flow | Restate the normal input, then support the exception as a real second input, not a hack |
| C9 | "Is this going to mess up the machine?" before any script touched a live config | Before anything touches real hardware or a live config: backup, dry run on a copy, undo path, state what changes |
| C10 | Printed checklists and placement maps were valued on the shop floor | Generate printable sheets for hands-on steps (bring-up, PnP loading, pin probing) |
| C11 | UX feedback came as "works, but hard to read" | Short UI text, help behind info icons, required inputs block the action they gate (e.g. no export without calibration) |
| C12 | Mid-task narrowing ("don't touch boards/", stop an untested router run) | Background agents report what they changed and what's untested when stopped |
| C13 | Agent memory doesn't move between machines | Handoff = a state README in the repo + "read X first" instruction. Push submodule and parent; report both hashes |
| C14 | Jargon (`board.toml`, pipeline steps) came up unexplained | Explain new terms on first use; a table of step → tool → status works well |
| C15 | Search for prior art was asked for before building a tool | Prior-art search is step 1 of any new tool or circuit |
| C16 | "Merge them into MCU" meant "flatten everything onto one page with boxes", not what the agent first guessed | An ambiguous structural request gets **one** multiple-choice question that states the current state, before any file is touched |
| C17 | "Is this the optimal ratsnest?" The honest answer was no: one annealing seed, and 9 of 30 layout-guide distances met | Answer quality questions with measurements, not the tool's own cost number. Say what the algorithm is (heuristic, one seed) and what it does not guarantee |
| C18 | The engineer's hand edits (schematic arranging) sat uncommitted when the agent was asked for the next step | Commit the engineer's hand work as its own checkpoint before an agent batch. Confirm it changed no connectivity (parts, values, footprints, nets) before reusing anything derived from the old file |
| C19 | A shared repo had uncommitted changes that weren't the agent's (another tool's HTML) | Commit only your own files; name the foreign ones in the report and leave them |
| C20 | Sheet style was a preference discovered late (one A2 page with titled boxes, like the previous board, instead of sub-sheets) | Ask for the sheet style (hierarchical vs one page with boxes) at the start of the schematic phase |

## 2. Process

| # | What happened | Rule |
|---|---|---|
| P1 | ERC passed but a label collision shorted two nets | **ERC 0 ≠ connected as intended.** Write the intent (plaintext schematic) first; diff the KiCad netlist against it pin for pin |
| P2 | Datasheet requirements (supervisor, slew rate, minimum load, bootloader clock) found after the design was done | Datasheet pass on supply/reset/clock/boot/reference **at scoping**, with citations, before reusing any circuit |
| P3 | One 700-line scope doc mixed facts, history and decisions | Shared facts in a standard; each board doc holds only its differences, as numbered decisions. History goes in the revision log |
| P4 | Generated outputs (library footprints) were hand-edited, then lost on rebuild | Never edit generated files; put the fix in the generator with the reason |
| P5 | Scripts hard-coded one board's paths and refs | Tools take `--board` and read a config file. Regression-test a generalized tool against the previous board's outputs, byte for byte |
| P6 | Stack-up changed late; the layout guide didn't follow | A doc that describes the design changes in the same commit as the design |
| P7 | Stock churn: parts went to zero, delisted, NRND | Stock check at scoping and before ordering; record the date per MPN |
| P8 | Substitutes slipped spec (X5R into an X7R rule; 85 °C parts in a 125 °C design) | Check dielectric, voltage, temperature and reflow-cycle rating of every substitute. State the ambient as a number |
| P9 | 28 distinct parts, 18 passives → many reels, much hand placement | Minimise distinct (value, footprint) pairs: a small passive set, one footprint per value, round onto values already used. Count reels before ordering |
| P10 | Lessons were only useful once each had a mechanism | Each lesson → a tool, template field or checklist item |
| P11 | Lab results mixed with guesses | ELN: one entry per day per topic, Measured vs Suggested, reviewed and signed by the person who did the work |
| P12 | Hand-drawn blocks got reused | Save reviewed sub-circuits as blocks; build a parametric block library by extracting proven blocks, not up front |
| P13 | Board size from the pad count (41.9 mm) didn't fit the debug header; a placement study at 41.9 / 46 / 48.3 mm settled it in one afternoon (46 mm) | Size the board by a placement study at 2–3 sizes. The largest single part (here a 13 × 9 mm header) needs one deep strip; off-centring the main IC gives it one. Record the table of sizes and results with the decision |
| P14 | The previous board's Layout Guide had a stale stack-up and the other MCU's pin numbers; reusing it as-is would have placed caps by the wrong pins | Write each board's own Layout Guide **before placement**: an MCU pin-side table (which pins face which edge, where the analog corner is), block rules mapped to this board's pins, and a release checklist with **numeric pad-to-pad targets** |
| P15 | A Layout Guide rule with no matching placement constraint was simply ignored by the placer (ESD arrays 25 mm from the header, filter 29 mm from its pin) | Every "X next to Y" rule in the guide becomes a weighted pair in the placement config, and a scored distance in the release check |
| P16 | Board-M-STM32N6: the datasheet audit ran at release and found 4 violations (PWM on a boot-ROM UART pin, NRST cap 10x over the limit, unused USB pins floating, missing VDDSMPS caps), 2 wrong land patterns and under-width power tracks, all needing layout rework | **Audit the schematic against the datasheets at Gate 2** with independent reviewers (MCU, every part, sources), build and stock-check the BOM there too, and run the current check before routing power. Release-time checks should only confirm, not discover |
| P17 | Board-M-STM32N6 (2026-11-30): `release.py` gated DRC with `--severity-error`, and KiCad reports schematic-parity problems (missing footprint, net conflict) as **warnings**: a draft passed with parity 0 while three parts were missing from the PCB (109 issues at all severities) | Release gates run DRC with `--severity-all`; errors gate DRC, and parity / unconnected gate at any severity. When a gate reports 0, test it once with a known-bad board |
| P18 | Part facts lived only in CSVs and decision docs; the engineer wanted them where he works (Landon, 2026-11-30) | Write them into the schematic: Manufacturer / MPN / DigiKey / Stock / Notes (decision ID, fit warnings) / Datasheet (store path through a KiCad path variable), all by `apply_mpn.py` from the checked BOM, and as BOM columns |
| P19 | Board-M-STM32N6: comparing the power section with ST's Discovery / Nucleo schematics after routing found three changes (4.7 µF per flash supply ball, 22 µF instead of the 15 µF minimum on VDDCORE, a 2.2 nH series L on VDDSMPS) | Put the vendor eval-board schematics in the datasheet store at scoping and compare power, decoupling and memory wiring in the Gate 2 audit, before routing |
| P20 | A remembered "1.9 µH" (chatbot / memory) nearly changed a part the app note and datasheet both specify as 1.0 µH | A number from memory or a chatbot is a question, not a requirement: find it in the datasheet before acting |
| P21 | Board-M-STM32N6 (2026-12-01): parts marked DNP only in the plaintext doc or the Value field were still in the release BOM and position file; KiCad only drops a part whose symbol has the `(dnp yes)` flag | DNP is the symbol flag, nothing else. `sync_sheet.py` sets it from DNP doc rows; check the flags against the doc's DNP list before `release.py` |
| P22 | Board-M-STM32N6 (2026-12-01): USB was routed on L5/L3 at 0.15 mm, not on the layers the width was computed for; a field-solver check came out ~75 Ω against 90 Ω ± 15 % | Re-check impedance after routing, on the layers the traces actually use (`tools/impedance.py`), and fix the width before release |
| P23 | Board-M-STM32N6 (2026-11): re-running the pin-mux solver after a small change reshuffled interchangeable nets on pins the schematic already used | Once the schematic exists, freeze placed nets to their pins; only new or spare nets may move |
| P24 | Board-M-STM32N6 (2026-12-02): the fab's help text said a 0.2 mm via hole is free with a 0.45 mm diameter; the quote form has no such option, and any min via hole below 0.3 mm added ~$51 (via fee + forced Kelvin test + plugged vias) | Take surcharge thresholds from the fab's quote form (try the options, note the price and date), not its help text |

## 3. Tools

### KiCad and the KiCad MCP server
- **Review an MCP server before installing:** transport, telemetry, what it launches. Pin to a reviewed commit; install its Python deps into KiCad's bundled Python; write a replication doc with exact versions and paths.
- **KiCad 10's IPC API covers the PCB editor only.** Schematic edits are file rewrites: save and close KiCad first, then reopen. When MCP and `kicad-cli` disagree, trust `kicad-cli`.
- **MCP batch timeouts can destroy files** (a sheet was left at 0 bytes when the server restarted its worker mid-write). Small batches, commit after each, inspect the file after any timeout, never re-run a batch blindly.
- **Use MCP for small conversational edits; scripts (kicad-skip / Python) for whole sheets and bulk edits** — deterministic, reviewable, far fewer tokens.
- **Never copy a `.kicad_pro` between boards** (root-sheet UUID re-points symbol instances; nets go open).
- **Copy-paste between sheets re-annotates/duplicates parts.** Merge sheets with a script that keeps UUIDs and refs.
  - Flattening sub-sheets onto one page: move each block rigidly on the 1.27 mm grid; rewrite each symbol's instance path `/root/sheet` → `/root`; check first for **local-label name collisions** across sheets (they'd merge) and lib-symbol conflicts; drop the sheet symbols and list only the root in `.kicad_pro`. Then netlist diff 0 + duplicate-ref/UUID check.
  - Count symbols from the file structure, not one regex: a symbol block can start with `lib_name` instead of `lib_id`, and a regex for one misses the other.
  - Tools that classify by sheet (e.g. label colouring "between sheets") stop working after flattening; they need another notion of sub-circuit (the boxes).
- **Scripted schematic edits:** a symbol field's angle is stored **relative to the symbol's rotation** (90 on a 90°-rotated part = horizontal text), and a mirrored symbol flips field justification. Render and look after every scripted move.
- **Wired nets lose their label names:** replace a label with wires and KiCad names the net `Net-(U102-SW)`. Anything keyed on net names (placement pairs, net classes) must be rechecked after schematic tidying.
- **KiCad running ≠ this project open.** Check for the project's own `~*.lck` files, not the process list.
- **pcbnew save can reset board settings** (copper-to-edge). Keep the real rule in `.kicad_dru` and re-apply after saves.
- Label-based connection tools short nets when labels overlap: check overlaps before the netlist diff.
- Don't let an agent auto-layout multi-unit symbols (units stack and short).
- Run PCB scripts with KiCad's Python, with the PCB editor closed.
- **Script writes and KiCad's file format:** a compact one-line write (e.g. `flatten_sheets.dump`) loads fine in KiCad but breaks text-level tools that expect KiCad's own layout (`apply_mpn.py` silently updated 0 symbols). Re-save with `kicad-cli sch upgrade --force` after such a write.
- **`kicad-cli sch upgrade` rewrites symbol instances with the project name it finds next to the file.** Run it on a copy outside the project folder and every instance becomes `(project "")`: KiCad still opens it, but references are fragile and text tools that key on the project name break (Board-M-STM32N6, 2026-12-01). Upgrade copies inside a scratch folder that holds a `.kicad_pro` of the same name, and check `grep -c '(project "<name>"'` before installing.
- **Multi-line text items** need KiCad's `\n` escape inside the string; a raw newline makes the whole schematic fail to load (`Failed to load schematic`, exit 3).
- **CSV notes containing commas must be quoted**, or the row grows a column and `bom_check.py` stops with `dict contains fields not in fieldnames: None` (and leaves its output truncated: restore it from git).
- **pcbnew and `kicad-cli` save with CRLF line endings on Windows.** `.gitattributes` (`* text=auto eol=lf`) normalizes them on commit; without it every save is a whole-file diff.
- **Text variables** (`${VAR}`) in fields or silk: undefined ones are ERC/DRC `unresolved_variable` errors. Define path variables per PC (KiCad > Configure Paths) or project text variables; scripts can pass `-D VAR=value` to kicad-cli.

### Vendor CAD
- Ultra Librarian / SnapMagic files had wrong pin types, missing exposed-pad paste, wrong pad sizes. Keep raw downloads untouched in `lib/vendor/`, fix in a build script, pin-check against the datasheet.
- Same package ≠ same pinout (two WSON-6 supervisors). Never reuse a symbol across parts by package.
- **Loose copper in a vendor footprint:** Ultra Librarian drew a pin-1 chamfer tab as an unnetted F.Cu polygon touching the pad. It looks fine in the library and shows up as a **short + mask bridge on every placed part** at the first DRC. Fold such polygons into the pad (custom pad shape) in the library build script; run DRC on a placed board early, not at release.

### Placement
- **Annealed placement gives regions, not a finished layout.** On a crowded board the ratsnest pull and the tight pairs fight: four seeds with stronger pairs met 11–15 of 30 guide distances, each fixing some blocks and breaking others (one put the buck's switch node 5 mm from the oscillator). Use it for rough regions only.
- **Then a priority-ordered fix-up pass:** move only the critical parts, in Layout Guide priority order, each to the free spot minimising its pad-to-pad distances to already-placed partners; non-critical parts in the way get evicted and re-seated nearby. That took the same board from 9 to 19 of 30 with no courtyard overlaps.
- **Don't apply via room between a part and its own partner.** A 0.45 mm via margin on both courtyards made a cap-to-regulator-pin distance under ~4 mm impossible; critical small parts get a tight margin, everything else keeps via room.
- **Small parts that serve one pin** (a series 0R on OSCIN, a reset cap) may sit in the IC's cap ring/fan-out band like decoupling caps; otherwise a crowded side has nowhere to put them.
- **Score every candidate placement with a script** (pad-to-pad distances from the release checklist, overlap, ratsnest) and compare seeds/sizes by that table. Keep the score script in the repo so the engineer's hand pass can be re-measured.
- Placement runs are slow (~10 min each): run sizes and seeds in parallel in the background on scratch copies.

### Routing
- Home-made A* router: 94 of 148 nets. What worked: annealed placement → fan-out vias → Freerouting on inner layers → hand routing.

### Git, Windows, files
- `.gitattributes` with `* text=auto eol=lf` and CAD binaries (STEP, WRL, zip) as binary, **before** the first commit; CRLF caused phantom diffs.
- **Push with an upstream** (`git push -u`). A branch created on the remote without it made later quiet pushes fail silently (`git push -q 2>&1 | tail -1` hid the error); check `git status -sb` shows `...origin/<branch>`.
- Submodule workflow: change and push the submodule first, then commit the pointer in the parent. `git pull` doesn't update submodules.
- Repos off OneDrive. Windows file locks block renames and installers: close the holder or reboot; don't "skip file".
- Don't write files while KiCad's `.lck` exists.
- Shell heredocs with regex/quotes corrupt content: write a script file instead. Quote CSV fields containing commas.
- **TOML 1.0 inline tables can't span lines** (`groups = { a = [...],\n b = [...] }` fails to parse). Use a sub-table (`[pcb.place.groups]`). KiCad's bundled Python has `tomllib`; parse the config once after editing it.
- **Agent `rm` on a path built from a shell variable is blocked** by the safety check (an empty variable could mean `/`). Work in a fresh, uniquely named scratch folder instead of deleting, or use `"${VAR:?}"` / a literal path.
- Generators must be tested on multi-block / multi-row input (range rows like `C101–104` broke one; another read only the first netlist block).
- Secrets in env vars. Keep repos private when vendor licences forbid redistribution.

### Target machines (PnP, lab PCs)
- **Record the exact version of every target tool.** A config attribute accepted by OpenPnP 2.4 stopped an older build from starting. Generate only what the oldest target reads; test against its real config.
- **IDs are per machine** (nozzle tips): look them up from the target's config, not by name.
- **Coordinate frames:** placements can be right in board frame and wrong in machine frame. Fit to taught fiducials; flag large residuals. A board one hole off shifts everything equally — suspect the fixture.
- Read-back tables can be in a different order than inputs; sort by name, not file order.
- Local HTML tools: version the scripts and show "stale cached copy" banners; offer reset-to-defaults.
- STL export: one solid per file.

### Datasheets
- Most vendor sites block scripted downloads. Index datasheets by document number and revision; store PDFs in the shared drive and link them.
- Name stored datasheets `MPN - Manufacturer - DocType DocNumber Rev.pdf`, with an index README in the store.
- The datasheet store holds PDFs only; facts and notes go in the project repo that uses the part.

### Lab and firmware bring-up
Details in `firmware/README.md`.
- A per-board self-test image that reports through a debugger-readable struct (clock vs internal oscillator, I/O shorts, ADC scan, `pass`) plus a toggle mode for opens.
- Generate pin lists for firmware and paper checklists from the repo's pin CSV.
- Debugger: disconnect before unplugging (stale server process holds the probe); a "dead" pin after load is often a halted CPU; use the vendor device-init path, not a copied header.
- Scope: check the real sample rate before believing a slow waveform (aliasing); ringing on fast edges is the ground lead; compensate ×10 probes per channel.

## 4. Hardware

- **Supply supervision:** check each MCU's power-up/down and reset rules; pick supervisor windows by tolerance stack at the corners (regulator tolerance vs. MCU minimum).
- **Minimum load / sink behaviour:** a forced-PWM synchronous buck can sink; confirm it stays in that mode.
- **Clock:** an oscillator removes crystal drive-level and margin questions, but check input type, edge-rate limit and ROM bootloader frequency assumptions.
- **Decide what lives across an interface at scoping** (reference, protection, filtering); moving it later costs stability work.
- **Net names:** never use IC power-pin names (`VDDA`) as nets — a power symbol joins every pin of that name. No bus syntax.
- **Placement by electrical pairing**; decoupling at the pin with its own GND via; keep analog away from switch nodes on every layer.
- **ESD array channel assignment is a placement decision too:** an array guarding two connector pins 13 mm apart can't sit next to both. Assign channels so each array's pins are adjacent on the connector.
- **Know where the MCU's analog corner is** (supply, reference and ADC pins) and keep the regulator's switch node and the clock trace on the opposite side; the edge pads for ADC inputs should come out at that corner.
- **Polarity and rotation are the main assembly risk** (TVS band to supply; symmetric SOT-23-6 rotated 180° swaps VCC/GND and vision can't see it). Dry run without paste; check pin-1 on the first pick.
- **Cut tape:** short strips of MCUs/diodes don't feed — hand-place. Feed from what was ordered.
- **Paste:** confirm alloy before choosing a profile; thermocouple on a scrap board (oven sensor is 5–10 °C off); paste lasts hours, not overnight.
- **Reflow-cycle limits** on buttons and oscillators when a board is reflowed again onto a carrier.
- **Castellations** need routed edges → panel with tabs/mouse bites; no copper in tab corners.
- **Bring-up:** current-limited first power, stop at the first failure, record halted vs running current, check boot straps before flashing standalone, probe every I/O with toggle firmware.
- **Modular systems:** each board safe when unplugged (its own pull-downs); add ID/presence signals; identical net names both sides.
- Measure printed fixtures and feed the numbers back into the generator's defaults.
