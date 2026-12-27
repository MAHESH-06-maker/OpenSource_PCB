# Rev 15 breadboard and mechanical check

Use Carrier.kicad_sch and connections.csv for the complete pin schedule. Read breakout pin names from the populated side. Wire power, motor current paths and returns with soldered leads or suitable terminals outside the solderless breadboard. Use its rows for the Nano logic and switches.

```text
XT30 pad 2 (+) --- SW1 pad 2 --- slide common
                                   internal contact --- SW1 pad 1 --- TP1 (switched battery)
XT30 pad 1 (-) --------------------------------------------------- TP4 (common GND)

TP1 ---+--- U2 VM         U2 AO1 / AO2 --- J3 pins 1 / 2 --- left N20
       |                  U2 BO1 / BO2 --- J4 pins 1 / 2 --- right N20
       +--- U3 IN+        U3 OUT+ --- TP2 5.00 V --- Nano 5V, U2 VCC and STBY, sensor 5V
       +--- U4 IN+        U4 OUT+ --- TP3 3.70 V --- J5 pin 1 --- fan positive
                                                     J5 pin 2 --- fan negative --- Q1 drain
Nano D3 --- 220 ohms --- Q1 gate          Q1 source --- TP4
                          |               D1 striped end --- J5 pin 1
                        10 kilohms        D1 other end   --- J5 pin 2
                          |
                         TP4
Nano D2 --- SW2 normally open --- TP4     D4 / D12 / A5 similarly use SW3 / SW4 / SW5
Nano D13 --- 330 ohms --- LED anode       LED cathode --- TP4
```

- Connect both buck negatives, all Nano and driver grounds, and sensor GND and EN to TP4. Connect a 100 nF ceramic directly across the fan motor terminals. C1 is 470 µF/16 V from TP3 to TP4, C2 is 470 µF/16 V from TP1 to TP4, C3 is 220 µF/10 V from TP2 to TP4, and C4 is 100 nF from sensor 5 V to ground. Electrolytic negative goes to TP4.
- Nano D5/D6 go to PWMA/PWMB, D7/D8 to AIN1/AIN2 and D9/D10 to BIN1/BIN2. J1 pins 1 through 8 (right to left in the top view, square pin 1 on the right) are GND, 5 V, SIG, S0, S1, S2, S3 and EN, matching the Robo Junkies LFS-16A top-view order EN, S3, S2, S1, S0, SIG, +5V, GND left to right. SIG goes to A0 and S0 through S3 go to A1 through A4 respectively.
- SW1 is the board-mounted SS12D10. Pad 2 is common (BAT_POS), pad 1 supplies TP1, and pad 3 is isolated from carrier copper except its pad. Pad 3 can be live in OFF. With the supply disconnected verify switch contact pairs, XT30 molded minus to TP4 and molded plus to SW1 center. Verify OFF opens the path to TP1. The exact switch DC load/inrush rating remains outstanding. Use a current-limited supply for initial logic checks. Hold battery and motor switching tests until the exact switch and load ratings are established.
- J3/J4/J5 take the supplied RASHRI 2-pin 2.54 mm straight header and mating harness. Test the loose header against the 1:1 sheet (including latch direction), then use continuity to identify the conductor reaching each numbered pad. J5 pin 1 must reach fan positive and pin 2 fan negative; never infer that from cable color alone.
- Start with a current-limited bench supply, USB disconnected and the Nano, driver, sensor and motors unplugged. Verify TP1 switches and adjust TP2/TP3 independently before inserting the electronics. Test regulation from the intended low-battery voltage to 8.4 V, including light load and normal sensor load. Confirm the N20 winding voltage and stall rating before applying switched battery voltage to VM. Verify each motor separately, then measure combined startup, rail dip and connector temperature under actual use. Keep the fan guarded and wheels raised.

## Buttons and intended run sequence

Wire one contact of each button to GND and the opposite contact to its Nano input. On a four-leg tactile switch identify the permanently joined pairs with a meter. Use INPUT_PULLUP and debounce one press event per release. A5 is a digital input for replay.

| Button | Nano input | Action |
|---|---|---|
| SW2 FAN | D2 | Toggle fan on each press. Start off; D3 drives Q1. |
| SW3 LEFT | D4 | Start left-hand dry run after calibration. |
| SW4 RIGHT | D12 | Start right-hand dry run after calibration. |
| SW5 REPLAY | A5 | Start replay only after a completed dry run and manual repositioning. |

The intended driving firmware spins once through 360 degrees on power-up to calibrate, stops, and waits for LEFT or RIGHT. It records the dry run, stops at the finish, and retains the optimized route while powered. Return the robot to the start and press REPLAY. The PCB provides the inputs; calibration, turn estimation, path recording, optimization and replay require driving firmware. The board has no wheel encoder or heading sensor to measure an exact revolution.

## Sensor rods and cap screws

Print Fit.pdf at 100% and measure the 50 mm scale bar. The overall board envelope is 132 x 91 mm. The rectangular central tab is 59 mm wide and extends 13 mm forward of the shoulder beside J1. In the top view with J1 at the front, use the midpoint of the tab's straight front edge as the datum (KiCad X = 148, Y = 52 mm). Positive depth runs back toward J1.

| Feature | Lateral distance from center | Depth from front edge |
|---|---:|---:|
| Left / right rod axis | -25 / +25 mm | Along the tab |
| Left cap screw centers | -20 mm | 3.5 and 9.5 mm |
| Right cap screw centers | +20 mm | 3.5 and 9.5 mm |

At the sensor end, the M2 screws pass through the rods into the two sensor mounting positions on 50 mm centers. At the carrier end, the rods rest on the PCB. Each printed cap uses two M2.5 x 5 mm screws through 2.7 mm non-plated clearance holes on its inboard side. Use the 1:1 sheet to check rod width and cap overhang against J1 and C4. Check the screw engagement with the actual PCB and printed cap before ordering. SW5 REPLAY now sits beside the lower half of the Nano on the left edge and still uses A5.

## Motor and fan fit

Motor reference box is 15 mm long (left-to-right) × 12 mm wide (top-to-bottom) on the upper side; the four Ø2.0 mm clamp holes sit at x = 86.50 / 209.50 and y = 109.40 / 127.40 (18.0 mm pitch, matching the 26.6 × 11.5 mm clamp with 8.5 mm slotted ears — confirm 2.0 vs 2.2 mm M2 clearance). Verify the fan's 32 mm mounting pattern.
