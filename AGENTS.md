# AI Agent Takeover Guide — Yantrika Line Follower

Start here. The current baseline is **Revision 13** (routed 2-layer through-hole PCB with high-side P-MOSFET power switch). Read [README.md](README.md) and [HARDWARE.md](HARDWARE.md) for full human context, and [SETUP.md](SETUP.md) for commands and bring-up rules. Do **not** search inside `.tools/` during design work.

## Choose the source for the task

| Task | Source |
|---|---|
| Inspect / route / change PCB, traces, copper pours, or silkscreen | `draft/route13.py` generates `draft/Access13_HighSideSwitch.kicad_pcb` from `draft/base/placement_base.kicad_pcb`. Coordinates are mm relative to board origin `(148, 65)`. |
| Check wiring or pin assignments | `draft/connections.csv`, `HARDWARE.md`, `Plan.md`, and `Connection.png`. |
| Edit circuit / schematic | `draft/build.py` generates `draft/Carrier.kicad_sch`, `draft/LF.kicad_sym`, and `draft/connections.csv`. Update `draft/check.py` to match any intentional wiring change. |
| Verify baseline | `draft/Carrier.rpt` (ERC: `0/0`), `draft/Access13_HighSideSwitch.rpt` (DRC `--severity-all`: `0` violations, `0` unconnected, `0` footprint errors), `Sensor.png` (LFS-16A dimensions). |
| Unrouted placement base | `draft/base/placement_base.kicad_pcb` (outline + mounting holes + base component placement loaded by `route13.py`). |

## Current design (Rev 13)

- **Board:** 2-layer FR-4, 1 oz copper, `122 × 78 mm` (`122.15 × 78.15 mm` outline bbox), **29 through-hole footprints**, **261 track segments**, **49 vias** (33 `GND` stitching), `0` DRC violations, `0` unconnected pads, `0` footprint errors.
- **High-side power switch (resolved in Rev 13):** `SW1` (`SS12D00G3`) is **gate-only** (`~0.18 mA`, `pad 1 = /GND`, `pad 2 = /PWR_GATE`, `pad 3 = NC`). `Q2` (`IPP80P03P4L-04`, TO-220 `G-D-S`, **metal tab = `/VBAT_SW`**) switches battery load with `R4` (`47 kΩ` pull-up from `/BAT_POS` to `/PWR_GATE`). Drop-in alts: `IPP120P04P4L-03`, `NDP6020P` (do **not** use non-logic-level `IRF9Z34N`/`IRF9540`).
- **Mechanical:** `13.2 mm` central fan hole (`40 mm` sweep), 4× `1.0 mm` fan holes (`32 mm` square pitch assumed), 4× `2.0 mm` front sensor rod holes, 4× `2.0 mm` N20 clamp holes (`18 mm` pitch), `66 × 13 × 17 mm` rear 2S battery bay, front Nano USB with `18 mm` plug approach.
- **Connectors:** `J1` 1×8 pin header (LFS-16A), `J2` XT30UPB-M (**swapped logical pin mapping**: physical pad 1 = `GND`, pad 2 = `BAT_POS`), `J3`/`J4`/`J5` JST-PH 2 mm vertical headers.

## Important rules before editing or syncing

- **Check for `.lck` files and running `pcbnew`** before writing any `.kicad_pcb` file. Never overwrite an open/locked board.
- **Back up before regenerating:** save a copy before running `draft/build.py` or `draft/route13.py` because both overwrite their outputs. Preserve routed revisions separately (e.g., `Access14_*.kicad_pcb`).
- **Do NOT run KiCad *Update PCB from Schematic*** until the `J2` XT30 pin swap and footprint overrides (`U3`/`U4`, `SW1`, `J2`–`J5`) are reconciled.
- **KiCad Python caveat:** In KiCad 10 `pcbnew`, always call `via.GetWidth(k.F_Cu)` (with a layer argument) — calling `GetWidth()` with no argument triggers a modal wx assert that hangs headless scripts. Use `ZONE.SetDoNotAllowZoneFills()` and `ZONE.SetAssignedPriority()`.
- **Tooling:** Skip `.tools/` MCP; use KiCad's bundled Python and `kicad-cli` directly (`draft/sym-lib-table` and `draft/fp-lib-table` use `${KIPRJMOD}`).

## Remaining hardware checks (fabrication NOT yet approved)

Confirm before exporting Gerbers: measured fan mount pitch (`32 mm` assumed), actual `MP1584` hole sizes/polarity (`U3`/`U4`), `TB6612` pin order (`U2`), Nano clone pin order/USB backfeed/plug fit (`U1`), N20 clamp drill (`2 mm` assumed), motor connector ratings (`J3`/`J4`/`J5`), and measured startup/stall currents for final copper sizing.

## Verification commands

```powershell
# Only if schematic changed (draft/build.py):
python draft/build.py
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' sch export netlist --format kicadxml -o draft/Carrier.xml draft/Carrier.kicad_sch
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' sch erc -o draft/Carrier.rpt draft/Carrier.kicad_sch
python draft/check.py

# Regenerate & check PCB (close PCB Editor first!):
& 'C:/Program Files/KiCad/10.0/bin/python.exe' draft/route13.py
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' pcb drc --severity-all -o draft/Access13_HighSideSwitch.rpt draft/Access13_HighSideSwitch.kicad_pcb
```

Expected passing checks: `0 Errors 0 Warnings` (ERC), `97 connected terminals match 29 nets` / `Wiring review passed` (`check.py`), `0 DRC violations` / `0 unconnected pads` / `0 Footprint errors` (DRC). Review 1:1 PDFs and 3D renders visually after any change, and update this file when a new revision is accepted.
