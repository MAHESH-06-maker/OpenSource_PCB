"""Rebuild the logical schematic and connection schedule. No physical assignments."""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
import csv
P=Path(__file__).parent
def uid(key): return str(uuid5(NAMESPACE_URL,'yantrika/lf/'+key))
root=uid('sheet')
libs=[]; items=[]; rows=[]
def role(ref,pin,net):
    if ref=='U1':
        if pin in ('GND','5V','VIN'): return 'power_in'
        if pin=='3V3': return 'power_out'
        if pin in ('D2','D4','D12','A0','RST','AREF','A6','A7'): return 'input'
        return 'bidirectional' if net=='NC' else 'output'
    if ref=='U2':
        if pin in ('GND','VM','VCC'): return 'power_in'
        return 'output' if pin.startswith(('AO','BO')) else 'input'
    if ref in ('U3','U4'): return 'power_out' if pin=='OUT+' else 'power_in'
    if ref=='J1':
        if pin in ('5V','GND'): return 'power_in'
        return 'output' if pin=='SIG' else 'input'
    if ref=='J2' or (ref=='Q2' and pin=='D'): return 'power_out'
    if ref=='Q2' and pin=='S': return 'power_in'
    if ref=='Q2' and pin=='G': return 'input'
    if ref=='Q1' and pin=='G': return 'input'
    return 'passive'
def footprint(ref):
    if ref=='U2': return 'CarrierParts:Driver_SF11'
    if ref in ('U3','U4'): return 'CarrierParts:Buck_Wired'
    if ref=='J1': return 'Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical'
    if ref in ('J2','J3','J4','J5','SW1'): return 'Connector_Wire:SolderWire-0.75sqmm_1x02_P4.8mm_D1.25mm_OD2.3mm'
    if ref in ('SW2','SW3','SW4'): return 'Button_Switch_THT:SW_PUSH_6mm'
    if ref in ('C1','C2'): return 'Capacitor_THT:CP_Radial_D10.0mm_P5.00mm'
    if ref=='C3': return 'Capacitor_THT:CP_Radial_D8.0mm_P3.50mm'
    if ref=='C4': return 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
    if ref=='D1': return 'Diode_THT:D_DO-201AD_P15.24mm_Horizontal'
    if ref=='D2': return 'LED_THT:LED_D3.0mm'
    if ref=='U1': return 'Module:Arduino_Nano'
    if ref in ('Q1','Q2'): return 'Package_TO_SOT_THT:TO-220-3_Vertical'
    if ref.startswith('R'): return 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'
    if ref.startswith('TP'): return 'TestPoint:TestPoint_THTPad_D1.5mm_Drill0.7mm'
    return ''
def fx(size=1.27): return f'(effects (font (size {size} {size})))'
def note(x,y,s,size=1.5):
    items.append(f'(text "{s}" (at {x} {y} 0) {fx(size)} (uuid {uid(s)}))')
def block(ref,value,col,row,pins):
    x=round((42+64*col)*1.27,2); y=row*1.27
    pairs=[p.split(':') for p in pins.split()]
    n=(len(pairs)+1)//2
    h=(n+1)*2.54
    name='LF:'+ref
    def props(a,b):
        return f'(property "Reference" "{ref}" (at {a} {b-6.35:.2f} 0) {fx()}) (property "Value" "{value}" (at {a} {b-3.81:.2f} 0) {fx()})'
    body=f'(rectangle (start -12.7 0) (end 12.7 {-h:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))'
    pp=''
    fp=footprint(ref)
    field=f'(property "Footprint" "{fp}" (at {x} {y} 0) (effects (font (size 1 1)) (hide yes)))'
    for i,(pin,net) in enumerate(pairs):
        side=-1 if i<n else 1
        dy=(i%n+1)*5.08
        a=x+side*17.78; b=y+dy
        key=ref+'-'+str(i+1)
        kind=role(ref,pin,net)
        body+=f'(pin {kind} line (at {side*17.78} {-dy:.2f} {0 if side<0 else 180}) (length 5.08) (name "{pin}" {fx(1.016)}) (number "{i+1}" {fx(1.016)}))'
        pp+=f'(pin "{i+1}" (uuid {uid(key)}))'
        pos=f'{a:.2f} {b:.2f}'
        if net=='NC':
            items.append(f'(no_connect (at {pos}) (uuid {uid(key+"nc")}))')
        else:
            end=f'{a+side*2.54:.2f} {b:.2f}'
            items.append(f'(wire (pts (xy {pos}) (xy {end})) (stroke (width 0) (type default)) (uuid {uid(key+"w")}))')
            items.append(f'(label "{net}" (at {end} {180 if side<0 else 0}) (effects (font (size 1.016 1.016)) (justify {"right" if side<0 else "left"} bottom)) (uuid {uid(key+"l")}))')
        rows.append([ref,value,i+1,pin,net,kind,fp])
    libs.append(f'(symbol "{name}" (pin_names (offset 0.635)) (in_bom yes) (on_board yes) {props(0,0)} (symbol "{ref}_1_1" {body}))')
    items.append(f'(symbol (lib_id "{name}") (at {x:.2f} {y:.2f} 0) (unit 1) (in_bom yes) (on_board yes) (uuid {uid(ref)}) {props(x,y)} {pp} {field} (instances (project "Carrier" (path "/{root}" (reference "{ref}") (unit 1)))))')
note(210,12,'YANTRIKA   /   LINE FOLLOWER     •     02   ELECTRICAL REVIEW',2.54)
note(210,19,'DRAFT   /   U2, U3, U4 and connector numbering provisional. Verify all footprints before PCB sync.')
block('U1','Nano ATmega328P',0,27,'D1:NC D0:NC RST:NC GND:GND D2:BTN1 D3:SUCTION_PWM D4:BTN2 D5:PWMA D6:PWMB D7:AIN1 D8:AIN2 D9:BIN1 D10:BIN2 D11:NC D12:BTN3 D13:LED_DRV 3V3:NC AREF:NC A0:SIG A1:S0 A2:S1 A3:S2 A4:S3 A5:NC A6:NC A7:NC 5V:+5V_LOGIC RST:NC GND:GND VIN:NC')
block('U2','TB6612FNG module',1,27,'VM:VBAT_SW VCC:+5V_LOGIC GND:GND GND:GND GND:GND STBY:+5V_LOGIC AO1:LEFT1 AO2:LEFT2 BO1:RIGHT1 BO2:RIGHT2 PWMA:PWMA PWMB:PWMB AIN1:AIN1 AIN2:AIN2 BIN1:BIN1 BIN2:BIN2')
block('J1','LFS-16A external',2,27,'GND:GND 5V:+5V_LOGIC SIG:SIG S0:S0 S1:S1 S2:S2 S3:S3 EN:GND')
for i,rail in enumerate(['+5V_LOGIC','+3V7_SUCTION']):
    block('U'+str(3+i),'MP1584 / '+rail,3+i,27,'IN+:VBAT_SW IN-:GND OUT+:'+rail+' OUT-:GND')
block('J2','2S battery',3,51,'+:BAT_POS -:GND')
block('SW1','Main switch (gate only)',4,49,'COM_G:GND NO:PWR_GATE')
block('Q2','IPP80P03P4L-04 P-MOSFET',4,65,'G:PWR_GATE D:VBAT_SW S:BAT_POS')
block('J3','Left N20',1,72,'1:LEFT1 2:LEFT2')
block('J4','Right N20',2,72,'1:RIGHT1 2:RIGHT2')
block('J5','8520 suction',3,72,'+:+3V7_SUCTION -:DRAIN')
block('Q1','IRLZ44N',4,85,'G:GATE D:DRAIN S:GND')
for i,(v,p) in enumerate([('220R','SUCTION_PWM GATE'),('10k','GATE GND'),('330R','LED_DRV LED_A'),('47k','BAT_POS PWR_GATE')]):
    a,b=p.split()
    block('R'+str(i+1),v,i if i<3 else 4,103 if i<3 else 101,'1:'+a+' 2:'+b)
block('D1','1N5822 striped K',3,103,'K:+3V7_SUCTION A:DRAIN')
block('D2','Status LED',4,117,'K:GND A:LED_A')
for i,(v,rail) in enumerate([('470uF 16V / suction','+3V7_SUCTION'),('470uF 16V / VM','VBAT_SW'),('220uF 10V / sensor','+5V_LOGIC'),('100nF / sensor','+5V_LOGIC')]):
    block('C'+str(i+1),v,i,127,'+:'+rail+' -:GND')
note(377,166,'Motor-side 100nF')
note(377,171,'across J5 at motor')
for i in range(3): block('SW'+str(i+2),'Button '+str(i+1),i,151,f'NO:BTN{i+1} COM:GND')
for i,rail in enumerate(['VBAT_SW','+5V_LOGIC','+3V7_SUCTION','GND']):
    block('TP'+str(i+1),'Test pad',i,175,'TP:'+rail)
note(126,251,'EN tied low   /   STBY tied high   /   Buttons use INPUT_PULLUP   /   VIN unused')
note(126,259,'Confirm breakout pin order, motor currents and chassis measurements before layout.')
(P/'Carrier.kicad_sch').write_text(f'(kicad_sch (version 20260306) (generator "eeschema") (uuid {root}) (paper "A3") (lib_symbols {" ".join(libs)}) {" ".join(items)} (sheet_instances (path "/" (page "1"))) (embedded_fonts no))',encoding='utf8')
with (P/'connections.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['Reference','Value','Logical index','Terminal','Net','Electrical type','Candidate footprint']); w.writerows(rows)
(P/'LF.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor")\n'+'\n'.join(libs).replace('"LF:', '"')+')',encoding='utf8')
