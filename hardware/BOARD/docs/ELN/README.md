# ELN guide

Electronic lab notebook: one entry per working day per topic, so someone who wasn't there can tell what was done, what was measured, and what's next.

**When:** any day of hands-on work (bring-up, measurements, firmware tests, rework) or a design decision.

**File name:** `YYYY-MM-DD - <Board> short topic.md` (date first so entries sort).

## Ownership and end-of-day review

An entry can be drafted by a person or an AI assistant; **a person owns it**. Before leaving, the person who did the work:
1. Corrects anything wrong, especially measured values.
2. Keeps, drops, or turns into tasks each Suggested item.
3. Fills in **Next** in priority order.
4. Adds `Reviewed: Name, YYYY-MM-DD`.
5. Commits.

No `Reviewed:` line = draft; don't cite its numbers. After review, corrections are dated lines, not silent edits.

## Measured vs Suggested

- **Measured:** what an instrument or tool showed, with the setting (timebase, probe, build config).
- **Suggested (who, not verified):** explanations, hypotheses, next steps. Moves to Measured only when a test confirms it; note the test.

## Template

```markdown
# ELN YYYY-MM-DD: Board, topic

**Author:** Name (drafted with Claude Code, if applicable)
**Reviewed:** Name, YYYY-MM-DD
**Board:** name, rev, serial
**Goal:** what you set out to learn or finish today.

## Setup
| Item | Detail |
|---|---|
| Instruments | |
| Software | versions, project path, build configuration |

## What was done
1. Numbered steps. Name files and commits.

## Measured
| Test | Setting | Expected | Measured | Result |
|---|---|---|---|---|

## Problems and how they were resolved
- **What went wrong.** Cause, fix, error codes as shown.

## Suggested (name, not verified)
-

## Next
1.

## Commits
`abc1234` description
```

## Style
Short sentences; numbers with units and settings; expected next to measured; record failures and dead ends; link files by path and datasheets by document number.
