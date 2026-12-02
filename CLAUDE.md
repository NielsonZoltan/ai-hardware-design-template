# Agent rules for this repo

<!-- Fill the Project section at Phase 0. Keep this file short; details live in CHECKLIST.md and LEARNINGS.md. -->

## Project
- Name / boards: <...>
- Decision prefix: `XX-` (series-wide: `<..>-`)
- Owner who approves decisions: <...>
- Tool versions: KiCad <..>, KiCad MCP server commit <..>, IDE <..>, target machines <tool + exact version>
- Run board tools as: `python tools/<tool>.py --board hardware/<BOARD>` (PCB scripts: KiCad's Python, PCB editor closed)

## Where things are
- Phase checklist: `CHECKLIST.md`. Lessons behind it: `LEARNINGS.md`.
- Connectivity source of truth: `hardware/<BOARD>/docs/<BOARD> - Plaintext Schematic.md`.
- Decisions and open items: `hardware/<BOARD>/docs/<BOARD> - Scope and Decisions.md`.
- Machine / process state for handoffs: the `README.md` in that process's folder. Read it first; update it when the state changes.

## How to work
1. **Commit before every editing batch.** After any tool timeout, inspect the file before doing anything else.
2. **A schematic sheet is done only after:** ERC 0 errors, a render reviewed by a person, netlist diff vs the plaintext = 0. Bracket cosmetic changes with netlist exports.
3. **Whole sheets and bulk edits by script; MCP for small edits and queries.** Trust `kicad-cli` over MCP when they disagree. Save and close KiCad before writing schematic files.
4. **Never edit generated outputs** (library, footprints, edge maps). Fix the generator and write the reason.
5. **Never copy another board's `.kicad_pro`.**
6. **Vendor CAD is input, not truth:** pin-check against the datasheet; fixes in the library build script.
7. **Cite datasheet numbers** with document number and section. Check stock and record the date.
8. **Passives from the project set; one footprint per value.** Run the reel count before any order.
9. **Say what's verified and what isn't.** Lab notes: Measured vs `Suggested (Claude, not verified)`.
10. **Before touching real hardware or a live config:** backup, dry run on a copy, undo path, then say what will change and wait for a go.
11. **Decisions:** propose as numbered IDs with a recommendation; the owner approves. Record name + date. Rationale and plans go in docs, not only chat.
12. **Build the 80 % tool.** Mark per-board assumptions with `# AGENT:` comments. Search for prior art first.
13. **Shared infra:** change and push the submodule first, then commit the pointer here. Each session starts with `git pull` + `git submodule update --init` (the pinned version) and a look at what's newer upstream (`git -C <submodule> fetch`, `log HEAD..origin/main`). Bump the pin at checkpoints (phase start, a needed fix), never mid hand pass, and re-run the checks after every bump.
14. Keep answers short; explain a new term the first time it appears.
15. **The engineer's hand edits are a checkpoint:** commit them on their own before your batch, and check they changed no connectivity before reusing anything derived from the old file.
16. **Ambiguous structural request** (merge, flatten, restructure): ask one multiple-choice question that states the current state, before touching files.
17. **Layout quality is measured, not claimed:** score placements pad to pad against the Layout Guide's release checklist; annealing gives regions, a priority-ordered fix-up and the engineer's hand pass finish it.
