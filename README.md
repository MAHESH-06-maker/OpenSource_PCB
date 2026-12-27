# Yantrika Line Follower — Carrier PCB (Revision 15)

Open-source **132 × 91 mm** KiCad 10 carrier PCB for a high-speed maze/line-following robot built around an **Arduino Nano (ATmega328P)**, a **SparkFun TB6612FNG** dual motor driver, a **Robo Junkies LFS-16A** 16-channel multiplexed IR sensor array, two **N20** drive motors, an **8520** coreless suction fan driven through an **IRLZ44N** low-side MOSFET, dual **MP1584EN** buck regulators (`5.00 V` logic and `3.70 V` suction), a board-mounted **SS12D10** power slide switch, and four tactile control buttons.

![Rev 15 Carrier PCB — Top Render](rev15/Top.png)

> **Status:** Active routed draft (**Rev 15**). Verification passes with **95 connected terminals on 29 nets**, **0 ERC messages**, **0 DRC violations**, **0 unconnected pads**, and **0 schematic parity issues**. Physical fit, switch DC/inrush ratings, polarity, and motor load checks remain required before fabrication and battery operation — see [HARDWARE.md](HARDWARE.md).

---

## Complete Real-Wire Connection Diagram

Every connection across all **28 components** (**95 connected pins, 11 NC pins, 29 nets**) is drawn end-to-end below to match `rev15/connections.csv` and `rev15/Carrier.kicad_pcb`:

![Rev 15 Real-Wire Connection Diagram](rev15/ConnectionDiagram.png)

---

## Hardware Architecture at a Glance

| Subsystem | Parts | Notes |
|---|---|---|
| Controller | `U1` Arduino Nano (ATmega328P) | `VIN` unused; powered via `5V` pin from `U3` |
| Line Sensor | `J1` Robo Junkies LFS-16A (1×8) | Top view left → right: `EN, S3, S2, S1, S0, SIG, +5V, GND` (square pin `1` = `GND` on the right); `EN` tied to `GND` |
| Motor Driver | `U2` SparkFun TB6612FNG | Breakout order matches SparkFun (`BO2` above `BO1` on the left); `STBY` tied to `+5V_LOGIC` |
| Drive Motors | `J3` Left N20, `J4` Right N20 | 2-pin 2.54 mm RASHRI straight headers; top-mounted sideways (`15 L × 12 W mm` box), `26.6 × 11.5 mm` clamp (`8.5 mm` slotted ears, `18.0 mm` pitch, `Ø2.0 mm` holes) |
| Suction Fan | `J5` 8520 motor, `Q1` IRLZ44N, `D1` 1N5822 | Low-side PWM via `D3 → R1 (220 Ω) → GATE`, `R2 (10 kΩ)` pull-down; `D1` striped cathode (`K`) to `+3V7_SUCTION`; off-board `100 nF` cap across motor terminals |
| Power Input | `J2` AMASS XT30UPB-M, `SW1` SS12D10 | 2S LiPo (up to `8.4 V`); `J2.1 = GND`, `J2.2 = BAT_POS → SW1.2 (center) → SW1.1 (VBAT_SW)`; `SW1.3` is NC (can be live when OFF) |
| Regulators | `U3` MP1584 (`5.00 V`), `U4` MP1584 (`3.70 V`) | `OUT+`/`OUT−` on left, `IN+`/`IN−` on right (verify bottom silkscreen polarity before soldering) |
| Decoupling | `C1–C4` | `C1 = 470 µF/16 V` (`3.7 V`), `C2 = 470 µF/16 V` (`VBAT_SW`), `C3 = 220 µF/10 V` (`5 V`), `C4 = 100 nF` disc (`5 V` near `J1`) |
| Status LED | `R3` `330 Ω`, `D2` 3 mm red LED | `D13 → R3 → D2 (A → K) → GND` |
| Test Points | `TP1–TP4` | `TP1 = VBAT_SW`, `TP2 = +5V_LOGIC`, `TP3 = +3V7_SUCTION`, `TP4 = GND` |

### Button Assignments & Intended Firmware Sequence

All four tactile switches (`SW2–SW5`) pull their Nano input to `GND` — configure with `INPUT_PULLUP` and debounce one press event per release (`A5` is used as a digital input).

| Button | Nano Pin | Action |
|---|---|---|
| `SW2` FAN | `D2` | Toggle suction fan on each press (starts off; `D3` drives `Q1`) |
| `SW3` LEFT | `D4` | Start left-hand dry run after calibration |
| `SW4` RIGHT | `D12` | Start right-hand dry run after calibration |
| `SW5` REPLAY | `A5` | Start optimized replay after a completed dry run and manual repositioning |

Intended firmware flow: calibrate via one 360° spin on power-up → wait for `LEFT` or `RIGHT` → record the dry run and optimize the route in RAM → return robot to start and press `REPLAY`. *(The carrier provides inputs only; firmware must implement calibration, turn estimation, path recording, optimization, and replay.)*

---

## Key Files

| File | Purpose |
|---|---|
| [rev15/Carrier.kicad_pro](rev15/Carrier.kicad_pro) | Active KiCad 10 project |
| [rev15/Carrier.kicad_pcb](rev15/Carrier.kicad_pcb) | Authoritative routed PCB layout source |
| [rev15/Carrier.kicad_sch](rev15/Carrier.kicad_sch) | Generated schematic (source: `rev15/build.py`) |
| [rev15/connections.csv](rev15/connections.csv) | Complete pin schedule (`28` parts, `106` pin rows, `29` nets) |
| [rev15/CarrierParts.pretty](rev15/CarrierParts.pretty) | Project-specific footprints (`Driver_SF11`, `MP1584_22098`, `Motor_254`, `SS12D10`) |
| [rev15/ConnectionDiagram.png](rev15/ConnectionDiagram.png) | Real-photo end-to-end wiring diagram |
| [rev15/Top.png](rev15/Top.png) | Top 3D render of Rev 15 PCB |
| [rev15/Fit.pdf](rev15/Fit.pdf) | **1:1** mechanical fit check sheet |
| [Sensor.png](Sensor.png) | LFS-16A mechanical mounting & hole dimensions reference |
| [HARDWARE.md](HARDWARE.md) | Footprint assumptions, pin orientation notes, and fabrication holds |
| [rev15/Breadboard.md](rev15/Breadboard.md) | Rail voltages, bench bring-up procedure, buttons, and rod-hole coordinates |
| [SETUP.md](SETUP.md) | KiCad CLI build, netlist, check, ERC, and DRC commands |
| [AGENTS.md](AGENTS.md) | Takeover instructions and guardrails for AI agents |
| [rev15/build.py](rev15/build.py) | Generates `Carrier.kicad_sch`, `LF.kicad_sym`, and `connections.csv` |
| [rev15/check.py](rev15/check.py) | Automated netlist-to-pin-schedule verifier |
| [rev15/ERC.rpt](rev15/ERC.rpt) / [rev15/DRC.rpt](rev15/DRC.rpt) | Latest saved ERC and DRC-with-parity reports |

---

## Normal User Guide (Inspect, Print & Bench Bring-Up)

### 1. Prerequisites
- Install **[KiCad 10.0](https://www.kicad.org/)** (`C:/Program Files/KiCad/10.0/` on Windows).

### 2. Opening & Reviewing the Project
1. Clone this repository:
   ```powershell
   git clone https://github.com/yantrika/OpenSource_PCB_Yantrika.git
   cd OpenSource_PCB_Yantrika
   ```
2. Open **`rev15/Carrier.kicad_pro`** in KiCad 10.
3. Open the PCB (`Carrier.kicad_pcb`) and schematic (`Carrier.kicad_sch`), or browse [ConnectionDiagram.png](rev15/ConnectionDiagram.png) and [Top.png](rev15/Top.png) directly without installing KiCad.

### 3. Mechanical Fit Check (Before Ordering)
1. Print **[rev15/Fit.pdf](rev15/Fit.pdf)** at **100% scale** (disable "Fit to page" / verify the `50 mm` scale bar with a ruler).
2. Test-fit the actual parts on paper against the footprints:
   - `J2` vertical XT30UPB-M (5 mm centers) and `SW1` SS12D10 (provisional 5 mm pitch — check vs. 4.7 mm variants)
   - `J3–J5` RASHRI 2-pin 2.54 mm straight headers and latch direction
   - `U2` SparkFun TB6612FNG breakout order and `U3`/`U4` MP1584 hole spacing and silkscreen polarity
   - Sensor rods on 50 mm centers and four 2.7 mm cap holes on a 40 x 6 mm pattern. Print the [fit sheet](rev15/Fit.pdf) to check the rod and cap footprint.
   - Motor clamps (`26.6 × 11.5 mm`, `8.5 mm` slotted ears, `18.0 mm` pitch, `4 × Ø2.0 mm` — confirm M2 clearance) and fan mounting pattern (`32 mm`)

### 4. First Power-Up Safety Checklist
1. **Unplug** the Nano, motor driver, sensor, and motors. Use a **current-limited bench supply** with USB disconnected.
2. Verify continuity with power off: `J2.1 (−)` to `TP4 (GND)`, `J2.2 (+)` to `SW1.2 (center)`, and `OFF` opens the path to `TP1`. Confirm `J3/J4/J5` harness wire continuity to numbered pads (do not trust wire colors).
3. Power on and verify `TP1` switches with `SW1`.
4. Trim **`U3`** to **`5.00 V`** at `TP2` and **`U4`** to **`3.70 V`** at `TP3` independently **before** inserting any electronics.
5. Check regulation from intended low-battery voltage up to `8.4 V`, confirm N20 winding/stall ratings, and confirm the exact **SS12D10 DC load/inrush rating** before battery motor tests. Keep the fan guarded and wheels raised.

Full bench instructions live in [rev15/Breadboard.md](rev15/Breadboard.md).

---

## AI Agent Setup & Takeover Guide

If you are an AI coding or hardware agent taking over this repository, follow these rules strictly (full summary in [AGENTS.md](AGENTS.md)):

### Environment & Constraints
- **Target CAD tool:** KiCad 10.0 (`$bin = 'C:/Program Files/KiCad/10.0/bin'`). Always use KiCad's bundled Python (`"$bin/python.exe"`) and `kicad-cli.exe`.
- **Single source of truth:**
  - Layout & routing: edit **`rev15/Carrier.kicad_pcb`** directly.
  - Circuit/netlist changes: edit **`rev15/build.py`** first (it regenerates `Carrier.kicad_sch`, `LF.kicad_sym`, and `connections.csv`), then update **`rev15/check.py`** for intentional wiring changes and reconcile `Carrier.kicad_pcb` before checking parity.
- **Required safety checks before scripting the PCB:**
  1. Verify no `kicad` / `pcbnew` process is running and no `rev15/*.lck` files exist.
  2. Store backups **outside** the repository folder (keep one working board in `rev15/`).
- **Skip `.tools/`** during normal design work.
- **KiCad 10 Python gotcha:** always pass a layer to `via.GetWidth(k.F_Cu)`. Use `k.F_SilkS` for the front silkscreen layer ID.

### Standard Read Order on Takeover
1. [AGENTS.md](AGENTS.md) — workflow rules & gotchas
2. [HARDWARE.md](HARDWARE.md) — footprint assumptions, pinouts & fabrication holds
3. [rev15/Breadboard.md](rev15/Breadboard.md) — power rails, buttons, firmware sequence & coordinates
4. [SETUP.md](SETUP.md) — verification commands & expected counts
5. [Sensor.png](Sensor.png) — LFS-16A mounting reference

### Verification Commands (Windows PowerShell)

Run from the repository root after any schematic or PCB change:

```powershell
$bin = 'C:/Program Files/KiCad/10.0/bin'
& "$bin/kicad-cli.exe" sch export netlist --format kicadxml -o rev15/Carrier.xml rev15/Carrier.kicad_sch
& "$bin/python.exe" rev15/check.py
& "$bin/kicad-cli.exe" sch erc --severity-all -o rev15/ERC.rpt rev15/Carrier.kicad_sch
& "$bin/kicad-cli.exe" pcb drc --severity-all --schematic-parity --refill-zones -o rev15/DRC.rpt rev15/Carrier.kicad_pcb
```

Expected results:
- `check.py`: **`95 connected terminals match 29 nets`** and **`Wiring review passed`**
- `ERC.rpt`: **`0 Errors, 0 Warnings`**
- `DRC.rpt`: **`0 DRC violations`**, **`0 unconnected pads`**, **`0 Footprint errors`**, **`0 schematic parity issues`**

If `rev15/build.py` was modified, run it **before** the verification block above:

```powershell
& "C:/Program Files/KiCad/10.0/bin/python.exe" rev15/build.py
```

### Regenerate & Visually Review Outputs

After changing `rev15/Carrier.kicad_pcb`, regenerate and inspect both the 1:1 fit sheet and top render:

```powershell
$bin = 'C:/Program Files/KiCad/10.0/bin'
& "$bin/kicad-cli.exe" pcb export pdf --mode-single --scale 1 --drill-shape-opt 2 --check-zones -l "F.Cu,User.Drawings,Edge.Cuts" -o rev15/Fit.pdf rev15/Carrier.kicad_pcb
& "$bin/kicad-cli.exe" pcb render --side top -w 1288 -h 928 --quality basic --background transparent --zoom 1 -o rev15/Top.png rev15/Carrier.kicad_pcb
```

Keep [HARDWARE.md](HARDWARE.md), [rev15/Breadboard.md](rev15/Breadboard.md), and this README synchronized whenever pinouts, footprints, or wiring change. *(Note: if the PCB wiring changes, regenerate [rev15/ConnectionDiagram.png](rev15/ConnectionDiagram.png) as well so it stays accurate against `rev15/connections.csv`.)*

---

## License

Released under the [MIT License](LICENSE).
