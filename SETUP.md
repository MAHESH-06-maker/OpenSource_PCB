# Setup Guide — Humans, KiCad, AI Agents & Bring-Up

This guide walks anyone receiving this project (as a folder or ZIP) through opening, editing, regenerating, handing it off to an AI agent, and safely bringing up the assembled board.

---

## 1. Prerequisites

| Tool | Required? | Notes |
|---|---|---|
| **KiCad 10.x** *(tested on `10.0.9`)* | **Yes** | Includes `kicad`, `pcbnew`, `eeschema`, `kicad-cli`, and bundled Python 3.11 with `pcbnew` module |
| **Python 3.x** *(standard library only)* | Optional | Needed only to run `draft/build.py` and `draft/check.py` (KiCad's bundled Python works too) |
| **Node.js + `.tools/` MCP** | Optional | Not required! Direct `pcbnew` + `kicad-cli` scripting works without MCP |

---

## 2. Opening & Editing in KiCad (GUI)

The project uses relative `${KIPRJMOD}` paths in [draft/sym-lib-table](draft/sym-lib-table) and [draft/fp-lib-table](draft/fp-lib-table), so unzipping it anywhere on Windows, macOS, or Linux works immediately with **no library path setup**.

1. **Unzip** the project folder anywhere without restricted permissions (e.g., `Desktop/Line Follower/` or `~/projects/Line Follower/`).
2. **To view/edit the PCB:** Open KiCad → *File → Open Board* → select **`draft/Access13_HighSideSwitch.kicad_pcb`** *(or open **`draft/Access13_HighSideSwitch.kicad_pro`** to also load its saved netclass rules and DRC settings)*.
3. **To view/edit the schematic:** Open KiCad → *File → Open Project* → select **`draft/Carrier.kicad_pro`**, then open **`Carrier.kicad_sch`**.
4. **Before editing:** save a backup copy first — and keep in mind that re-running `draft/build.py` overwrites `Carrier.kicad_sch`/`LF.kicad_sym`/`connections.csv`, and re-running `draft/route13.py` overwrites `Access13_HighSideSwitch.kicad_pcb`. Close the PCB editor before running `route13.py`.
5. **Do NOT click *Update PCB from Schematic*** yet — read [HARDWARE.md §6](HARDWARE.md#6-known-quirks-before-syncing-or-fabricating) (`J2` XT30 pin swap & overridden footprints).

---

## 3. Regenerating & Verifying from Command Line

### Windows PowerShell (default KiCad 10 install path)

Run from the project root (`Line Follower/`):

```powershell
# 1. Regenerate schematic, symbol library & connections.csv (only if you edited draft/build.py)
python draft/build.py

# 2. Export fresh XML netlist, run ERC, and plot schematic PDF
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' sch export netlist --format kicadxml -o draft/Carrier.xml draft/Carrier.kicad_sch
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' sch erc -o draft/Carrier.rpt draft/Carrier.kicad_sch
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' sch export pdf -o draft/Carrier.pdf draft/Carrier.kicad_sch

# 3. Verify schematic XML vs connections.csv vs hand-transcribed wiring table
python draft/check.py

# 4. Regenerate & route Rev 13 PCB (CLOSE KiCad PCB Editor first!)
& 'C:/Program Files/KiCad/10.0/bin/python.exe' draft/route13.py

# 5. Run full DRC (Errors, Warnings & Exclusions)
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' pcb drc --severity-all -o draft/Access13_HighSideSwitch.rpt draft/Access13_HighSideSwitch.kicad_pcb

# 6. Export 1:1 review PDFs & 3D PNG renders
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' pcb export pdf --output draft/Access13_HighSideSwitch_Sheet.pdf --layers 'F.Cu,B.Cu,F.SilkS,Edge.Cuts,User.Drawings' --mode-single --scale 1 --check-zones --drill-shape-opt 2 --no-property-popups draft/Access13_HighSideSwitch.kicad_pcb
& 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe' pcb render --output draft/Access13_HighSideSwitch_Top.png --width 1800 --height 1200 --side top --background opaque --quality basic --zoom 1.0 draft/Access13_HighSideSwitch.kicad_pcb
```

### macOS / Linux equivalents
Replace:
- `'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'` → `kicad-cli` *(or `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` on macOS)*
- `'C:/Program Files/KiCad/10.0/bin/python.exe'` → `python3` with KiCad's `pcbnew` site-packages *(or `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3` on macOS)*

### Expected passing output
- `Carrier.rpt`: `** ERC messages: 0  Errors 0  Warnings 0`
- `check.py`: `97 connected terminals match 29 nets` and `Wiring review passed`
- `Access13_HighSideSwitch.rpt`: `0 DRC violations`, `0 unconnected pads`, `0 Footprint errors`

---

## 4. Setting Up an AI Coding Agent to Take Over

This repo is **agent-agnostic** and works with **Codex**, **OpenCode**, **Antigravity**, **Cursor**, **Claude Code**, etc. — no MCP server or vendor-specific config is required.

1. Open your AI agent with the project root (`Line Follower/`) as the workspace.
2. Tell it: *"Read `AGENTS.md`, `README.md`, and `HARDWARE.md` first, then help me with `<your task>`."*
3. Everything runs directly through KiCad's bundled Python (`pcbnew`) and `kicad-cli`, which is deterministic and works offline on any OS.
4. Close the KiCad PCB Editor before asking an agent to run `draft/route13.py` or edit `.kicad_pcb` files so `.lck` locks don't conflict with unsaved GUI state.
5. *(Optional note: if you re-export `draft/Carrier.xml` on your PC, KiCad writes your local file path into the XML `<source>` header — normal behavior.)*

---

## 5. Exporting Fabrication Files (ONLY After Hardware Checks!)

Once you finish the [Pre-Fabrication Checklist](README.md#pre-fabrication-checklist):

```powershell
$cli = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
$pcb = 'draft/Access13_HighSideSwitch.kicad_pcb'
New-Item -ItemType Directory -Force -Path fab | Out-Null
& $cli pcb export gerbers --output fab/ --layers 'F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts' --check-zones $pcb
& $cli pcb export drill --output fab/ --format excellon --drill-origin absolute --excellon-separate-th $pcb
```

Zip the contents of `fab/` and upload to your PCB fab (2-layer, `1.6 mm` FR-4, `1 oz` copper, ENIG or HASL).

---

## 6. Zipping and Sharing the Project

Do **not** include `.tools/` (if present locally), `.lck` lock files, `__pycache__/`, or `.kicad_prl` UI cache files. From the project root in PowerShell:

```powershell
$dst = "..\Yantrika_LineFollower_Rev13.zip"
if (Test-Path $dst) { Remove-Item $dst }
$items = Get-ChildItem -Force | Where-Object { $_.Name -ne '.tools' }
Compress-Archive -Path $items.FullName -DestinationPath $dst
```

*(Resulting archive is only ~2 MB and contains everything needed to view, edit, rebuild, verify, and continue the project with any AI agent. Close KiCad first so no `.lck` files exist. If publishing on GitHub/GitLab, `.gitignore` already excludes all machine-local files.)*

---

## 7. Safe First Power-On / Bring-Up Checklist

Follow this exact order after soldering so you don't damage the Nano or sensor bar:

1. **Visual & continuity check (NO battery, NO Nano/sensor/modules plugged in):** Check solder bridges, polarity of `J2`, `C1`–`C3`, `D1`, `D2`, `Q1`, `Q2`. Confirm no short between `BAT_POS`–`GND`, `VBAT_SW`–`GND`, `+5V_LOGIC`–`GND`, or `+3V7_SUCTION`–`GND`.
2. **Power switch check:** Slide `SW1` to OFF (front). Plug in a current-limited bench supply (`7.4 V`, `0.5 A` limit) or 2S LiPo via `J2`. Confirm `TP1` (`VBAT_SW`) reads `~0 V`. Slide `SW1` to ON (rear) — confirm `TP1` matches supply voltage.
3. **Calibrate both bucks (`U3`, `U4`) BEFORE inserting Nano/sensor:**
   - Adjust `U3` trim pot until `TP2` (`+5V_LOGIC`) reads **`5.00 V`**.
   - Adjust `U4` trim pot until `TP3` (`+3V7_SUCTION`) reads **`3.70 V`**.
   - Verify both under a small resistive load or test fan, not just unloaded.
4. **Insert `U1` (Nano), `U2` (TB6612), and `J1` (LFS-16A)** with power OFF. Re-verify `SW1` → ON brings up `5.0 V` without sagging or overheating.
5. **Firmware checks:** Test status LED (`D13`), buttons (`D2`, `D4`, `D12`, `INPUT_PULLUP`), and all 16 LFS-16A channels (`A0` + `A1`–`A4` mux).
6. **Motor checks (wheels off the ground!):** Test left (`J3`) and right (`J4`) motors individually; reverse connector or firmware direction if backward.
7. **Suction check:** Confirm the `100 nF` ceramic cap is soldered across the 8520 motor terminals; ramp `D3` PWM slowly while checking `U4`, `Q1`, `D1`, `Q2`, and `J5` temperatures.
8. **Tab reminder:** Never lay metal tools or loose screws across `Q2`'s tab (`VBAT_SW` is live whenever `SW1` is ON).
