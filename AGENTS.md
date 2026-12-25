# Revision 15 takeover

Open rev15/Carrier.kicad_pro in KiCad 10. The routed rev15/Carrier.kicad_pcb is the layout source. Edit it directly. Keep one working board in this repository and store backups outside the project folder. Check for pcbnew and lock files before writing a board from a script.

Read HARDWARE.md for footprint assumptions and fabrication holds, rev15/Breadboard.md for the button assignments and intended firmware sequence, and SETUP.md for verification. Sensor.png is the sensor mounting reference. Circuit changes start in rev15/build.py. It generates the schematic, symbol library and connections.csv. Update rev15/check.py when the intended wiring changes. Project-specific footprints are in rev15/CarrierParts.pretty.

Use KiCad's bundled Python and kicad-cli. Skip .tools/ during design work. Pass a layer to via.GetWidth(k.F_Cu). After changes run the pin checker, ERC and DRC with schematic parity. Review the regenerated 1:1 fit sheet and top render. Keep the hardware and bench notes synchronized.
