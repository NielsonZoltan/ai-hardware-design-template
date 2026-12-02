# KiCad MCP: Setup, Replication and Working Methods (v1.0)

**Purpose:**

- Record how the AI-assisted KiCad toolchain is set up, so it can be rebuilt identically on another machine.
- Record how to work with it so the results can be trusted.
- Keep a log of what has been done.

**Applies to:** TMS320F28386D control board and future NZ projects. **Companion doc:** `TMS320F28386D Motor Control Board - Pin Map, Signal Chains and Connections.md` (design intent; Section 13B there is the planned circuit block library).

**Status:** working. Verified 2026-10-26: Claude Code → server → KiCad connected over IPC, real-time sync on.

---

## 1. What's installed (reference machine, 2026-10-26)

|Component|Version|Location|Notes|
|---|---|---|---|
|KiCad|10.0.1 (9.0 also installed)|`C:\Program Files\KiCad\10.0`|The server uses 10.0|
|KiCad bundled Python|3.11.5|`C:\Program Files\KiCad\10.0\bin\python.exe`|All server Python runs here, **not** system Python 3.14|
|kicad-cli|10.0.1|`C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`|Ground truth for ERC, netlists, exports|
|Python packages (user site)|kicad-python 0.8.0, kicad-skip 0.2.5, sexpdata 1.0.2, Pillow, pymupdf, cairosvg, pydantic, requests…|`C:\Users\<user>\Documents\KiCad\10.0\3rdparty\Python311`|Installed with `pip --user` into KiCad's Python. KiCad points the user site here|
|Node.js|v24.17.0|`C:\Program Files\nodejs`|Runs the MCP server|
|Git|2.51.0|`C:\Program Files\Git`||
|KiCad MCP server|mixelpixx/KiCAD-MCP-Server **v2.8.3, commit `628d320`**|`C:\Users\<user>\mcp-servers\KiCAD-MCP-Server`|Kept outside OneDrive on purpose (see 3.1)|
|Claude Code|CLI 2.1.310 (native install) + VS Code extension 2.1.310|`%USERPROFILE%\.local\bin\claude.exe` (added to user PATH)|Installed with `irm https://claude.ai/install.ps1 \| iex`. The CLI and the extension share `~/.claude.json`, so the `kicad` server registration works in both|
|Design repo|git, branch `main`|`%USERPROFILE%\Documents\Board-M-F28386D`|Source of truth for design files and docs (T-01). Not on OneDrive|
|Server registration|user scope, stdio, name `kicad`|`%USERPROFILE%\.claude.json`|Available in every project|

---

## 2. How the pieces fit together

```
 Claude Code (VS Code)                                   KiCad 10 (one instance, project open)
        │  stdio (no network port)                          ▲   ▲
        ▼                                                   │   │ IPC socket (PCB editor only)
 node dist/index.js  ── MCP server (TypeScript) ──spawns──► Python worker (KiCad's python.exe)
                                                            │
             ┌───────────────────────┬──────────────────────┼─────────────────────────┐
             ▼                       ▼                      ▼                         ▼
     kicad-python (IPC)       pcbnew (SWIG)            kicad-skip               kicad-cli
     live PCB edits,          file-based PCB           edits .kicad_sch          ERC, DRC, netlist,
     shows instantly          edits (fallback)         FILES directly            SVG/PDF, Gerbers
```

**Three facts that shape the working method:**

1. **Schematics are edited as files, not live.** KiCad 10's IPC API covers only the PCB editor. All schematic tools rewrite the `.kicad_sch` file through kicad-skip. An open schematic editor won't show the change until it reloads, and it can overwrite the change if it has unsaved edits of its own. [KiCad IPC docs, forum]
2. **PCB edits are live when IPC is connected.** You see them immediately in the PCB editor, with undo. If IPC drops, the server falls back to SWIG file edits, which need **File → Revert** in KiCad to show up. [server docs: IPC_BACKEND_STATUS, KNOWN_ISSUES #3]
3. **Two parsers disagree, and kicad-cli is the one to believe.** The editing tools use kicad-skip, which is stricter than KiCad. ERC, netlists and exports use kicad-cli, which *is* KiCad. When they disagree, kicad-cli is right. [server docs: HEADLESS_AUTHORING §1]

---

## 3. Replicate on a new machine (Windows)

Run these in PowerShell. Replace nothing unless a path differs; `$env:USERPROFILE` handles the user name.

### 3.1 Prerequisites

1. Install **KiCad 10** (default location), **Node.js LTS**, **Git**, and **VS Code + the Claude Code extension**.
2. **KiCad:** Preferences → Plugins → **Enable KiCad API** (IPC server). Restart KiCad.
3. Keep the server **outside OneDrive**. `node_modules` holds thousands of files that sync badly.

### 3.2 Clone, pin and review

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\mcp-servers" | Out-Null
git clone https://github.com/mixelpixx/KiCAD-MCP-Server.git "$env:USERPROFILE\mcp-servers\KiCAD-MCP-Server"
Set-Location "$env:USERPROFILE\mcp-servers\KiCAD-MCP-Server"
git checkout 628d320        # the reviewed commit (v2.8.3). Change only after re-review (Section 4)
```

### 3.3 Build and install dependencies

```powershell
npm ci                                        # locked deps; also runs the TypeScript build → dist\index.js
& "C:\Program Files\KiCad\10.0\bin\python.exe" -m pip install --user -r requirements.txt
& "C:\Program Files\KiCad\10.0\bin\python.exe" -c "import pcbnew, skip, kipy; print('ok', pcbnew.Version())"
```

### 3.4 Register with Claude Code

```powershell
# Install the standalone CLI (once per machine), then add %USERPROFILE%\.local\bin to the user PATH
irm https://claude.ai/install.ps1 | iex
$claude = "$env:USERPROFILE\.local\bin\claude.exe"
& $claude mcp add --scope user kicad `
  --env "KICAD_PYTHON=C:\Program Files\KiCad\10.0\bin\python.exe" `
  --env "PYTHONPATH=C:\Program Files\KiCad\10.0\lib\python3\dist-packages" `
  --env LOG_LEVEL=info `
  -- node "$env:USERPROFILE\mcp-servers\KiCAD-MCP-Server\dist\index.js"
& $claude mcp list            # expect: kicad: ... √ Connected
```

**Optional: Claude Desktop.** Desktop doesn't read Claude Code's configuration. Add the server to `%APPDATA%\Claude\claude_desktop_config.json` and restart Desktop:

```json
{
  "mcpServers": {
    "kicad": {
      "command": "node",
      "args": ["C:\\Users\\<user>\\mcp-servers\\KiCAD-MCP-Server\\dist\\index.js"],
      "env": {
        "KICAD_PYTHON": "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe",
        "PYTHONPATH": "C:\\Program Files\\KiCad\\10.0\\lib\\python3\\dist-packages",
        "LOG_LEVEL": "info",
        "KICAD_MCP_TOOLBOXES": "schematic,schematic_batch,drc,export,library,symbol_library"
      }
    }
  }
}
```

`KICAD_MCP_TOOLBOXES` matters for Desktop only. Desktop loads every tool definition up front and doesn't reload the list, so name the toolboxes you need. Claude Code defers MCP tools behind tool search, so leave it unset there. [server README: Toolboxes; Claude Code MCP docs]

**Don't run Claude Desktop and Claude Code against the same project with KiCad MCP at the same time.** Each client starts its own server, and both would write the same files and share one KiCad IPC connection.

### 3.5 Verify

With KiCad open on a project, ask Claude to call `get_backend_state` and `check_kicad_ui`. Expect `backend: ipc`, `ipc_connected: true`, `realtime_sync: true`.

---

## 4. Security notes and the update procedure

**Review done 2026-10-26 (commit 628d320):**

- **Transport:** stdio only. `express` is imported but nothing calls `listen()`, so no port is opened.
- **Network:** no telemetry. Outbound calls happen only when a parts or datasheet tool is used (LCSC, JLCPCB, DigiKey, PartReel, the jlcparts database download).
- **Subprocesses:** KiCad's Python, `kicad-cli`, Freerouting (Java) and 7-Zip.
- **Access:** **full read/write from the start.** Unlike some alternatives, there is no read-only mode. Git is the safety net (Section 6).
- **`npm audit --omit=dev`:** 6 advisories. Most are in the HTTP stack (body-parser, proxy-addr, ip-address), which stdio mode never starts. Two are direct dependencies: `@modelcontextprotocol/sdk` and `zod`. They were left as locked, because forcing upgrades can break the build.

**To update the server:**

```powershell
Set-Location "$env:USERPROFILE\mcp-servers\KiCAD-MCP-Server"
git fetch; git log --oneline 628d320..origin/main      # read what changed
git diff 628d320 origin/main -- src python requirements.txt package.json   # skim for new network calls/subprocesses
git checkout <new-commit>; npm ci; & "C:\Program Files\KiCad\10.0\bin\python.exe" -m pip install --user -r requirements.txt
```

Then update the commit and version in Section 1 and add a line to the log (Section 10).

---

## 5. What to know when working with it

### 5.1 KiCad-side rules

- **One KiCad instance only.** A second KiCad window holds the API connection, and the server fails silently. [JLCPCB article]
- **No open dialogs.** A modal dialog such as "File Open Warning" blocks every API call. [JLCPCB article]
- **PCB tools need the board open in the PCB Editor.** [JLCPCB article]
- **Before Claude edits a schematic, save it in KiCad, and preferably close the schematic editor.** Afterwards, reopen it, or use File → Revert, to see the changes. The server has `is_dirty`, `discard_or_reload` and `snapshot_project` to help.

### 5.2 Schematic rules (from the server's own field guide)

- **Grid:**
  - Put symbol origins on a **2.54 mm** grid. KiCad's connection grid is 1.27 mm, and one off-grid item can break junctions across the whole sheet.
  - `lint_offgrid` reports off-grid items, and with `fix: true` it snaps them.
  - Space parts about **12.7 mm** apart so labels don't overlap.
- **Tools to use:**
  - Build sheets with **`batch_add_and_connect`**: one call places parts and connects pins by net name. It's cheaper and more consistent than one call per part.
  - Run **full-hierarchy ERC from the root sheet.** On a single sheet, warnings about cross-sheet nets aren't real errors.
- **Power flags:** a power net needs exactly one driver across the whole design. Add `PWR_FLAG` only to rails with no regulator output pin driving them, and only on the sheet where the rail originates.
- **Vendor symbols (relevant to O-16, the TI MCU symbol):**
  - SnapEDA, SamacSys and other vendor symbols are often "flat", which crashes kicad-skip. Run **`repair_flat_symbols`** on the `.kicad_sym` and on any sheet that embeds a copy.
  - Multi-unit symbols: place every unit, including any separate power unit.
  - Exposed pads, such as the F28386D PowerPAD, are often typed `power_input` and must be tied to GND explicitly.
- **Deleting parts:** to remove a wired part, use `delete_schematic_component` with `deleteAttachedLabels: true`. Otherwise its labels are left behind.

[server docs: HEADLESS_AUTHORING §2–§7]

### 5.3 Claude-side: tokens and context

- Claude Code loads the server's ~250 tools only when they're needed (tool search), so they cost little until used.
- **Image tools (`get_schematic_view`, `get_board_2d_view`, snapshots) are expensive.** Use them when a visual check is actually needed. For "is it connected?", use netlist and list tools.
- Large tool outputs are capped at `MAX_MCP_OUTPUT_TOKENS`, 25,000 by default. Ask for filtered queries rather than whole-board dumps.
- For repetitive or bulk work, a script is cheaper than tool calls (Section 7).

[Claude Code MCP docs]

---

## 6. Working method: how to get results you can trust

The rule from both the JLCPCB build and the server's own guide: **ERC passing doesn't prove the connections are what you intended.** In the JLCPCB build, a label collision shorted two nets (ISENSE and ISET), and ERC only raised a warning. The fix is to compare against a written intent.

**Before any generation: check the intent against the datasheets.** The server builds exactly the netlist it's given, so mistakes in the intent go straight into the schematic. In the JLCPCB build, a datasheet pass over the reference design found four errors before anything was drawn: a VC pin tied to GND that needed 1 µF to VIN, an LDO rated 30 V on a 36 V input, a 1.25 W shunt in a single resistor, and 35 V caps on a 36 V rail. Here, that check is the pin-map doc's `Reviewed` status and 10B research, done before a sheet is built.

**Per-sheet loop:**

```
 1. Intent exists first  → the pin-map doc lists every net and pin (Section 1 there)
 2. git commit            → clean checkpoint before Claude edits anything
 3. Build                 → batch tools (or a script, Section 7), one sheet at a time
 4. ERC                   → full hierarchy from root; 0 errors; warnings triaged
 5. Render and look       → export SVG/PDF; check for overlaps, stacked units, wrong topology
 6. Golden netlist diff   → kicad-cli netlist vs. intended net→{REF.PIN} map, pin for pin
 7. git commit + update   → update "Connected to" / "Status" columns in the pin-map doc
```

**Do this:**

- Check one sheet at a time. Never build the whole design and then check it.
- Before cosmetic cleanup (moving labels, hiding pin names, autoplacing fields), export the netlist. Export it again afterwards and confirm nothing changed.
- Check part numbers and footprints against the datasheet yourself. The server's part search is a lead, not an answer; in the JLCPCB build it returned unreliable matches.

**Avoid this:**

- Trusting a tool's "connected N pins" message without checking the netlist.
- Letting the AI auto-layout multi-unit parts. In the JLCPCB build, the units landed on top of each other and shorted pins.
- Running a batch twice after a timeout without checking whether the first run applied. The JLCPCB build ended up with a duplicate board outline this way.
- Trusting label-based connections without a check. Tools that connect pins by net label, such as the JLCPCB build's `sch_build_circuit` and this server's `batch_add_and_connect`, short two nets when two labels overlap. ERC only warns about it. Run `find_overlapping_elements` before the netlist diff.

**PCB loop (from the JLCPCB build, adapted):**

```
 1. Size the board       → sum the footprint courtyards first (theirs: ~1,500 mm² of parts vs. a 1,272 mm²
                           reference outline, so the board grew to 63 × 33 mm). Feeds O-20 (envelope)
 2. Plan placement       → in a script: check overlaps, preview the ratsnest, then apply live
                           (this server: batch_move_components / move_component over IPC)
 3. Critical layout      → hand-place, or review, switching loops and keepouts first; then route the rest
 4. Route                → this server has autoroute (Freerouting, check_freerouting first).
                           The JLCPCB server had none, so Claude wrote an A* grid router
 5. DRC + parity         → kicad-cli pcb drc --schematic-parity; 0 errors, 0 unconnected, 0 parity issues
 6. Silkscreen pass      → move refdes off pads (their script took warnings from 47 to 2)
 7. Engineer review      → layout intent, pinout to part, creepage. DRC 0 ≠ ready to manufacture
```

- **Any script or router must read the board's design rules, not hard-code them.** The JLCPCB router used 0.35 mm edge clearance against a 0.5 mm rule, which gave 7 DRC errors and a full re-route. Read the rules with `get_design_rules` or from the `.kicad_dru` file.
- **Keep analog traces away from switch nodes with explicit keepouts.** Their first route ran FB beside SW; a 1.2 mm keepout around SW for analog nets fixed it. On the power board here, the equivalents are the shunt sense lines, modulator inputs and divider taps around each phase's switch node (pin-map doc 12).
- **Use copper pours for high-current nets** (VIN, SW, VOUT, shunt path in their build), with a GND plane.
- **Manufacturing outputs come last, and only after the review:** Gerber + drill, then BOM + CPL. JLCPCB's [Gerber/drill](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-9) and [BOM/CPL](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad) guides; this server's `export_gerbers`, `export_bom` and `export_pos` tools, or kicad-cli.

[JLCPCB article; server docs: HEADLESS_AUTHORING §3, §9]

---

## 7. MCP vs. kicad-skip scripts vs. kicad-cli: when to use which

**Short answer: yes, use them together, and they already are.** The MCP server's schematic tools are built on kicad-skip (it's in `requirements.txt`, and version 0.2.5 is installed). Writing your own skip scripts uses the same library and the same Python, so nothing new needs installing.

|Use|Best tool|Why|
|---|---|---|
|Interactive work: "add a 10 k pull-up on GPIO27", queries, small fixes|**MCP tools**|Quick, conversational, no code to keep|
|PCB placement, routing, zones with live feedback|**MCP tools (IPC)**|Changes appear in KiCad immediately, with undo|
|Repetitive or parametric generation: 21 decoupling caps, 3 phase channels, circuit blocks (pin-map doc 13B)|**kicad-skip script** in the repo, written and run by Claude|Same output every run, reviewable in git, and one script run costs far fewer tokens than dozens of tool calls|
|Bulk edits across sheets: rename nets, set MPN fields, mark DNP|**kicad-skip script**|One loop instead of one call per part|
|ERC, netlist export, renders, Gerbers, BOM|**kicad-cli** (directly or via MCP export tools)|It *is* KiCad: ground truth|
|The checking step for scripts and MCP alike|**kicad-cli netlist + diff script**|Makes generated schematics trustable|

**kicad-skip facts** (from Pat Deegan's article and the server docs):

- It edits **files only**. It can't see or refresh a schematic open in KiCad, so the save/close rule in 5.1 applies.
- **Symbols can't be created from scratch, only cloned** from one already in the sheet. Most other elements (wires, labels, junctions) support `new()`. So a block generator starts from a **template sheet** that already contains one of each symbol it needs.
- If a symbol has duplicate pin names, accessing pins by name is ambiguous. Use the pin index (`sym.pin[n]`) for MCU and power pins.
- It crashes on flat vendor symbols (5.2).
- It's maintained by one person, with the last release in 2024 and about 200 GitHub stars. Treat it as stable but not fast-moving. The MCP server works around its gaps.

**kicad-skip API cheat sheet** (Pat Deegan's article):

|Task|Call|Notes|
|---|---|---|
|Load / save|`from skip import Schematic`; `sch = Schematic(path)`; `sch.write(path)`, `sch.overwrite()`, `sch.reload()`|`overwrite()` writes back to the file it read|
|Simple values|`sch.paper.value` → `'A4'`|Set `.value` with the type the element expects (usually a string)|
|Collections|`sch.symbol`, `wire`, `label`, `global_label`, `junction`, `no_connect`, `sheet`, `text`, `lib_symbols`, …|List-like: `len()`, index, iterate, `filter()`|
|Find symbols|`sch.symbol.U3` or `sch.symbol['U3']`; `reference_startswith('C')`, `reference_matches(regex)`, `value_startswith()`, `value_matches()`|Attribute access gives tab completion in the REPL|
|Find by area|`within_rectangle(x1,y1,x2,y2)`, `within_circle(x,y,r)`, `within_reach_of(elem, d)`, `between_elements(a, b)`|On `sch` (all types) or on one collection (that type only)|
|Properties|`sym.property.MPN.value = '...'`|Don't rename Reference, Value, Footprint or Datasheet. Renaming any other property moves it to the new attribute name|
|Flags|`sym.in_bom`, `sym.dnp`, `sym.on_board` (settable); `sym.is_power` (read-only)||
|Pins|`sym.pin.EN`, `sym.pin[n]`; `pin.location` (computed, not stored)|Names with odd characters are massaged (`~{OE}` → `pin.nOE`). Use `pin[n]` where names repeat, e.g. the MCU's 21 VDDIO pins|
|Create|`sym.clone()`; `sch.wire.new()`, also labels, junctions, etc.|No `new()` for symbols: clone only|
|Wire to a pin|`w.start_at(sym.pin.K)`; `w.delta_x = 0`; `w.delta_y = -2.54`|`start_at`/`end_at` accept coordinates, an element with `.at`, a pin or another wire's end|
|Move|set `.at` (labels and text: `[x, y, rot]`; junctions and no-connects: `[x, y]`)|Keep on the 1.27 mm grid (5.2)|
|Delete|`elem.delete()`|Don't use the reference afterwards|

**How to run scripts:** use KiCad's Python, for example `& "C:\Program Files\KiCad\10.0\bin\python.exe" tools\gen_decoupling.py`. Don't add `-I`: it ignores the user site, which is where skip is installed. Keep scripts in the project repo under `tools/`, and keep generated output in its own sheet files so a re-run replaces them cleanly.

**Path to the circuit block library (pin-map doc 13B):**

1. Hand-build or MCP-build a block once, then review it.
2. Save it as a template sheet.
3. Write a skip script that takes YAML parameters, clones the template's parts, and sets values and fields.
4. Check the output with a kicad-cli netlist diff against an expected connection list.

Claude then calls the script instead of improvising the circuit each time. KiCad 10's native **Design Blocks** store reusable sheets but take no parameters. Forum reports also describe duplicate references when the PCB side of a block is placed. So design blocks are a possible storage format, not a replacement for the script layer. [KiCad forum]

---

## 8. Project-specific cautions

- **TI MCU symbol (O-16):** Ultra Librarian or SamacSys exports may be flat. Run `repair_flat_symbols` before any skip-based tool touches a sheet that uses it. Split the symbol into units, then test that the server can wire every unit **before** building MCU_Core. In the JLCPCB build, a different server (kicad-mcp-pro) couldn't wire multi-unit parts until it was patched. **Status 2026-10-26:** the Ultra Librarian F28386DPTPS symbol isn't flat; it has 2 units (89 + 88 pins). The multi-unit wiring test (T-04) is still needed.
- **Vendor CAD files are inputs, not trusted parts.** The Ultra Librarian downloads had wrong pin types (grounds typed power_out, NC typed no_connect) and an MCU exposed pad with no solder paste. Keep downloads unmodified in `lib/vendor/`, apply fixes only in `tools/build_nz_lib.py`, and check pins against the datasheet before use (pin-map doc, design log v1.5).
- **PowerPAD pin:** tie it to GND explicitly (5.2).
- **Net names:** never use `VDDA`/`VSSA` as net names (pin-map doc 0B). A power symbol with those names would join the UCC21520's switch-node pins.
- **One KiCad project per module** (2026-10-27, `hardware/README.md`). Each gets its own sheet structure and its own checks, and project lib tables that point at the shared `lib/` through `${KIPRJMOD}/../../lib`. Wherever two modules connect (castellation edge, J1), net names must be identical in both projects. A script can diff the two pin lists.

---

- **MCP batch calls time out at 30 s, and a timeout can destroy the file (2026-10-27).** On the Series-M's MCU sheet, a `batch_connect` of 176 labels timed out after applying 87. A later `batch_add_and_connect` timed out and **left `mcu.kicad_sch` at 0 bytes**: on timeout the server restarts its Python worker (`src/command-timeout.ts`, 30 s default for all `batch_*` commands), killing it mid-write.
  - **Rules:**
    - Keep MCP batches small (≈ 40 labels or ≈ 13 parts on a big sheet).
    - **Commit after every successful batch.**
    - After any timeout, inspect the file before doing anything else.
  - **For whole sheets, use the generator instead:** `tools/gen_sheet_from_plaintext.py <plaintext doc> <sheet N> <root .kicad_sch> <sheet .kicad_sch>`. It writes the sheet in one go from the plaintext parts table and netlist: label-style, flattened library symbols, no-connect flags, title block. All five Series-M sheets are built this way. Then `tools/netlist_diff.py` and ERC.
  - A server-side fix would add the `batch_*` commands to `LONG_RUNNING_COMMANDS` and rebuild. That's a local patch to the pinned server: decide under T-06.

## 9. Open items: tooling

|ID|Item|Why|Status|
|---|---|---|---|
|T-01|**Project on OneDrive vs. git.** OneDrive syncs every intermediate file write, KiCad lock files and `.git` internals, and can create conflicted copies mid-edit|The article's practice is a git-tracked sandbox. A git repo with a remote, outside OneDrive, is safer; OneDrive can hold released PDFs and Gerbers|**Closed 2026-10-26:** repo at `Documents\Board-M-F28386D`. Remote: [redacted R-04: private repo URL] (`main` tracks `origin/main`). Claude Desktop must edit the repo copies, not the OneDrive copies|
|T-02|Install the standalone Claude Code CLI so `claude` is on PATH|The bundled CLI path changes with every extension update|**Closed 2026-10-26:** native install, `%USERPROFILE%\.local\bin` on user PATH (open a new terminal to pick it up)|
|T-03|DigiKey / JLCPCB API keys for the parts tools (optional)|Part search and stock checks; keys go in env vars, never in git|Open, not needed yet|
|T-04|Test multi-unit symbol wiring with a dummy 4-unit part before the MCU sheet|See Section 8|**Closed 2026-10-27:** the Series-M's 2-unit F28386D was placed and wired (MCP `batch_add_components` with `unit`, then by the sheet generator). 0 netlist differences|
|T-05|Write the netlist diff script (kicad-cli XML → net→{REF.PIN} → compare to the ` ```netlist ` blocks in `Plaintext Schematics - Control Board.md`, format in its Section 0.1)|It's the verification step for every sheet, and the core of the block library|**Closed 2026-10-27:** `tools/netlist_diff.py <plaintext doc> <root .kicad_sch> [--sheet N]`. Compares connectivity (splits, shorts, stray and missing pins, NC pins) and flags parts the doc lists but KiCad lacks|
|T-06|Decide when to update the server (e.g. monthly, or only for fixes we need)|It changes fast (v2.x releases are frequent); pinning keeps sessions reproducible|Open|
|T-07|Claude Desktop: install KiCad MCP there too, or keep Desktop for research only?|Desktop is the research and iteration client; its MCP access is optional, and it shouldn't edit files concurrently with Claude Code (3.4)|**Partly closed 2026-10-26:** Desktop repointed to the repo's `docs/`. Desktop does research and writes results into the pin-map doc (its research queue is Section 10C there); Claude Code does KiCad and git. Desktop has no KiCad MCP|
|T-08|Hash-locked Python dependencies for the server (the JLCPCB build installs from a private, hash-locked copy)|npm is lock-file pinned (`npm ci`), but `pip install -r requirements.txt` takes whatever versions resolve at install time, so two machines can differ|Open: generate `requirements.lock` with hashes (`pip-compile --generate-hashes`), install with `--require-hashes`|

---

## 10. Activity log

|Date|What was done|By|
|---|---|---|
|2026-10-26|Read the JLCPCB "KiCad MCP with Claude Code" article. Chose mixelpixx/KiCAD-MCP-Server, which has the widest feature set but write access from the start, over read-only alternatives; the risk is mitigated with git and per-sheet checks|Landon + Claude Code|
|2026-10-26|Cloned server v2.8.3 (628d320) to `%USERPROFILE%\mcp-servers`. Security review (Section 4)|Claude Code|
|2026-10-26|`npm ci` + build. Python deps installed into KiCad 10's Python 3.11.5 (`--user`)|Claude Code|
|2026-10-27|Series-M schematic built: 5 sheets, **0 netlist differences** against the plaintext, **0 ERC violations**. Power was first built with MCP batches; MCU was lost to an MCP timeout (0-byte file), so all sheets are now generated by `tools/gen_sheet_from_plaintext.py`. New `tools/netlist_diff.py` (T-05). NZ MCU symbol: VREFHI pins retyped `input`. PWR_FLAGs on GND, VIN_P, +1V2, +3V3A|Claude Code|
|2026-10-27|[redacted R-01: series form factor (edge pad map, module footprint)]|Claude Code|
|2026-10-27|Project renamed `hardware/series-m/` (Series-M Board); title blocks set in the schematic and PCB; both still load in kicad-cli|Claude Code|
|2026-10-27|`hardware/mcu-core/` created with the MCP's `create_project`; project `sym-lib-table` / `fp-lib-table` added by hand with `${KIPRJMOD}`-relative paths to `lib/` (the MCP tool writes absolute paths). kicad-cli loads the schematic|Claude Code|
|2026-10-26|Registered `kicad` at user scope in Claude Code. `claude mcp list` → Connected|Claude Code|
|2026-10-26|KiCad API enabled. Live check: `backend: ipc`, `ipc_connected: true`, `realtime_sync: true`, KiCad PID 16656 detected|Landon + Claude Code|
|2026-10-26|Library survey: KiCad 10 has no TMS320F28 or AMC0xxx symbols and no clock fan-out buffer. It has UCC21520, REF5030, CAN transceivers, AM26LV32 and LDOs, plus the `LQFP-176-1EP_24x24mm_P0.5mm_EP6.6x6.6mm` footprint|Claude Code|
|2026-10-26|Pin-map doc updated to v1.2 (two-board split, J1, open items, design log). This document created|Claude Code|
|2026-10-26|Claude Desktop researched the open items: pin-map doc v1.3 (10B research results, J1 64-position map, pin-list CSV)|Landon + Claude Desktop|
|2026-10-26|Standalone Claude Code CLI 2.1.310 installed; `%USERPROFILE%\.local\bin` added to user PATH; `claude mcp get kicad` → Connected|Claude Code|
|2026-10-26|Git repo created at `Documents\Board-M-F28386D` (docs/, hardware/, lib/, tools/, KiCad .gitignore/.gitattributes). Docs copied in from OneDrive (OneDrive originals left in place, now stale). Local git identity set for this repo only|Claude Code|
|2026-10-26|Remote added and pushed: [redacted R-02: private repo URL]. Claude Desktop repointed to the repo's `docs/`|Landon + Claude Code|
|2026-10-26|Pin-map doc v1.4 (Landon's review of v1.3 proposals) and v1.5 (libraries)|Claude Code|
|2026-10-26|Ultra Librarian downloads (KiCad v6+ format) for F28386DPTPS, AMC0106M05, AMC0211R, AMC0306M05, TPS2553, LMK1C1106 → `lib/vendor/`. `tools/build_nz_lib.py` builds `lib/symbols/NZ.kicad_sym` (9 symbols) and `lib/footprints/NZ.pretty` (6 footprints). Loads cleanly in `kicad-cli` 10 (`sym export svg`, `fp export svg`). Not yet registered in a project library table (no project yet)|Landon + Claude Code|
|2026-10-26|`Plaintext Schematics - Control Board.md` created: six control-board sheets as ASCII diagrams, parts tables (symbol + footprint IDs checked to exist in KiCad 10 / NZ libs) and exact netlists (all 177 U201 pins accounted for). It's the build input for MCP sessions and the golden netlist for T-05|Claude Code|
|2026-10-26|Both source articles re-read in full against this document. Added: datasheet review before generation, label-overlap check, PCB loop (sizing, placement, routing rules, DRC + parity, silkscreen, manufacturing outputs), kicad-skip API cheat sheet, T-08 (hash-locked pip deps), article URLs|Claude Code|

---

## Sources

- JLCPCB blog, ["KiCad MCP: How to Design a PCB with Claude Code [Step-by-Step]"](https://jlcpcb.com/blog/kicad-mcp-how-to-design-a-pcb-with-claude-code) (2026-10-14, KiCad 10.0.4). Setup safety, connection problems, the XL4015 case study (schematic → placement → routing → DRC → silkscreen) and its seven failure modes. Servers it compared: [oaslananka/kicad-mcp-pro](https://github.com/oaslananka/kicad-mcp-pro) (read-only by default, write and manufacturing as opt-in profiles; the one it used), Seeed-Studio/kicad-mcp-server (mainly analysis), mixelpixx/KiCAD-MCP-Server (full read/write; the one used here), lamaalrajih/kicad-mcp (stale). Fully re-read 2026-10-26.
- Pat Deegan, ["Scripting for Kicad Schematics in Python"](https://inductive-kickback.com/2024/02/scripting-for-kicad-schematics-in-python/), Inductive-Kickback.com (2024-02-09). kicad-skip API and limits (Section 7 cheat sheet). Fully re-read 2026-10-26.
- mixelpixx/KiCAD-MCP-Server docs at commit 628d320, read locally in `%USERPROFILE%\mcp-servers\KiCAD-MCP-Server`: `README.md` (Toolboxes, IPC Backend, Claude Code setup), `docs/HEADLESS_AUTHORING.md`, `docs/KNOWN_ISSUES.md`, `docs/IPC_BACKEND_STATUS.md`, `docs/REALTIME_WORKFLOW.md`. Online: [github.com/mixelpixx/KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server)
- [KiCad dev docs: IPC API for add-on developers](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/). The IPC API is implemented in the PCB editor only.
- [KiCad forum: KiCad Schematic Python API](https://forum.kicad.info/t/kicad-schematic-python-api/68203). Schematic API work is not yet in an official release.
- [kicad-skip on PyPI](https://pypi.org/project/kicad-skip) and [GitHub](https://github.com/psychogenic/kicad-skip); [activity summary](https://gittrend.io/repo/psychogenic/kicad-skip)
- [Claude Code docs: MCP](https://code.claude.com/docs/en/mcp). Scopes, `claude mcp add`, `.mcp.json`, `MAX_MCP_OUTPUT_TOKENS`, timeouts, tool search.
- KiCad forum on design blocks: [KiCad 10.0.4 Design Block Problems](https://forum.kicad.info/t/kicad-10-0-4-design-block-problems/70883), [IP Libraries](https://forum.kicad.info/t/ip-libraries/50241)
