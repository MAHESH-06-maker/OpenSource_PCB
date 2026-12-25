Line-follower carrier PCB: reviewed design and KiCad plan
Status: ready to start KiCad schematic and mechanical planning. Not yet approved for fabrication; actual module geometry, chassis dimensions and motor current ratings remain to be verified. This review uses the uploaded notes, wiring diagram, chassis sketch, reference robot photograph and sensor mechanical drawing.
Scope
A compact two-layer through-hole carrier PCB that also serves as the chassis. Socketed Arduino Nano, TB6612FNG breakout and two MP1584 modules; external LFS-16A array and motors; through-hole MOSFET, diode, resistors, capacitors, switches and connectors. No bare-IC or SMD circuit design. SMD parts already on purchased modules are part of those modules.

Preserve the sketch's broad rear body, tapered shoulders, two forward supports and separate curved sensor array, with a central suction aperture. Driver left of aperture; two bucks right; Nano behind aperture between wheel motors; battery across rear; switch and three buttons accessible at rear; LED near front. The photograph is a placement reference, not a dimensioned manufacturing drawing.
Reviewed connections
Nano pin	Connection
A0	Sensor SIG (analog input)
A1	Sensor S0 (digital output)
A2	Sensor S1 (digital output)
A3	Sensor S2 (digital output)
A4	Sensor S3 (digital output)
D5	TB6612 PWMA
D6	TB6612 PWMB
D7	TB6612 AIN1
D8	TB6612 AIN2
D9	TB6612 BIN1
D10	TB6612 BIN2
D3	Suction MOSFET gate through 220 ohm
D2	Button 1 to GND
D4	Button 2 to GND
D12	Button 3 to GND
D13	330 ohm, LED anode; LED cathode to GND
5V	Buck 1 regulated 5 V
GND	Common ground
VIN	Unconnected
Button firmware uses INPUT_PULLUP, pressed = LOW, with debounce. A1–A4 are digital outputs despite their analog labels. Sensor select labels are S0–S3, not S1–S4. Manufacturer example firmware uses a different pin mapping and must be adjusted. D3, D5 and D6 support PWM on the classic ATmega328P Nano. Avoid timer changes that break millis/delay; start with default PWM and check temperatures before raising frequency.

Battery positive -> main switch -> VBAT_SW -> both buck inputs and TB6612 VM. Battery negative, buck negatives, Nano grounds, sensor GND, driver grounds and MOSFET source share GND. Battery is 2S: 7.4 V nominal, 8.4 V full charge.

Buck 1 output: +5V_LOGIC -> Nano 5V, sensor +5V, TB6612 VCC and STBY. Sensor EN -> GND. STBY tied high is functional; driver input pull-downs help hold outputs off during reset. Firmware initializes motor outputs to stopped before starting.

Buck 2 output: +3V7_SUCTION -> suction motor positive. Motor negative -> MOSFET drain. MOSFET source -> GND. Gate -> D3 via 220 ohm; 10 kohm from gate (MOSFET side of resistor) to source/GND. IRLZ44N TO-220 front view, markings facing observer and legs down: G-D-S; tab is drain. Verify purchased device and footprint pin numbering.

Flyback diode: 1N5822 striped cathode -> +3V7_SUCTION; anode -> motor negative/drain. It goes across the motor, not across drain and ground. 100 nF ceramic directly across motor terminals, preferably physically on motor. TB6612 AO1/AO2 -> left motor; BO1/BO2 -> right motor. Physical rotation direction is checked on the assembled robot and corrected by connector polarity or firmware.
Simple power and noise provisions
- Keep 470 uF / 16 V from VM to GND beside driver.
- Keep 470 uF / 16 V from +3V7_SUCTION to GND near suction power loop. This capacitor negative is GND, not switched drain.
- Keep 220 uF / at least 10 V across the 5 V rail near sensor connector/Nano. The notes place it at the sensor and the drawing at Nano: prioritize sensor connector; add an optional second footprint if the locations are separated.
- Include 100 nF ceramic at sensor supply connector. Check purchased driver's existing VCC/VM bypass capacitors; provide local through-hole bypass footprints as needed. The motor-terminal 100 nF does not replace supply bypassing.
- Set and measure both buck outputs before inserting electronics. Test under real load, not just unloaded.
- Use short, broad motor/suction power paths and a substantially continuous ground plane. Route high-current returns directly toward their power source, away from sensor/Nano return paths. Avoid narrow ground necks around the central hole; no arbitrary split ground plane.
- Size traces, connectors and switch from actual operating/startup currents and board copper weight. A switch labeled 3 A+ is not sufficient proof of its DC rating under the combined load. Use suitably rated removable connectors for motors and battery; ordinary small signal sockets are not automatically suitable for power.
- The 450 mAh 80C label implies a nominal advertised 36 A discharge figure, not an acceptable current for PCB traces or switches. Use an appropriate external 2S balance charger and low-voltage monitoring/alarm; onboard charging or elaborate battery management is outside this design.
- Avoid simultaneous USB and external 5 V until the exact Nano clone's power path is checked; use a power-isolated USB arrangement or disconnect external power for programming as appropriate.
Checks that determine whether these parts work together
1. N20 2000 RPM does not specify rated voltage or stall current. Direct VM is up to 8.4 V. Verify motor specifications at that voltage. PWM alone does not establish motor compatibility or safe stall current.
2. Toshiba specifies TB6612 operating VM 2.5–13.5 V and VCC 2.7–5.5 V. Its operating-range output-current entry is 1.0 A per channel with VM >=4.5 V; headline/absolute limits include 1.2 A average and 3.2 A for a 10 ms single pulse. Do not design for continuous 3.2 A. Actual breakout cooling and simultaneous channel loading matter.
3. MP1584 is a 4.5–28 V input, nominal 3 A buck IC; a small ready-made module's reliable continuous output and startup capability depend on its inductor, diode, layout and cooling. Confirm the exact 8520 motor's startup/load current at 3.7 V and test the module with fan fitted. If it current-limits or overheats, use a higher-capacity plug-in buck module. A capacitor does not cure insufficient continuous current.
4. IRLZ44N is suitable in principle for 5 V gate drive: datasheet on-resistance is specified at 4 V and 5 V. Confirm temperature in actual operation. Its large gate charge makes high-frequency PWM a separate check.
5. 1N5822 current and thermal adequacy depend on motor freewheel current and PWM duty cycle; confirm against actual current. Verify actual purchased part before fabrication.
6. The manufacturer confirms LFS-16A uses 5 V, approximately 300 mA, analog SIG and active-low EN. A shared external 5 V buck is correct; the multiplexer itself is not why a separate supply is recommended—the sensor load is.
7. Suction depends on fan, aperture, shroud and floor seal. The PCB opening alone does not establish useful downforce. Keep the airflow path clear and give the motor/fan a mechanical mount independent of its electrical wires.
Footprints and mechanics
Use standard KiCad through-hole footprints where dimensions match: classic Nano module/socket pattern, axial resistors, axial 1N5822, radial electrolytics, ceramic capacitors, LED, tactile switches, TO-220-3 MOSFET and headers. Module symbols represent exposed header pins, not the internal ICs.

Known chip names do not uniquely identify breakout footprints. Verify TB6612 row spacing and pin order; MP1584 board dimensions, terminal positions and whether holes accept headers (some need wire adapters or mounts); Nano variant and USB overhang; sensor connector pitch/order and mating orientation. Use custom carrier footprints when required. Verify capacitor diameters/lead spacing, switch variant and diode lead spacing from purchased parts. Include module body courtyards, underside component clearance and access to both buck adjustment screws.

Sensor drawing supplied: 138 mm overall width, 30.5 mm overall depth, 50 mm mounting-hole center spacing, and 22 mm central feature. The vendor rounds overall size to 138 x 30 x 3 mm. These dimensions apply to the separate sensor array, not the entire main chassis. Hole diameters, connector location and standoff height still need measurement. Do not derive exact chassis scale from the notebook sketch.

Before final outline: obtain main chassis width/length, sensor-to-wheel-axle distance, wheel and motor/bracket sizes and mounting holes, battery dimensions/restraint, fan opening diameter and mount pattern, and board ground clearance. Confirm whether the long forward supports are PCB material as interpreted from sketch. Keep mounting loads away from traces and holes; maintain copper clearance around all Edge.Cuts boundaries and the internal aperture.
Execution plan for the KiCad session
1. Confirm exact module variants, pin order, current ratings and available dimensions; retain this pin map unless an explicit change is made.
2. Create project and schematic using module symbols, named power nets and through-hole parts. Include labeled external connectors and test pads for battery, 5 V, 3.7 V and GND. Account for source modules in ERC without hiding genuine errors.
3. Assign and verify footprints against modules. Print 1:1 footprint/placement sheet to check header fit, motor mounts and connector orientation before fabrication.
4. Draw dimensioned nonrectangular chassis outline and central aperture on Edge.Cuts; put mechanical keepouts and mounting features in place first.
5. Place modules to match sketch, with USB access, battery restraint, sensor height and fan clearance checked in 3D/mechanical review.
6. Route battery, driver and suction paths first; choose widths from verified currents. Route sensor SIG away from PWM and buck switching areas; then other signals and ground fill. Add readable polarity, pin 1, rail voltage and connector labels.
7. Run ERC and DRC, inspect connectivity against the reviewed table, inspect ground continuity around cutouts, and verify mechanical fit. Export fabrication files only after dimensions and part fit are settled.
8. Bring-up: continuity/polarity check; adjust bucks; verify rails; insert Nano and sensor; test buttons/LED and all 16 channels; test each wheel off the ground; test suction; finally simultaneous load and thermal/reset checks with a current-limited supply where available.
Research sources consulted
- Robojunkies LFS-16A product: https://robojunkies.com/products/16-channel-sensor-with-multiplexer
- Robojunkies wiring guide: https://robojunkies.com/pages/lfs-16a-guide
- Arduino classic Nano: https://docs.arduino.cc/hardware/nano/
- Toshiba TB6612FNG datasheet: https://toshiba.semicon-storage.com/info/docget.jsp?did=10660&prodName=TB6612FNG
- MPS MP1584 datasheet: https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MP1584/document_id/204/
- Infineon IRLZ44NPBF datasheet: https://www.infineon.com/dgdl/irlz44npbf.pdf?fileId=5546d462533600a40153567217c32725
Retrieved source copies are in references/. Exact N20, 8520, buck breakout and TB6612 breakout variants have not been identified; their mechanical/current specifications are not claimed as verified.