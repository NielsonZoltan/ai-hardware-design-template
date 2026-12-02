# <BOARD>

Rename this folder to the board's short name.

```
hardware/<BOARD>/
  <board>.kicad_pro/.kicad_sch/.kicad_pcb   created fresh in KiCad (never copied from another board)
  <board>.kicad_dru                         custom DRC rules (scripts read rules from here)
  board.toml                                config for tools/ (paths relative to this file)
  sym-lib-table, fp-lib-table               point at the shared lib via ${KIPRJMOD}
  docs/                                     Scope and Decisions, Datasheet Facts, Plaintext Schematic,
                                            Layout Guide, Bring-up Plan, Lessons, <board>_mpn.csv, pin list CSV
  docs/ELN/                                 lab notebook
  bom/  sim/                                BOM exports, simulations
  outputs/                                  generated, gitignored; releases go to OneDrive under the git tag
```
