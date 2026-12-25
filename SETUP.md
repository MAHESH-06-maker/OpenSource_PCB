# Build and check Revision 15
Open rev15/Carrier.kicad_pro in KiCad 10. Close the PCB editor and check for lock files before regenerating. Back up rev15 first. Run from the repository root in PowerShell.

~~~powershell
$bin = 'C:/Program Files/KiCad/10.0/bin'
& "$bin/kicad-cli.exe" sch export netlist --format kicadxml -o rev15/Carrier.xml rev15/Carrier.kicad_sch
& "$bin/python.exe" rev15/check.py
& "$bin/kicad-cli.exe" sch erc --severity-all -o rev15/ERC.rpt rev15/Carrier.kicad_sch
& "$bin/kicad-cli.exe" pcb drc --severity-all --schematic-parity --refill-zones -o rev15/DRC.rpt rev15/Carrier.kicad_pcb
~~~

Expected results are 95 connected terminals on 29 nets, zero ERC messages, zero DRC violations, zero unconnected pads and zero schematic parity findings. For bring-up use the [breadboard guide](rev15/Breadboard.md).

## Editing sources

Edit layout and routing directly in rev15/Carrier.kicad_pcb. The board is the authoritative layout source. For circuit changes edit rev15/build.py, back up the outputs, then run the following before the checks above. This overwrites the schematic, symbol library and connection schedule. Update check.py for intentional wiring changes and reconcile the PCB in KiCad before checking parity.

~~~powershell
& "C:/Program Files/KiCad/10.0/bin/python.exe" rev15/build.py
~~~
