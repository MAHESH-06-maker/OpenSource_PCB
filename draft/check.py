from pathlib import Path
import csv,xml.etree.ElementTree as ET
p=Path(__file__).parent
with (p/'connections.csv').open() as f:
    expected={(r['Reference'],r['Logical index']):r['Net'] for r in csv.DictReader(f) if r['Net']!='NC'}
actual={(n.get('ref'),n.get('pin')):net.get('name').lstrip('/') for net in ET.parse(p/'Carrier.xml').findall('./nets/net') if not net.get('name').startswith('unconnected-') for n in net.findall('node')}
assert actual==expected,actual.items()^expected.items()
print(len(actual),'connected terminals match',len(set(actual.values())),'nets')
from collections import Counter
nodes=ET.parse(p/'Carrier.xml').findall('./nets/net/node')
print(Counter(n.get('pintype') for n in nodes))
pins={(n.get('ref'),n.get('pin')):n.get('pinfunction').removesuffix('_'+n.get('pin')) for n in nodes}
groups={}
for key,net in actual.items():
    groups.setdefault(net,[]).append(key[0]+'.'+pins[key])
# Point-to-point expectations transcribed separately from Connection.png and Plan.md.
for line in """
U1.A0 J1.SIG
U1.A1 J1.S0
U1.A2 J1.S1
U1.A3 J1.S2
U1.A4 J1.S3
U1.D2 SW2.NO
U1.D4 SW3.NO
U1.D12 SW4.NO
U1.D13 R3.1
R3.2 D2.A
U1.D3 R1.1
R1.2 R2.1 Q1.G
Q1.D D1.A J5.-
U4.OUT+ D1.K J5.+ C1.+ TP3.TP
J2.+ Q2.S R4.1
SW1.NO Q2.G R4.2
Q2.D U2.VM U3.IN+ U4.IN+ C2.+ TP1.TP
U3.OUT+ U1.5V U2.VCC U2.STBY J1.5V C3.+ C4.+ TP2.TP
J2.- SW1.COM_G U1.GND U1.GND U2.GND U2.GND U2.GND U3.IN- U3.OUT- U4.IN- U4.OUT- J1.GND J1.EN Q1.S R2.2 D2.K C1.- C2.- C3.- C4.- SW2.COM SW3.COM SW4.COM TP4.TP
U1.D5 U2.PWMA
U1.D6 U2.PWMB
U1.D7 U2.AIN1
U1.D8 U2.AIN2
U1.D9 U2.BIN1
U1.D10 U2.BIN2
U2.AO1 J3.1
U2.AO2 J3.2
U2.BO1 J4.1
U2.BO2 J4.2
""".strip().splitlines():
    net=next(k for k,v in groups.items() if line.split()[0] in v)
    assert sorted(groups.pop(net))==sorted(line.split()),line
assert not groups,groups
print('Wiring review passed')
