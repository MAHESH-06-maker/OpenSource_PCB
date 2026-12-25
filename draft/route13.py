"""Generate draft/Access13_HighSideSwitch.kicad_pcb from draft/base/placement_base.kicad_pcb.

Fixes SW1 (SS12D00G3, 0.3 A DC rating) by adding a logic-level high-side
P-channel MOSFET load switch (Q2 = IPP80P03P4L-04, TO-220-3 G-D-S) and
pull-up resistor (R4 = 47k, axial DIN0207). SW1 now switches only ~0.18 mA
on /PWR_GATE to GND (0.06% of SW1's rating).

Run with KiCad 10 bundled Python:
    & 'C:/Program Files/KiCad/10.0/bin/python.exe' draft/route13.py
"""
from pathlib import Path
import math
import pcbnew as k

P = Path(__file__).parent
SRC = P / "base" / "placement_base.kicad_pcb"
DST = P / "Access13_HighSideSwitch.kicad_pcb"

OX, OY = 148.0, 65.0  # Board coordinate origin offset used by access11.py

def pt(x, y):
    return k.VECTOR2I_MM(OX + x, OY + y)

def xy(vec):
    return (k.ToMM(vec.x) - OX, k.ToMM(vec.y) - OY)

def load_base():
    b = k.LoadBoard(str(SRC))
    b.SetCopperLayerCount(2)
    return b

def add_high_side_switch_parts(b):
    """Rewire SW1 to gate-only switching and place Q2 (P-MOSFET) + R4 (47k pull-up)."""
    # Add /PWR_GATE net
    pwr_gate = k.NETINFO_ITEM(b, "/PWR_GATE")
    b.Add(pwr_gate)

    nets = {str(n.GetNetname()): n for n in b.GetNetsByName().values() if str(n.GetNetname())}
    gnd = nets["/GND"]
    bat_pos = nets["/BAT_POS"]
    vbat_sw = nets["/VBAT_SW"]

    # Rewire SW1: pad 1 -> GND (ON position), pad 2 -> /PWR_GATE (common), pad 3 -> NC (OFF)
    for fp in b.GetFootprints():
        if fp.GetReference() == "SW1":
            fp.SetValue("SS12D00G3 (gate only)")
            for pad in fp.Pads():
                num = pad.GetNumber()
                if num == "1":
                    pad.SetNet(gnd)
                elif num == "2":
                    pad.SetNet(pwr_gate)
                elif num == "3":
                    pad.SetNetCode(0)

    fp_base = Path(k.__file__).resolve().parents[3] / "share/kicad/footprints"

    # Q2: IPP80P03P4L-04 logic-level P-channel MOSFET, TO-220-3_Vertical (front G-D-S, tab = D)
    # Placed in the clear strip between SW4 and the right edge / battery bay.
    q2 = k.FootprintLoad(str(fp_base / "Package_TO_SOT_THT.pretty"), "TO-220-3_Vertical")
    q2.SetFPID(k.LIB_ID("Package_TO_SOT_THT", "TO-220-3_Vertical"))
    q2.SetReference("Q2")
    q2.SetValue("IPP80P03P4L-04")
    q2.Reference().SetVisible(False)
    q2.SetPosition(pt(40.00, 62.50))
    q2.SetOrientationDegrees(0)
    for pad in q2.Pads():
        num = pad.GetNumber()
        if num == "1":
            pad.SetNet(pwr_gate)  # G
        elif num == "2":
            pad.SetNet(vbat_sw)   # D (and metal tab!)
        elif num == "3":
            pad.SetNet(bat_pos)   # S
    b.Add(q2)

    # R4: 47k pull-up between /BAT_POS (S) and /PWR_GATE (G), axial DIN0207
    # Placed between U3 and Q2, north of battery bay (y=64.7).
    r4 = k.FootprintLoad(str(fp_base / "Resistor_THT.pretty"), "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal")
    r4.SetFPID(k.LIB_ID("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"))
    r4.SetReference("R4")
    r4.SetValue("47k")
    r4.Reference().SetVisible(False)
    r4.SetPosition(pt(24.00, 61.80))
    r4.SetOrientationDegrees(0)
    for pad in r4.Pads():
        num = pad.GetNumber()
        if num == "1":
            pad.SetNet(bat_pos)   # (24.00, 61.80)
        elif num == "2":
            pad.SetNet(pwr_gate)  # (31.62, 61.80)
    b.Add(r4)

def configure_design_rules(b):
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = k.FromMM(0.20)
    ds.m_ViasMinSize = k.FromMM(0.60)
    ds.m_MinThroughDrill = k.FromMM(0.30)
    ds.m_CopperEdgeClearance = k.FromMM(0.50)
    ds.m_HoleClearance = k.FromMM(0.25)
    ds.m_HoleToHoleMin = k.FromMM(0.50)
    ds.m_SilkClearance = k.FromMM(0.15)
    ds.m_MinSilkTextHeight = k.FromMM(0.75)
    ds.m_MinSilkTextThickness = k.FromMM(0.12)

    ns = ds.m_NetSettings
    default_nc = ns.GetDefaultNetclass()
    default_nc.SetTrackWidth(k.FromMM(0.30))
    default_nc.SetClearance(k.FromMM(0.25))
    default_nc.SetViaDiameter(k.FromMM(0.80))
    default_nc.SetViaDrill(k.FromMM(0.40))

    def add_nc(name, width, clr, via_d=0.80, via_dr=0.40, nets=()):
        nc = k.NETCLASS(name)
        nc.SetTrackWidth(k.FromMM(width))
        nc.SetClearance(k.FromMM(clr))
        nc.SetViaDiameter(k.FromMM(via_d))
        nc.SetViaDrill(k.FromMM(via_dr))
        ns.SetNetclass(name, nc)
        for n in nets:
            ns.SetNetclassPatternAssignment(n, name)

    add_nc("Power_High", 1.80, 0.30, 1.00, 0.50,
           ["/BAT_POS", "/VBAT_SW", "/+3V7_SUCTION", "/DRAIN"])
    add_nc("Power_Med", 1.00, 0.25, 0.90, 0.45,
           ["/+5V_LOGIC", "/LEFT1", "/LEFT2", "/RIGHT1", "/RIGHT2"])
    add_nc("GND_Class", 0.50, 0.30, 0.80, 0.40, ["/GND"])
    add_nc("Signal", 0.30, 0.25, 0.80, 0.40,
           ["/SIG", "/S0", "/S1", "/S2", "/S3",
            "/PWMA", "/PWMB", "/AIN1", "/AIN2", "/BIN1", "/BIN2",
            "/BTN1", "/BTN2", "/BTN3", "/SUCTION_PWM", "/GATE", "/PWR_GATE",
            "/LED_DRV", "/LED_A"])

def add_route(b, netmap, netname, layer, width, pts):
    net = netmap[netname]
    w = k.FromMM(width)
    for a, z in zip(pts, pts[1:]):
        if math.hypot(z[0] - a[0], z[1] - a[1]) < 1e-4:
            continue
        tr = k.PCB_TRACK(b)
        tr.SetStart(pt(*a))
        tr.SetEnd(pt(*z))
        tr.SetWidth(w)
        tr.SetLayer(layer)
        tr.SetNet(net)
        b.Add(tr)

def add_via(b, netmap, netname, x, y, diam=0.80, drill=0.40):
    v = k.PCB_VIA(b)
    v.SetPosition(pt(x, y))
    v.SetWidth(k.FromMM(diam))
    v.SetDrill(k.FromMM(drill))
    v.SetViaType(k.VIATYPE_THROUGH)
    v.SetLayerPair(k.F_Cu, k.B_Cu)
    v.SetNet(netmap[netname])
    b.Add(v)

def route_all(b):
    netmap = {str(n.GetNetname()): n for n in b.GetNetsByName().values() if str(n.GetNetname())}
    F, B = k.F_Cu, k.B_Cu

    # =========================================================================
    # 1. HIGH-CURRENT POWER: BAT_POS, VBAT_SW, +3V7_SUCTION, DRAIN (1.5-2.0 mm)
    # =========================================================================

    # BAT_POS: J2.2 (-40, 63) -> Q2.3 S (45.08, 62.50) on B.Cu (zero vias, ~40 mm shorter!)
    add_route(b, netmap, "/BAT_POS", B, 2.0, [
        (-40.00, 63.00),
        (-33.50, 69.50),
        ( 37.50, 69.50),
        ( 42.00, 66.80),
        ( 45.08, 66.80),
        ( 45.08, 64.20),
    ])
    # Short 1.5 mm neck entering TO-220 Q2.3 (2.54 mm pitch)
    add_route(b, netmap, "/BAT_POS", B, 1.5, [
        ( 45.08, 64.20),
        ( 45.08, 62.50),
    ])
    # Low-current (0.18 mA) pull-up branch from BAT_POS trunk to R4.1 (24.00, 61.80) on B.Cu
    add_route(b, netmap, "/BAT_POS", B, 0.35, [
        ( 24.00, 69.50),
        ( 24.00, 61.80),
    ])

    # VBAT_SW: Q2.2 D (42.54, 62.50) -> U3.1/TP1/C2.1/U2.1 (west) & U4.1 (east) on F.Cu (zero vias!)
    # Exit Q2.2 south with 1.5 mm neck, widen to 1.8 mm trunk at y=65.40
    add_route(b, netmap, "/VBAT_SW", F, 1.5, [
        ( 42.54, 62.50),
        ( 42.54, 64.20),
    ])
    add_route(b, netmap, "/VBAT_SW", F, 1.8, [
        ( 42.54, 64.20),
        ( 42.54, 65.40),
    ])
    # East branch: Q2.2 trunk -> past C1 -> U4.1 (44.27, 7.94 & 5.40)
    add_route(b, netmap, "/VBAT_SW", F, 1.8, [
        ( 42.54, 65.40),
        ( 49.50, 65.40),
        ( 51.50, 63.40),
        ( 51.50, 36.20),
    ])
    add_route(b, netmap, "/VBAT_SW", F, 1.6, [
        ( 51.50, 36.20),
        ( 51.50, 29.80),
    ])
    add_route(b, netmap, "/VBAT_SW", F, 1.8, [
        ( 51.50, 29.80),
        ( 51.00, 29.30),
        ( 51.00, 12.13),
        ( 46.81,  7.94),
        ( 44.27,  7.94),
        ( 44.27,  5.40),
    ])
    # West branch: Q2.2 trunk -> y=65.40 -> U3.1 -> TP1 -> C2.1 -> U2.1
    add_route(b, netmap, "/VBAT_SW", F, 1.8, [
        ( 42.54, 65.40),
        (  8.80, 65.40),
        ( 10.90, 63.30),
        ( 10.90, 54.31),
        ( 14.27, 50.94),
        ( 14.27, 48.40),
    ])
    # Low-impedance tie along y=46.6 linking U3.1 to east VBAT_SW trunk (north of SW2/3/4)
    add_route(b, netmap, "/VBAT_SW", F, 1.8, [
        ( 14.27, 48.40),
        ( 16.07, 46.60),
        ( 49.10, 46.60),
        ( 51.50, 44.20),
    ])
    # West continuation from y=65.40 to TP1 -> C2.1 -> U2.1
    add_route(b, netmap, "/VBAT_SW", F, 1.8, [
        (  8.80, 65.40),
        (-31.20, 65.40),
        (-33.00, 63.60),
        (-33.00, 60.00),
        (-35.50, 57.50),
        (-38.00, 57.50),
        (-39.50, 56.00),
        (-39.50, 53.00),
    ])
    add_route(b, netmap, "/VBAT_SW", F, 1.6, [
        (-39.50, 53.00),
        (-39.50, 47.40),
        (-38.00, 45.90),
        (-29.90, 45.90),
        (-28.98, 44.98),
        (-27.12, 44.98),
    ])

    # PWR_GATE (0.18 mA gate control): R4.2 -> Q2.1 (F.Cu), Q2.1 -> SW1.2 (B.Cu), zero vias!
    add_route(b, netmap, "/PWR_GATE", F, 0.30, [
        ( 31.62, 61.80),
        ( 39.30, 61.80),
        ( 40.00, 62.50),
    ])
    add_route(b, netmap, "/PWR_GATE", B, 0.30, [
        ( 40.00, 62.50),
        ( 40.00, 58.60),
        ( 48.90, 58.60),
        ( 51.50, 56.00),
        ( 51.50, 26.50),
        ( 55.00, 23.00),
    ])

    # +3V7_SUCTION: U4.3 -> D1.1 -> J5.1 -> C1.1 (F.Cu), TP3 branch (B.Cu)
    add_route(b, netmap, "/+3V7_SUCTION", F, 1.8, [
        ( 25.73,  5.40),
        ( 25.73,  7.94),
        ( 30.50, 12.71),
        ( 30.50, 17.50),
        ( 37.00, 24.00),
        ( 42.20, 24.00),
        ( 43.20, 23.00),
        ( 44.40, 23.00),
    ])
    add_route(b, netmap, "/+3V7_SUCTION", F, 1.2, [
        ( 44.40, 23.00),
        ( 46.00, 23.00),
        ( 46.00, 25.20),
    ])
    add_route(b, netmap, "/+3V7_SUCTION", F, 1.8, [
        ( 46.00, 25.20),
        ( 46.00, 30.00),
        ( 49.00, 33.00),
    ])
    add_route(b, netmap, "/+3V7_SUCTION", B, 1.0, [
        ( 37.00, 24.00),
        ( 33.00, 28.00),
        ( 33.00, 44.00),
    ])

    # DRAIN: J5.2 -> D1.2 (B.Cu), D1.2 -> Q1.2 (F.Cu), zero vias!
    add_route(b, netmap, "/DRAIN", B, 1.2, [(48.00, 23.00), (48.00, 25.20)])
    add_route(b, netmap, "/DRAIN", B, 1.8, [
        ( 48.00, 25.20),
        ( 48.00, 28.20),
        ( 44.10, 32.10),
        ( 44.10, 35.10),
        ( 39.96, 39.24),
        ( 37.00, 39.24),
    ])
    add_route(b, netmap, "/DRAIN", F, 1.8, [
        ( 37.00, 39.24),
        ( 35.76, 38.00),
        ( 28.54, 38.00),
        ( 26.54, 36.00),
        ( 26.54, 34.40),
    ])
    add_route(b, netmap, "/DRAIN", F, 1.4, [(26.54, 34.40), (26.54, 32.00)])

    # =========================================================================
    # 2. MEDIUM-CURRENT: +5V_LOGIC, LEFT1/2, RIGHT1/2 (0.85-1.0 mm)
    # =========================================================================

    add_route(b, netmap, "/+5V_LOGIC", F, 1.2, [
        ( -4.27, 48.40), ( -4.27, 50.94), ( -5.93, 52.60), (-11.88, 52.60),
    ])
    add_route(b, netmap, "/+5V_LOGIC", F, 1.0, [
        (-11.88, 52.60), (-22.04, 52.60), (-27.12, 47.52),
    ])
    add_route(b, netmap, "/+5V_LOGIC", B, 0.90, [
        (-27.12, 47.52), (-25.35, 47.52), (-25.35, 39.65), (-27.00, 38.00),
    ])
    add_route(b, netmap, "/+5V_LOGIC", B, 1.0, [
        (-27.00, 38.00), (-29.40, 40.40), (-29.40, 44.30), (-30.50, 45.40),
        (-43.60, 45.40), (-44.80, 44.20), (-44.80, 38.02), (-47.24, 35.58),
    ])
    add_route(b, netmap, "/+5V_LOGIC", B, 1.0, [
        (-27.00, 38.00), (-27.00, 13.00), (-27.00, 5.00), (-24.00, 2.00),
        (-24.00,  3.40), (-22.20,  5.20), (-11.96, 5.20), (-10.46, 3.70), (-10.46, 2.20),
    ])

    add_route(b, netmap, "/LEFT1", B, 1.0, [
        (-27.12, 52.60), (-29.80, 52.60), (-32.00, 54.80), (-32.00, 55.60),
        (-32.50, 56.10), (-41.90, 56.10), (-43.60, 54.40), (-43.60, 52.00), (-46.00, 52.00),
    ])
    add_route(b, netmap, "/LEFT2", B, 1.0, [
        (-27.12, 55.14), (-29.50, 55.14), (-32.06, 57.70), (-43.10, 57.70),
        (-44.40, 56.40), (-47.40, 56.40), (-48.40, 55.40), (-48.40, 50.00), (-46.00, 50.00),
    ])

    add_route(b, netmap, "/RIGHT1", B, 0.90, [
        (-27.12, 60.22), (-15.50, 60.22), (-15.50, 63.60), (-14.30, 64.80),
        ( -8.90, 64.80), ( -8.90, 52.70),
    ])
    add_route(b, netmap, "/RIGHT1", B, 0.85, [(-8.90, 52.70), (45.60, 52.70)])
    add_route(b, netmap, "/RIGHT1", B, 1.00, [
        (45.60, 52.70), (46.00, 52.30), (46.00, 46.20), (44.00, 44.20), (44.00, 42.00),
    ])

    add_route(b, netmap, "/RIGHT2", F, 0.90, [
        (-27.12, 57.68), (-20.40, 57.68), (-18.50, 59.58), (-18.50, 62.20), (-19.90, 62.20),
    ])
    add_via(b, netmap, "/RIGHT2", -18.50, 62.20, diam=1.00, drill=0.50)
    add_via(b, netmap, "/RIGHT2", -19.90, 62.20, diam=1.00, drill=0.50)
    add_route(b, netmap, "/RIGHT2", B, 0.90, [
        (-19.90, 62.20), (-18.50, 62.20), (-18.50, 65.50), (-17.60, 66.40),
        ( -7.10, 66.40), ( -7.10, 54.15),
    ])
    add_route(b, netmap, "/RIGHT2", B, 0.85, [(-7.10, 54.15), (47.40, 54.15)])
    add_route(b, netmap, "/RIGHT2", B, 1.00, [
        (47.40, 54.15), (47.80, 53.75), (47.80, 45.60), (46.00, 43.80), (46.00, 42.00),
    ])

    # =========================================================================
    # 3. SIGNALS (0.30 mm)
    # =========================================================================

    sensor_specs = [
        ("/SIG", 15.26, -51.70),
        ("/S0",  17.80, -50.90),
        ("/S1",  20.34, -50.15),
        ("/S2",  22.88, -49.40),
        ("/S3",  25.42, -48.65),
    ]
    for netname, py, vx in sensor_specs:
        vy = 16.50 if netname == "/SIG" else py
        if abs(vy - py) > 1e-3:
            add_route(b, netmap, netname, B, 0.30, [(-47.24, py), (-49.60, py), (-50.84, vy), (vx, vy)])
        else:
            add_route(b, netmap, netname, B, 0.30, [(-47.24, py), (vx, vy)])
        add_via(b, netmap, netname, vx, vy, diam=0.70, drill=0.35)

    add_route(b, netmap, "/SIG", F, 0.30, [
        (-51.70, 16.50), (-51.70, 4.50), (-50.80, 3.60), (-7.92, 3.60), (-7.92, 2.20),
    ])
    add_route(b, netmap, "/S0", F, 0.30, [
        (-50.90, 17.80), (-50.90, 5.10), (-50.00, 4.20),
        ( -7.00,  4.20), ( -6.40, 3.60), ( -5.38, 3.60), ( -5.38, 2.20),
    ])
    add_route(b, netmap, "/S1", F, 0.30, [
        (-50.15, 20.34), (-50.15, 5.60), (-49.35, 4.80),
        ( -6.50,  4.80), ( -5.90, 4.20), ( -4.30, 4.20), ( -3.70, 3.60),
        ( -2.84,  3.60), ( -2.84, 2.20),
    ])
    add_route(b, netmap, "/S2", F, 0.30, [
        (-49.40, 22.88), (-49.40, 6.10), (-48.70, 5.40),
        ( -6.10,  5.40), ( -5.50, 4.80), ( -3.90, 4.80), ( -3.30, 4.20),
        ( -1.80,  4.20), ( -1.20, 3.60), ( -0.30, 3.60), ( -0.30, 2.20),
    ])
    add_route(b, netmap, "/S3", F, 0.30, [
        (-48.65, 25.42), (-48.65, 6.60), (-48.05, 6.00),
        ( -5.70,  6.00), ( -5.10, 5.40), ( -3.50, 5.40), ( -2.90, 4.80),
        ( -1.40,  4.80), ( -0.80, 4.20), (  0.80, 4.20), (  1.40, 3.60),
        (  2.24,  3.60), (  2.24, 2.20),
    ])

    add_route(b, netmap, "/LED_DRV", B, 0.30, [
        (-47.24, 7.64), (-44.00, 7.64), (-37.08, 0.72), (6.72, 0.72), (8.00, 2.00),
    ])
    add_route(b, netmap, "/LED_A", F, 0.30, [
        (15.62, 2.00), (17.84, 2.00), (20.74, 4.90),
    ])

    ctrl_specs = [
        ("/PWMA", 25.42, -20.80, 44.98),
        ("/AIN2", 17.80, -21.53, 47.52),
        ("/AIN1", 20.34, -22.26, 50.06),
        ("/BIN1", 15.26, -22.99, 55.14),
        ("/BIN2", 12.72, -23.72, 57.68),
        ("/PWMB", 22.88, -24.45, 58.85),
    ]
    via_y_override = {"/BIN2": 11.00, "/BIN1": 15.26}
    for netname, py, vx, uy in ctrl_specs:
        vy = via_y_override.get(netname, py)
        if netname == "/BIN2":
            vx_use = -25.10
            add_route(b, netmap, netname, F, 0.30, [
                (-32.00, py), (-30.40, py), (-28.68, 11.00), (vx_use, vy),
            ])
            add_via(b, netmap, netname, vx_use, vy, diam=0.60, drill=0.30)
            add_route(b, netmap, netname, B, 0.30, [
                (vx_use, vy), (vx_use, 15.80), (vx, 17.18), (vx, uy), (-11.88, uy),
            ])
        else:
            add_route(b, netmap, netname, F, 0.30, [(-32.00, py), (vx, vy)])
            add_via(b, netmap, netname, vx, vy, diam=0.60, drill=0.30)
            if netname == "/PWMB":
                add_route(b, netmap, netname, B, 0.30, [
                    (vx, vy), (vx, uy), (-13.25, uy), (-11.88, 60.22),
                ])
            else:
                add_route(b, netmap, netname, B, 0.30, [
                    (vx, vy), (vx, uy), (-11.88, uy),
                ])

    add_route(b, netmap, "/BTN3", F, 0.30, [
        (-32.00,  7.64), (-20.05,  7.64), (-20.05, 40.00), (-18.20, 41.85),
    ])
    add_via(b, netmap, "/BTN3", -18.20, 41.85, diam=0.60, drill=0.30)
    add_route(b, netmap, "/BTN3", B, 0.30, [
        (-18.20, 41.85), (-18.00, 42.05), ( -9.50, 42.05), ( -5.95, 45.60),
        ( 38.10, 45.60), ( 39.00, 46.50), ( 39.00, 49.50),
    ])
    add_route(b, netmap, "/BTN3", F, 0.30, [(39.00, 49.50), (39.00, 56.00)])

    add_route(b, netmap, "/BTN2", F, 0.30, [
        (-32.00, 27.96), (-20.60, 27.96), (-20.60, 41.45), (-19.40, 42.65),
    ])
    add_via(b, netmap, "/BTN2", -19.40, 42.65, diam=0.60, drill=0.30)
    add_route(b, netmap, "/BTN2", B, 0.30, [
        (-19.40, 42.65), (-19.30, 42.75), (-10.10, 42.75), ( -6.65, 46.20),
        ( 28.10, 46.20), ( 29.00, 47.10), ( 29.00, 49.50),
    ])
    add_route(b, netmap, "/BTN2", F, 0.30, [(29.00, 49.50), (29.00, 56.00)])

    add_route(b, netmap, "/SUCTION_PWM", F, 0.30, [
        (-32.00, 30.50), (-21.45, 30.50), (-21.45, 42.45),
        (-20.35, 43.55), (-10.20, 43.55), ( -8.65, 45.10),
        ( 20.20, 45.10), ( 20.20, 32.80), ( 21.60, 31.40),
        ( 21.60, 27.40), ( 23.00, 26.00),
    ])

    add_route(b, netmap, "/BTN1", F, 0.30, [
        (-32.00, 33.04), (-30.00, 33.04), (-30.00, 39.60),
        (-25.35, 44.25), (-17.50, 44.25),
    ])
    add_via(b, netmap, "/BTN1", -17.50, 44.25, diam=0.60, drill=0.30)
    add_route(b, netmap, "/BTN1", B, 0.30, [
        (-17.50, 44.25), (-16.70, 43.45), (-10.70, 43.45), ( -7.35, 46.80),
        ( 18.10, 46.80), ( 19.00, 47.70), ( 19.00, 49.50),
    ])
    add_route(b, netmap, "/BTN1", F, 0.30, [(19.00, 49.50), (19.00, 56.00)])

    add_route(b, netmap, "/GATE", F, 0.30, [
        (30.62, 26.00), (27.62, 29.00), (24.00, 29.00),
        (24.00, 32.00), (22.00, 34.00), (22.00, 41.00),
    ])

    for sx in (23.50, 33.50, 43.50):
        add_route(b, netmap, "/GND", F, 0.40, [(sx, 49.50), (sx, 56.00)])

    for gx, gy1, gy2 in [(-4.27, 59.06, 61.60), (14.27, 59.06, 61.60),
                         (25.73, 16.06, 18.60), (44.27, 16.06, 18.60)]:
        add_route(b, netmap, "/GND", F, 0.80, [(gx, gy1), (gx, gy2)])

    return netmap

def add_mounting_keepouts(b):
    cy = 24.8
    fan_holes = {(a * 16.0, cy + b * 16.0) for a in (-1, 1) for b in (-1, 1)}
    holes = list(fan_holes)
    for q in (-1, 1):
        holes.extend([(q * 54.8, 5.0), (q * 54.8, 15.0),
                      (q * 56.5, 44.4), (q * 56.5, 62.4)])
    for hx, hy in holes:
        r = 1.45 if (hx, hy) in fan_holes else 2.15
        z = k.ZONE(b)
        z.SetIsRuleArea(True)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowTracks(False)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetLayerSet(k.LSET.AllCuMask())
        ol = z.Outline()
        ol.NewOutline()
        for i in range(24):
            ang = 2.0 * math.pi * i / 24.0
            ol.Append(pt(hx + r * math.cos(ang), hy + r * math.sin(ang)))
        b.Add(z)

def _pt_seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def add_gnd_pours_and_stitching(b, netmap):
    gnd = netmap["/GND"]
    for layer in (k.F_Cu, k.B_Cu):
        z = k.ZONE(b)
        z.SetNet(gnd)
        z.SetLayer(layer)
        z.SetAssignedPriority(0)
        z.SetLocalClearance(k.FromMM(0.35))
        z.SetMinThickness(k.FromMM(0.25))
        z.SetPadConnection(k.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(k.FromMM(0.35))
        z.SetThermalReliefSpokeWidth(k.FromMM(0.55))
        z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in [(-63.0, -2.0), (63.0, -2.0), (63.0, 80.0), (-63.0, 80.0)]:
            ol.Append(pt(x, y))
        b.Add(z)

    obstacles = []
    for tr in b.GetTracks():
        nn = str(tr.GetNetname())
        if tr.GetClass() == "PCB_VIA":
            p = xy(tr.GetPosition())
            obstacles.append(("pt", p[0], p[1], k.ToMM(tr.GetWidth(k.F_Cu)) / 2.0 + 0.85))
        else:
            a, z = xy(tr.GetStart()), xy(tr.GetEnd())
            if nn != "/GND":
                obstacles.append(("seg", a[0], a[1], z[0], z[1], k.ToMM(tr.GetWidth()) / 2.0 + 0.85))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            pos = xy(p.GetPosition())
            r = max(k.ToMM(p.GetSize().x), k.ToMM(p.GetSize().y)) / 2.0 + 0.90
            obstacles.append(("pt", pos[0], pos[1], r))
    cy = 24.8
    obstacles.append(("pt", 0.0, cy, 6.6 + 1.0))
    for a in (-1, 1):
        for bb in (-1, 1):
            obstacles.append(("pt", a * 16.0, cy + bb * 16.0, 1.9))
    for q in (-1, 1):
        for hx, hy in [(q * 54.8, 5.0), (q * 54.8, 15.0), (q * 56.5, 44.4), (q * 56.5, 62.4)]:
            obstacles.append(("pt", hx, hy, 2.6))

    stitch_pts = [
        (  0.0, 12.0), (  0.0, 37.6), (-12.5, 24.8), ( 12.5, 24.8),
        ( -9.5, 15.3), (  9.5, 15.3), ( -9.5, 34.3), (  9.5, 34.3),
        (-42.0, 10.5), (-35.0,  6.0), (-41.0, 22.0), (-38.0, 35.0),
        (-34.8, 35.6),
        (-20.0,  8.0), ( 14.0,  8.0), ( 22.0, 12.0), ( 35.0, 14.0),
        ( 40.0, 12.0), ( 49.0, 17.5), ( 56.0, 31.0), ( 55.5, 38.0),
        (-43.0, 42.0), (-36.0, 61.5), (-22.0, 62.5), (-15.0, 50.0),
        (  3.0, 57.0), (  7.0, 57.0), ( 25.0, 58.0), ( 35.0, 58.0),
        ( 42.0, 34.0), ( 35.0, 30.0), ( 41.0, 42.0),
        (-25.0, 73.5), (-10.0, 73.5), (  5.0, 73.5), ( 20.0, 73.5),
    ]
    placed = []
    for vx, vy in stitch_pts:
        ok = True
        for obs in obstacles:
            if obs[0] == "pt":
                if math.hypot(vx - obs[1], vy - obs[2]) < obs[3]:
                    ok = False; break
            else:
                if _pt_seg_dist(vx, vy, obs[1], obs[2], obs[3], obs[4]) < obs[5]:
                    ok = False; break
        if ok and all(math.hypot(vx - px, vy - py) >= 2.0 for px, py in placed):
            add_via(b, netmap, "/GND", vx, vy, diam=0.80, drill=0.40)
            placed.append((vx, vy))
    print(f"Placed {len(placed)}/{len(stitch_pts)} GND stitching vias")

def rebuild_silkscreen_and_notes(b):
    to_remove = []
    for d in b.GetDrawings():
        if isinstance(d, k.PCB_TEXT):
            layer = d.GetLayer()
            txt = d.GetText().strip()
            if layer == k.F_SilkS:
                to_remove.append(d)
            elif layer == k.Dwgs_User and k.ToMM(d.GetTextSize().x) < 1.0:
                to_remove.append(d)
            elif layer == k.Dwgs_User and "ACCESS  11" in txt:
                d.SetText("YANTRIKA     /     ACCESS  13   (HIGH-SIDE P-MOSFET SWITCH)")
            elif layer == k.Dwgs_User and "FIT STUDY" in txt:
                d.SetText("REV 13  /  Q2 IPP80P03P4L-04 (TAB=VBAT_SW) + R4 47k  /  SW1: 0.18mA gate only  /  32mm fan pitch assumed")
    for d in to_remove:
        b.Remove(d)

    def silk(x, y, msg, size=0.95, thick=0.14, layer=k.F_SilkS, angle=0.0):
        t = k.PCB_TEXT(b)
        t.SetLayer(layer)
        t.SetText(msg)
        t.SetTextSize(k.VECTOR2I_MM(size, size))
        t.SetTextThickness(k.FromMM(thick))
        t.SetPosition(pt(x, y))
        if angle:
            t.SetTextAngleDegrees(angle)
        b.Add(t)

    labels = [
        # Left / Nano / Battery / Left motor
        (-39.6, 18.0, "U1 NANO", 1.15),
        (-54.8, 25.0, "SIG", 0.80),
        (-45.0, 67.3, "J2 BAT", 0.85),
        (-42.5, 68.7, "XT30", 0.78),
        (-46.0, 46.2, "J3 LEFT", 0.85),
        (-37.0, 46.4, "C2 470u", 0.78),
        (-31.8, 65.8, "TP1 VBAT", 0.78),
        (-25.8, 35.8, "TP2 5V", 0.80),

        # Sensor / LED / Front
        (-21.5,  5.0, "C4 100n", 0.80),
        (-25.5,  7.4, "C3 220u", 0.80),
        ( -4.1,  5.2, "J1 SENSOR", 0.85),
        (-15.7,  2.2, "1", 0.80),
        ( 11.8,  5.0, "R3 330R", 0.80),
        ( 19.5,  9.0, "D2 LED", 0.85),
        ( 17.5,  2.8, "K", 0.80),
        ( 21.4,  2.8, "A", 0.80),

        # Driver & Bucks
        (-19.5, 52.0, "U2", 1.15),
        (-19.5, 54.5, "TB6612", 1.00),
        (  5.0, 53.5, "U3 5V", 1.10),
        (  5.0, 56.2, "MP1584", 0.90),
        ( -0.8, 49.7, "OUT+", 0.80),
        ( -0.8, 60.3, "OUT-", 0.80),
        ( 10.9, 49.7, "IN+", 0.80),
        ( 10.9, 60.3, "IN-", 0.80),

        ( 35.0, 10.5, "U4 3V7", 1.10),
        ( 35.0, 13.2, "MP1584", 0.90),
        ( 29.3,  6.7, "OUT+", 0.80),
        ( 29.3, 17.3, "OUT-", 0.80),
        ( 40.7,  6.7, "IN+", 0.80),
        ( 40.7, 17.3, "IN-", 0.80),

        # Suction fan power / MOSFET / diode / cap / switch
        ( 26.8, 23.0, "R1 220R", 0.80),
        ( 26.5, 36.2, "Q1 FET", 0.85),
        ( 24.0, 34.4, "G", 0.78),
        ( 26.5, 34.4, "D", 0.78),
        ( 29.1, 34.4, "S", 0.78),
        ( 25.8, 38.2, "R2 10k", 0.80),
        ( 33.2, 34.5, "D1", 0.85),
        ( 33.2, 24.0, "K", 0.85),
        ( 33.2, 39.2, "A", 0.85),
        ( 50.8, 20.0, "J5", 0.80),
        ( 42.2, 23.0, "FAN", 0.78),
        ( 45.2, 26.7, "+", 0.75),
        ( 48.8, 26.7, "-", 0.75),
        ( 55.2, 17.5, "SW1", 0.80),
        ( 51.5, 22.8, "PWR", 0.80),
        ( 51.5, 39.5, "C1 470u", 0.80),

        # High-side power switch Q2 + R4
        ( 27.8, 64.0, "R4 47k", 0.80),
        ( 40.0, 64.9, "G", 0.78),
        ( 42.5, 64.9, "D", 0.78),
        ( 45.1, 64.9, "S", 0.78),
        ( 42.5, 66.8, "Q2 P-FET", 0.82),

        # Right motor, test pads, buttons
        ( 45.0, 46.2, "J4 RIGHT", 0.85),
        ( 32.8, 46.2, "TP3 3V7", 0.78),
        ( 39.5, 45.2, "TP4 G", 0.78),
        ( 21.2, 52.8, "SW2", 0.80),
        ( 21.2, 58.0, "BTN1", 0.80),
        ( 31.2, 52.8, "SW3", 0.80),
        ( 31.2, 58.0, "BTN2", 0.80),
        ( 41.2, 52.8, "SW4", 0.80),
        ( 41.2, 58.0, "BTN3", 0.80),

        # Rear legend inside battery bay outline (visible before battery fitted)
        (  0.0, 71.2, "YANTRIKA LF  REV13 DRAFT  |  Q2 IPP80P03P4L-04  TAB=VBAT_SW", 0.85),
        (  0.0, 74.0, "SW1: 0.18mA GATE ONLY  |  VERIFY: FAN 32mm / BUCK POL / STALL AMPS", 0.80),
    ]
    for x, y, msg, sz in labels:
        silk(x, y, msg, size=sz, thick=0.14, angle=(90.0 if msg == "PWR" else 0.0))

    bs = k.PCB_TEXT(b)
    bs.SetLayer(k.B_SilkS)
    bs.SetText("YANTRIKA LF  REV 13 DRAFT  (2L 1oz)")
    bs.SetTextSize(k.VECTOR2I_MM(1.5, 1.5))
    bs.SetTextThickness(k.FromMM(0.22))
    bs.SetMirrored(True)
    bs.SetPosition(pt(0.0, 71.0))
    b.Add(bs)

def main():
    b = load_base()
    add_high_side_switch_parts(b)
    configure_design_rules(b)
    netmap = route_all(b)
    add_mounting_keepouts(b)
    add_gnd_pours_and_stitching(b, netmap)
    rebuild_silkscreen_and_notes(b)

    filler = k.ZONE_FILLER(b)
    ok = filler.Fill(b.Zones())
    print("Zone fill result:", ok)

    k.SaveBoard(str(DST), b)
    print(f"Saved {DST}")

    saved = k.LoadBoard(str(DST))
    tracks = list(saved.GetTracks())
    n_seg = sum(1 for t in tracks if t.GetClass() == "PCB_TRACK")
    n_via = sum(1 for t in tracks if t.GetClass() == "PCB_VIA")
    print(f"Track segments: {n_seg}, Vias: {n_via}, Footprints: {len(list(saved.GetFootprints()))}")

if __name__ == "__main__":
    main()
