# Fab profiles

One TOML per fab process: **only the fab's published limits**, with the pages they came from and the date read. Our own
choices (margins, net classes, keep-aways) don't go here; a board or series rule set picks those and is checked against
the profile it builds on.

| File | Process | Read |
|---|---|---|
| `jlcpcb-4layer.toml` | JLCPCB 4-layer FR-4, 1.6 mm, 1 oz / 0.5 oz (1 / 2 oz inner optional) | 2026-12-09 |
| `jlcpcb-6layer.toml` | JLCPCB 6-layer FR-4, 1.6 mm, 1 oz / 0.5 oz (no separate JLCPCB table; differences listed) | 2026-11-23 |

Rules:
- **This folder is the master copy.** Other repos (Series-Infra `templates/fab/`) copy it and never edit their copy.
- **Re-read the fab's page** before relying on a tighter number, and update the values and `read` date together.
- Where the fab's own pages disagree, record it under `[conflicts]` and use the capabilities page.
- A new fab or process gets its own file (e.g. `pcbway-4layer.toml`), same keys, so a rule set can switch fabs by name.
