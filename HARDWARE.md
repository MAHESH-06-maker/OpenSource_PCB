# Hardware Reference — Components, Connections & PCB Rules (Rev 13)

Complete, plain-English hardware reference for the **Yantrika Line Follower** carrier PCB (`draft/Access13_HighSideSwitch.kicad_pcb` + `draft/Carrier.kicad_sch`). Every part, pin, net, and PCB rule below matches the verified design files.

---

## 1. How the Robot Works (Power & Signal Flow)

```mermaid
flowchart LR
    BAT["2S LiPo Battery<br/>7.4V nom / 8.4V max<br/>(J2 XT30)"] -->|"BAT_POS (2.0 mm)"| Q2["Q2 High-Side P-MOSFET<br/>IPP80P03P4L-04"]
    SW1["SW1 Slide Switch<br/>SS12D00G3 (0.18 mA)"] -->|"PWR_GATE + R4 47k"| Q2
    Q2 -->|"VBAT_SW (1.8 mm)"| U2["U2 TB6612FNG<br/>Motor Driver"]
    Q2 -->|"VBAT_SW (1.8 mm)"| U3["U3 MP1584 Buck<br/>Set to 5.0V"]
    Q2 -->|"VBAT_SW (1.8 mm)"| U4["U4 MP1584 Buck<br/>Set to 3.7V"]
    U3 -->|"+5V_LOGIC (1.0 mm)"| LOGIC["U1 Nano (5V) + J1 LFS-16A<br/>+ U2 VCC/STBY"]
    U4 -->|"+3V7_SUCTION (1.8 mm)"| FAN["J5 8520 Suction Motor<br/>+ D1 1N5822 Flyback"]
    FAN -->|"DRAIN (1.8 mm)"| Q1["Q1 IRLZ44N N-MOSFET<br/>(PWM from Nano D3)"]
    U2 -->|"LEFT1/2 (1.0 mm)"| J3["J3 Left N20"]
    U2 -->|"RIGHT1/2 (0.85-1.0 mm)"| J4["J4 Right N20"]
```

- **When `SW1` is OFF** (slid toward front / `pad 3`): `R4` (`47 kΩ`) pulls `Q2`'s gate up to `BAT_POS` (`V_GS = 0 V`). `Q2` is completely OFF, its body diode blocks battery current, and standby draw is `0 µA`.
- **When `SW1` is ON** (slid toward rear / `pad 1 = GND`): `SW1` pulls `Q2`'s gate to `GND` (`V_GS = -6.0 V to -8.4 V`). `Q2` turns fully ON (`R_DS(on) ≈ 5 mΩ` typical at `-4.5 V`, `< 0.15 W` at `5 A` — no heatsink needed). `SW1` itself only carries **`8.4 V / 47 kΩ ≈ 0.18 mA`**, far below its `300 mA` DC rating.
- **Safety note:** Because `Q2` is a P-channel MOSFET in `TO-220`, its **metal tab is connected to Drain (`VBAT_SW`)** — live battery voltage whenever switched ON. Keep tools, screws, and loose wires away from the tab.

---

## 2. Complete Bill of Materials (BOM)

### A. On-Board Parts (29 through-hole footprints)

#### Modules (4)
| Ref | Part / Value | Footprint | Qty | Purpose & Verification Notes |
|---|---|---|---|---|
| `U1` | Arduino Nano (ATmega328P) | `Module:Arduino_Nano` | 1 | Main MCU (use female pin headers so it's removable). USB faces front edge. Check clone 5 V/USB backfeed before connecting USB + battery 5 V together. |
| `U2` | TB6612FNG breakout module | `CarrierParts:Driver_SF11` *(custom)* | 1 | Dual H-bridge for left/right N20 motors. Verify physical row spacing & exact pin order against your breakout board. |
| `U3` | MP1584 buck module (**5.0 V**) | `CarrierParts:MP1584_22098` *(custom)* | 1 | Regulates `VBAT_SW` → `+5V_LOGIC` (~300 mA sensor + Nano + driver logic). **Adjust & verify 5.0 V under load before inserting Nano/sensor.** |
| `U4` | MP1584 buck module (**3.7 V**) | `CarrierParts:MP1584_22098` *(custom)* | 1 | Regulates `VBAT_SW` → `+3V7_SUCTION` for the 8520 suction motor. Test module temperature under real fan load; upgrade buck if it limits or overheats. |

#### Connectors (5)
| Ref | Part / Value | Footprint | Qty | Pinout & Notes |
|---|---|---|---|---|
| `J1` | 1×8 male pin header (`2.54 mm`) | `PinHeader_1x08_P2.54mm_Vertical` | 1 | External LFS-16A sensor cable: `1:GND, 2:5V, 3:SIG, 4:S0, 5:S1, 6:S2, 7:S3, 8:EN(GND)` |
| `J2` | AMASS **XT30UPB-M** vertical | `AMASS_XT30UPB-M_1x02_P5.0mm_Vertical` | 1 | Mates with battery XT30U-F. **PCB physical pad 1 = `-` (`GND`), pad 2 = `+` (`BAT_POS`).** *(See quirk note below.)* |
| `J3` | JST-PH 2-pin vertical (`B2B-PH-K`) | `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | 1 | Left N20 motor (`1:LEFT1, 2:LEFT2`). Reverse plug or firmware if wheel spins backward. |
| `J4` | JST-PH 2-pin vertical (`B2B-PH-K`) | `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | 1 | Right N20 motor (`1:RIGHT1, 2:RIGHT2`). Verify motor current vs JST-PH rating (`~2 A`). |
| `J5` | JST-PH 2-pin vertical (`B2B-PH-K`) | `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` | 1 | 8520 suction motor (`1:+3V7_SUCTION (+), 2:DRAIN (-)`). Verify 8520 peak current vs connector rating. |

#### Semiconductors (4)
| Ref | Part / Value | Footprint | Qty | Pinout / Polarity & Alternatives |
|---|---|---|---|---|
| `Q1` | **IRLZ44N** (logic-level N-MOSFET) | `Package_TO_SOT_THT:TO-220-3_Vertical` | 1 | Front view (legs down): `1:G`, `2:D` *(tab)*, `3:S`. Low-side PWM switch for suction motor. |
| `Q2` | **IPP80P03P4L-04** (logic-level P-MOSFET) | `Package_TO_SOT_THT:TO-220-3_Vertical` | 1 | Front view (legs down): `1:G` (`PWR_GATE`), `2:D` (`VBAT_SW`, **live tab**), `3:S` (`BAT_POS`). `-30 V / -80 A`, `V_GS(max) = +5 / -16 V`, `~5 mΩ @ -4.5 V`. Drop-in alts: `IPP120P04P4L-03` (`~4 mΩ`), `NDP6020P` (`50 mΩ`, warmer). **Do NOT use `IRF9Z34N`/`IRF9540`.** |
| `D1` | **1N5822** Schottky diode (`40 V / 3 A`) | `Diode_THT:D_DO-201AD_P15.24mm_Horizontal` | 1 | Suction motor flyback diode **across motor** (`1:K` striped cathode → `+3V7_SUCTION`, `2:A` → `DRAIN`). |
| `D2` | 3 mm LED (any indicator color) | `LED_THT:LED_D3.0mm` | 1 | `1:K` (short leg / flat rim) → `GND`, `2:A` (long leg) → `LED_A` (via `R3`). |

#### Resistors (4 — 1/4 W axial THT)
| Ref | Value | Footprint | Qty | Role |
|---|---|---|---|---|
| `R1` | **220 Ω** | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 1 | `Q1` gate series resistor (`D3` → `Q1.G`) |
| `R2` | **10 kΩ** | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 1 | `Q1` gate pull-down (`Q1.G` → `GND`, keeps fan off during MCU reset) |
| `R3` | **330 Ω** | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 1 | Status LED current limit (`D13` → `D2.A`) |
| `R4` | **47 kΩ** | `R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal` | 1 | `Q2` gate pull-up (`BAT_POS` → `Q2.G`, holds robot OFF when `SW1` is open; `10k–100k` acceptable) |

#### Capacitors (4)
| Ref | Value | Footprint | Qty | Role & Polarity |
|---|---|---|---|---|
| `C1` | **470 µF / 16 V** electrolytic | `CP_Radial_D10.0mm_P5.00mm` | 1 | Suction buck output bulk (`+` → `+3V7_SUCTION`, `-` → `GND` — **not** `DRAIN`) |
| `C2` | **470 µF / 16 V** electrolytic | `CP_Radial_D10.0mm_P5.00mm` | 1 | Motor driver VM bulk (`+` → `VBAT_SW`, `-` → `GND`) |
| `C3` | **220 µF / 10 V** electrolytic | `CP_Radial_D8.0mm_P3.50mm` | 1 | 5 V rail bulk near sensor/Nano (`+` → `+5V_LOGIC`, `-` → `GND`) |
| `C4` | **100 nF** ceramic disc | `C_Disc_D5.0mm_W2.5mm_P5.00mm` | 1 | Local high-frequency bypass at sensor header (`+5V_LOGIC` → `GND`) |

#### Switches (4) & Test Pads (4)
| Ref | Part / Value | Footprint | Qty | Notes |
|---|---|---|---|---|
| `SW1` | **SS12D00G3** SPDT slide switch | `CarrierParts:SS12D00G3` *(custom)* | 1 | Main power control (**gate-only, 0.18 mA**). `1:GND` (rear = ON), `2:PWR_GATE` (center), `3:NC` (front = OFF). |
| `SW2` | Tactile push button `6×6×5 mm` | `Button_Switch_THT:SW_PUSH_6mm` | 1 | `BTN1` → Nano `D2` (`INPUT_PULLUP`, pressed = `LOW`) |
| `SW3` | Tactile push button `6×6×5 mm` | `Button_Switch_THT:SW_PUSH_6mm` | 1 | `BTN2` → Nano `D4` (`INPUT_PULLUP`, pressed = `LOW`) |
| `SW4` | Tactile push button `6×6×5 mm` | `Button_Switch_THT:SW_PUSH_6mm` | 1 | `BTN3` → Nano `D12` (`INPUT_PULLUP`, pressed = `LOW`) |
| `TP1`–`TP4` | THT test pads (no part to buy) | `TestPoint_THTPad_D1.5mm_Drill0.7mm` | 4 | `TP1: VBAT_SW`, `TP2: +5V_LOGIC`, `TP3: +3V7_SUCTION`, `TP4: GND` |

### B. Off-Board Items (not soldered to PCB)
- **Battery:** 2S LiPo (GNB `7.4 V`, `450 mAh`, `80C`, XT30U-F), fits `66 × 13 × 17 mm` rear bay. Charge externally with a 2S balance charger; use a low-voltage alarm.
- **Wheel motors:** 2× N20 2000 RPM gear motors + mounting clamps (`18 mm` hole pitch, `2.0 mm` drill assumed). Verify motor voltage rating at `8.4 V`.
- **Suction assembly:** 1× 8520 coreless motor + propeller/fan + **1× 100 nF ceramic capacitor** soldered directly across the motor terminals + independent mechanical fan mount (`32 mm` square hole pattern assumed).
- **Sensor bar:** Robojunkies **LFS-16A** (`138 × 30.5 mm`, `50 mm` mount spacing — see [Sensor.png](Sensor.png)), 8-pin harness, M2 front rods/standoffs.

---

## 3. Arduino Nano (`U1`) Pin Map

| Nano Pin | Net | Connects To | Firmware Role |
|---|---|---|---|
| `A0` (19) | `SIG` | `J1.3` (LFS-16A `SIG`) | Analog input (multiplexed sensor voltage) |
| `A1` (20) | `S0` | `J1.4` (LFS-16A `S0`) | Digital output (mux select bit 0) |
| `A2` (21) | `S1` | `J1.5` (LFS-16A `S1`) | Digital output (mux select bit 1) |
| `A3` (22) | `S2` | `J1.6` (LFS-16A `S2`) | Digital output (mux select bit 2) |
| `A4` (23) | `S3` | `J1.7` (LFS-16A `S3`) | Digital output (mux select bit 3) |
| `D2` (5) | `BTN1` | `SW2.1` → `GND` | Input (`INPUT_PULLUP`, active `LOW`) |
| `D3` (6) | `SUCTION_PWM` | `R1.1` → `Q1.G` | PWM output (suction fan speed) |
| `D4` (7) | `BTN2` | `SW3.1` → `GND` | Input (`INPUT_PULLUP`, active `LOW`) |
| `D5` (8) | `PWMA` | `U2.11` (`PWMA`) | PWM output (left motor speed) |
| `D6` (9) | `PWMB` | `U2.12` (`PWMB`) | PWM output (right motor speed) |
| `D7` (10) | `AIN1` | `U2.13` (`AIN1`) | Digital output (left motor dir 1) |
| `D8` (11) | `AIN2` | `U2.14` (`AIN2`) | Digital output (left motor dir 2) |
| `D9` (12) | `BIN1` | `U2.15` (`BIN1`) | Digital output (right motor dir 1) |
| `D10` (13) | `BIN2` | `U2.16` (`BIN2`) | Digital output (right motor dir 2) |
| `D12` (15) | `BTN3` | `SW4.1` → `GND` | Input (`INPUT_PULLUP`, active `LOW`) |
| `D13` (16) | `LED_DRV` | `R3.1` → `D2.A` | Digital output (status LED) |
| `5V` (27) | `+5V_LOGIC` | `U3.3` (Buck 5 V `OUT+`) | Regulated 5 V supply input |
| `GND` (4, 29) | `GND` | Common ground plane | Ground |
| `VIN`, `3V3`, `RST` (×2), `AREF`, `D0`, `D1`, `D11`, `A5`–`A7` | `NC` | Unconnected | Spare / unused |

> **Firmware reminders:** Note sensor labels are **`S0`–`S3`** (not `S1`–`S4`). `A1`–`A4` are used as digital outputs. `U2 STBY` is tied HIGH (`+5V_LOGIC`), so initialize motor outputs to stopped at startup. `J1 EN` is tied LOW (`GND`, always enabled).

---

## 4. Complete Net-by-Net Connection Table (29 nets, 97 connected terminals)

Matches [draft/connections.csv](draft/connections.csv) and [draft/Carrier.xml](draft/Carrier.xml) verbatim *(logical `J2` pin indices shown below — see XT30 swap note in Section 6)*.

| Net | Connected Terminals (`Ref.LogicalIndex (PinName)`) |
|---|---|
| `BAT_POS` | `J2.1 (+)`, `Q2.3 (S)`, `R4.1 (1)` |
| `PWR_GATE` | `SW1.2 (NO)`, `Q2.1 (G)`, `R4.2 (2)` |
| `VBAT_SW` | `Q2.2 (D)`, `U2.1 (VM)`, `U3.1 (IN+)`, `U4.1 (IN+)`, `C2.1 (+)`, `TP1.1 (TP)` |
| `+5V_LOGIC` | `U3.3 (OUT+)`, `U1.27 (5V)`, `U2.2 (VCC)`, `U2.6 (STBY)`, `J1.2 (5V)`, `C3.1 (+)`, `C4.1 (+)`, `TP2.1 (TP)` |
| `+3V7_SUCTION` | `U4.3 (OUT+)`, `J5.1 (+)`, `D1.1 (K)`, `C1.1 (+)`, `TP3.1 (TP)` |
| `DRAIN` | `J5.2 (-)`, `Q1.2 (D)`, `D1.2 (A)` |
| `GATE` | `Q1.1 (G)`, `R1.2 (2)`, `R2.1 (1)` |
| `SUCTION_PWM` | `U1.6 (D3)`, `R1.1 (1)` |
| `LEFT1` | `U2.7 (AO1)`, `J3.1 (1)` |
| `LEFT2` | `U2.8 (AO2)`, `J3.2 (2)` |
| `RIGHT1` | `U2.9 (BO1)`, `J4.1 (1)` |
| `RIGHT2` | `U2.10 (BO2)`, `J4.2 (2)` |
| `PWMA` | `U1.8 (D5)`, `U2.11 (PWMA)` |
| `PWMB` | `U1.9 (D6)`, `U2.12 (PWMB)` |
| `AIN1` | `U1.10 (D7)`, `U2.13 (AIN1)` |
| `AIN2` | `U1.11 (D8)`, `U2.14 (AIN2)` |
| `BIN1` | `U1.12 (D9)`, `U2.15 (BIN1)` |
| `BIN2` | `U1.13 (D10)`, `U2.16 (BIN2)` |
| `SIG` | `U1.19 (A0)`, `J1.3 (SIG)` |
| `S0` | `U1.20 (A1)`, `J1.4 (S0)` |
| `S1` | `U1.21 (A2)`, `J1.5 (S1)` |
| `S2` | `U1.22 (A3)`, `J1.6 (S2)` |
| `S3` | `U1.23 (A4)`, `J1.7 (S3)` |
| `BTN1` | `U1.5 (D2)`, `SW2.1 (NO)` |
| `BTN2` | `U1.7 (D4)`, `SW3.1 (NO)` |
| `BTN3` | `U1.15 (D12)`, `SW4.1 (NO)` |
| `LED_DRV` | `U1.16 (D13)`, `R3.1 (1)` |
| `LED_A` | `R3.2 (2)`, `D2.2 (A)` |
| `GND` | `J2.2 (-)`, `SW1.1 (COM_G)`, `U1.4`, `U1.29`, `U2.3`, `U2.4`, `U2.5`, `J1.1`, `J1.8 (EN)`, `U3.2 (IN-)`, `U3.4 (OUT-)`, `U4.2 (IN-)`, `U4.4 (OUT-)`, `Q1.3 (S)`, `R2.2`, `D2.1 (K)`, `C1.2`, `C2.2`, `C3.2`, `C4.2`, `SW2.2`, `SW3.2`, `SW4.2`, `TP4.1` |

Original schematic drawing for comparison: [Connection.png](Connection.png). Original design intent notes: [Plan.md](Plan.md).

---

## 5. PCB Layout & Routing Rules (Rev 13)

| Netclass / Feature | Width | Clearance | Layer / Routing Strategy |
|---|---|---|---|
| `Power_High` (`BAT_POS`, `VBAT_SW`, `+3V7_SUCTION`, `DRAIN`) | `1.5–2.0 mm` *(short `1.2–1.5 mm` necks at tight pads; `0.35 mm` on `R4` pull-up tap)* | `0.30 mm` | `BAT_POS` on `B.Cu` (0 vias, stops at `Q2.3`); `VBAT_SW` on `F.Cu` (0 vias, ring between `U3.1`/`U4.1`); `DRAIN` on `B.Cu`+`F.Cu` (0 vias) |
| `Power_Med` (`+5V_LOGIC`, `LEFT1/2`, `RIGHT1/2`) | `0.85–1.2 mm` | `0.25 mm` | `+5V_LOGIC` & `LEFT1/2` (0 vias); `RIGHT1/2` run through open `U3`/`SW2–4` gap |
| `Signal` (`SIG`, `S0–S3`, PWM, dir, `BTN1–3`, `GATE`, `PWR_GATE`, LED) | `0.30 mm` | `0.25 mm` | `SIG`/`S0–S3` routed along top-left edge on `F.Cu`, isolated from bucks, PWM, and motors; `PWR_GATE` (`0.18 mA`) runs straight up `B.Cu` |
| `GND` pours | Solid `F.Cu` + `B.Cu` | `0.35 mm` | Thermal reliefs (`0.55 mm` spoke, `0.35 mm` gap), dead islands removed, **33 stitching vias** incl. continuous ring around the `13.2 mm` fan aperture |
| Board edge & mounting holes | — | `0.50 mm` edge; `0.25 mm` hole | Rule areas keep copper pours and vias `1.45 mm` from the 4 fan holes and `2.15 mm` from the 8 M2 mounting holes |
| Vias | `0.60–1.00 mm` pad / `0.30–0.50 mm` drill | `0.50 mm` hole-to-hole | 49 total vias (33 `GND` stitching + 16 signal/motor hops) |

---

## 6. Known Quirks Before Syncing or Fabricating

1. **`J2` XT30 logical pin swap:** In `Carrier.kicad_sch` / `connections.csv`, `J2.1` is `+` (`BAT_POS`) and `J2.2` is `-` (`GND`). On the PCB footprint `AMASS_XT30UPB-M_1x02_P5.0mm_Vertical`, physical **pad 1 is `-` (`GND`)** and physical **pad 2 is `+` (`BAT_POS`)**. `route13.py` swaps them intentionally so silkscreen `-`/`+` and the molded XT30 housing match. Reconcile the symbol/footprint pin numbers before using KiCad's *Update PCB from Schematic*.
2. **Footprint overrides in `route13.py`:** The schematic stores candidate footprints (`Buck_Wired`, `SolderWire`), while the PCB uses `MP1584_22098`, `SS12D00G3`, `AMASS_XT30UPB-M_1x02_P5.0mm_Vertical`, and `JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical`.
3. **Custom footprint verification:** `MP1584_22098`, `Driver_SF11`, and `SS12D00G3` live in [draft/CarrierParts.pretty/](draft/CarrierParts.pretty). Measure actual purchased parts on a 1:1 printout of [draft/Access13_HighSideSwitch_Sheet.pdf](draft/Access13_HighSideSwitch_Sheet.pdf) before ordering PCBs.
4. **Live metal tab on `Q2`:** Metal tab is `VBAT_SW` (`+7.4–8.4 V` when ON), facing north toward `SW4` (`1.5 mm` gap from plastic switch body).
5. **USB vs external 5 V:** Check your exact Arduino Nano clone's Schottky diode/5 V path before plugging in USB while the battery switch is ON.
