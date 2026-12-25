# Yantrika Line Follower — Carrier PCB (Rev 13 Draft)

A compact, **two-layer, 100% through-hole carrier PCB** (`122 × 78 mm`) that also acts as the main chassis for a high-speed line-follower robot with a central suction fan. Designed and verified in **KiCad 10.0**.

> **Status:** Routed draft (**Rev 13**) with **0 ERC errors**, **0 DRC violations**, and **0 unconnected pads**. **Not yet approved for fabrication** until the physical measurements listed in [Pre-fabrication checklist](#pre-fabrication-checklist) are verified on your actual parts.

![Rev 13 Top View](draft/Access13_HighSideSwitch_Top.png)

---

## Start Here — What to Open

| If you want to... | Open this file |
|---|---|
| **Edit or inspect the PCB layout** | [draft/Access13_HighSideSwitch.kicad_pcb](draft/Access13_HighSideSwitch.kicad_pcb) *(or [Access13_HighSideSwitch.kicad_pro](draft/Access13_HighSideSwitch.kicad_pro) for its saved netclass rules)* |
| **Edit or inspect the schematic** | [draft/Carrier.kicad_pro](draft/Carrier.kicad_pro) → [draft/Carrier.kicad_sch](draft/Carrier.kicad_sch) |
| **Understand every component & wire** | [HARDWARE.md](HARDWARE.md) *(BOM, pin maps, power flow, netlist, PCB rules)* |
| **Set up KiCad, scripts, or an AI agent** | [SETUP.md](SETUP.md) *(also covers zipping & first power-on safety)* |
| **Print a 1:1 physical fit-check sheet** | [draft/Access13_HighSideSwitch_Sheet.pdf](draft/Access13_HighSideSwitch_Sheet.pdf) *(print at 100% scale)* |
| **View all PCB layers separately (1:1)** | [draft/Access13_HighSideSwitch.pdf](draft/Access13_HighSideSwitch.pdf) |
| **View schematic PDF** | [draft/Carrier.pdf](draft/Carrier.pdf) |
| **View 3D renders** | [Top](draft/Access13_HighSideSwitch_Top.png) · [Bottom](draft/Access13_HighSideSwitch_Bottom.png) · [Isometric](draft/Access13_HighSideSwitch_Iso.png) |
| **Hand this project to an AI agent** | [AGENTS.md](AGENTS.md) *(instructions for Codex / OpenCode / Antigravity / Cursor / Claude Code)* |

> **Important:** Do **not** click *Tools → Update PCB from Schematic* in KiCad until footprint overrides and the `J2` XT30 pin swap are reconciled (details in [HARDWARE.md](HARDWARE.md#known-quirks-before-syncing-or-fabricating)).

---

## Key Specifications

- **Board size:** `122 × 78 mm` (bounding box `122.15 × 78.15 mm` incl. outline stroke), 2-layer FR-4, 1 oz copper
- **Assembly:** 29 through-hole footprints (no bare ICs or SMD soldering)
- **Power input:** 2S LiPo (`7.4 V` nom, `8.4 V` max, `6.0 V` empty), `66 × 13 × 17 mm` rear bay, XT30UPB-M connector (`J2`)
- **Power switch (fixed in Rev 13):** Slide switch `SW1` (`SS12D00G3`) switches only **`0.18 mA`** of gate current on a high-side logic-level P-MOSFET **`Q2` (`IPP80P03P4L-04`)** with `R4 = 47 kΩ` pull-up
- **Regulated rails:** `MP1584` buck `U3` (`+5.0 V` logic/sensor), `MP1584` buck `U4` (`+3.7 V` suction fan)
- **Motor drive:** Socketed Arduino Nano (`U1`), TB6612FNG breakout (`U2`) for dual N20 motors (`J3`, `J4`), `IRLZ44N` low-side MOSFET (`Q1`) + `1N5822` flyback (`D1`) for 8520 suction motor (`J5`)
- **Mechanical cutouts:** `13.2 mm` central suction opening (`40 mm` fan sweep clear zone), 4× `1.0 mm` fan holes (`32 mm` square pattern assumed), 4× `2.0 mm` front sensor rod holes, 4× `2.0 mm` N20 clamp holes (`18 mm` pitch)

---

## Latest Verification Results (Rev 13)

| Check | Command | Result |
|---|---|---|
| Schematic ERC | `kicad-cli sch erc -o draft/Carrier.rpt draft/Carrier.kicad_sch` | **0 Errors, 0 Warnings** |
| Wiring cross-check | `python draft/check.py` | **97 connected terminals match 29 nets — passed** |
| PCB DRC (`--severity-all`) | `kicad-cli pcb drc --severity-all -o draft/Access13_HighSideSwitch.rpt draft/Access13_HighSideSwitch.kicad_pcb` | **0 DRC violations, 0 unconnected pads, 0 footprint errors** |
| XML ↔ PCB net equivalence | Automated script comparing `Carrier.xml` to `Access13` | **97/97 assigned pads, 29/29 nets, 29/29 footprints match** *(incl. intentional `J2` swap)* |

---

## Project Folder Map

```text
Line Follower/
├── README.md                              # You are here
├── HARDWARE.md                            # Complete BOM, connections, pin maps, PCB rules
├── SETUP.md                               # Setup guide (KiCad, scripts, AI agent, zip, bring-up)
├── AGENTS.md                              # Universal AI agent takeover guide (Rev 13)
├── Plan.md                                # Original reviewed engineering plan
├── Connection.png                         # Original wiring reference diagram
├── Sensor.png                             # LFS-16A sensor mechanical reference drawing
├── .gitignore                             # Excludes machine-local/generated artifacts for Git
├── .ignore                                # Excludes .tools/, *.kicad_prl, *.lck from search
└── draft/
    ├── Carrier.kicad_pro / .kicad_sch     # Active editable schematic project (0 ERC errors)
    ├── Carrier.xml / .rpt / .pdf          # Exported netlist XML, ERC report, schematic PDF
    ├── LF.kicad_sym                       # Custom schematic symbol library (${KIPRJMOD})
    ├── CarrierParts.pretty/               # Custom PCB footprints (${KIPRJMOD})
    ├── sym-lib-table / fp-lib-table       # Relative KiCad library tables (zip-portable)
    ├── connections.csv                    # Master pin-to-net schedule (97 connected terminals)
    ├── build.py / check.py / parts.py     # Schematic generator, verifier, footprint helper
    ├── route13.py                         # Rev 13 PCB generator & router
    ├── base/placement_base.kicad_pcb      # Unrouted board outline & footprint base for route13.py
    ├── Access13_HighSideSwitch.kicad_pcb  # ACTIVE routed PCB (Rev 13)
    ├── Access13_HighSideSwitch.kicad_pro  # Saved netclass & DRC settings for Rev 13
    ├── Access13_HighSideSwitch.rpt        # Full DRC report (0 violations, 0 unconnected)
    ├── Access13_HighSideSwitch.pdf        # 1:1 multipage layer review PDF
    ├── Access13_HighSideSwitch_Sheet.pdf  # 1:1 single-page composite fit-check sheet
    └── Access13_HighSideSwitch_*.png      # 3D renders (Top, Bottom, Iso)
```

---

## Revision Summary

- **Rev 11 (baseline):** Initial placement study (27 footprints, 92 pads, 78 unrouted). Flagged `SW1` (`0.3 A`) as undersized.
- **Rev 12 (superseded):** First fully routed draft with cleaned silkscreen and dual-layer `GND` pours; kept `SW1` as placeholder.
- **Rev 13 (current):** Fixed `SW1` with high-side logic-level P-MOSFET **`Q2` (`IPP80P03P4L-04`)** + **`R4` (`47 kΩ`)**. `SW1` now switches `0.18 mA` gate current only; unswitched `/BAT_POS` is ~40 mm shorter. ERC `0/0`, `check.py` passed (`97` terminals / `29` nets), DRC `0/0/0`. *(Superseded drafts removed for a clean open-source release; only the minimal `draft/base/placement_base.kicad_pcb` remains so `route13.py` stays reproducible.)*

---

## Pre-Fabrication Checklist

Before exporting Gerbers and ordering boards, confirm on your actual hardware:

- [ ] **Fan mount pattern:** measure actual mounting hole pitch (`32 mm` square assumed, `1.0 mm` drills)
- [ ] **MP1584 bucks (`U3`, `U4`):** verify board size, hole diameters, and `IN+`/`IN-`/`OUT+`/`OUT-` polarity
- [ ] **TB6612 breakout (`U2`):** confirm row spacing and exact pin order match `Driver_SF11`
- [ ] **Arduino Nano (`U1`):** confirm clone pin order, USB overhang, and 18 mm cable-plug clearance
- [ ] **N20 clamps & drills:** confirm `2.0 mm` drill diameter and `18 mm` hole spacing
- [ ] **Motor current & connectors:** measure N20 and 8520 startup/stall currents; confirm JST-PH headers (`J3`/`J4`/`J5`) and copper widths handle peak current
- [ ] **Print check:** print [draft/Access13_HighSideSwitch_Sheet.pdf](draft/Access13_HighSideSwitch_Sheet.pdf) at 100% scale and test-fit physical parts
- [ ] **Thermal / tab safety:** remember **`Q2`'s metal tab is live `VBAT_SW`** when switched ON

---

## Sharing as a ZIP or Publishing Open Source

A `.gitignore` is included to keep machine-local artifacts out of Git (`.tools/`, `*.lck`, `*.kicad_prl`, `__pycache__/`, `fab/`). When creating a ZIP, exclude `.tools/`, `*.lck`, and `*.kicad_prl` using the PowerShell snippet in [SETUP.md](SETUP.md#6-zipping-and-sharing-the-project) — the full clean repo is only **~2 MB zipped**.
