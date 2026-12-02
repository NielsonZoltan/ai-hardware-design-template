# Reference docs

Generic theory and tooling, copied from Series-Infra `docs/reference/` (commit cf05a56, 2026-11-13); those were copied from the Board-M-F28386D project. The theory applies to any board. Worked examples and section numbers refer to that project, so "pin-map doc", "O-xx" or "MC-xx" point into it.

| Doc | Use it for | Phase |
|---|---|---|
| `Part Selection Theory - How Each Kind of Part Is Chosen.md` | How each kind of support part is chosen: input protection, ferrites, crystals vs oscillators, LDO vs buck, ADC reference + buffer, ESD arrays, debug resistors | 1–2 |
| `Component Rationale - Why Each Part Exists.md` | Patterns P1–P10 (decoupling, pulls, series R, RC filters, dividers, ESD, fuses, termination, interface ICs, test points): the "why" column of the plaintext schematic | 2 |
| `KiCad MCP - Setup, Replication and Working Methods.md` | Toolchain setup (KiCad 10 + KiCad MCP server + Claude Code) and how to rebuild it on another machine; the per-sheet check loop; when to use MCP vs scripts vs kicad-cli | 0, 2 |

Improve them here when a project teaches something new, and say so in each doc's revision log.
