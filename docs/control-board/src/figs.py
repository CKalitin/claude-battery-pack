"""The board's circuit, one figure per function. Run: venv/bin/python figs.py [key ...]  (writes fig/*.png and runs the netlist check)."""
import sys, os
import cdraw
import matplotlib.pyplot as plt
from cdraw import PART, val, PIN2NET, Sheet, check, text_overlaps, SHEETS, COMPS, buf, connector, to_gnd, shunt_down
import schemdraw.elements as elm

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig"); os.makedirs(OUT, exist_ok=True)
T = lambda p: (round(float(p[0]), 4), round(float(p[1]), 4))


def conn(s, ref, at, pins, name=None, w=2.6, side="right"):
    """connector as a box with its pins on one side: pins = [(pin, name)], listed top to bottom."""
    n = len(pins)
    sp = [(side, nm, p) for p, nm in (pins if side == "left" else reversed(pins))] if False else [(side, nm, p) for p, nm in pins]
    e = s.ic(ref, at, sp, size=(w, n * 1.0 + 0.4), name=name or f"{ref}", pinspacing=1.0, anchor=None)
    return e


def contactor():
    s = Sheet("f07_contactor", "The contactor coil closes only when the ESP32 and the BQ76952 both turn their FET on")
    c = connector(s, "J204", 3.0, [("1", 22.0, "X1 +"), ("2", 20.0, "X2 −")], "J204  GV14 coil")
    p1, p2 = c["1"], c["2"]
    s.wire([p1, (p1[0] + 1.2, p1[1])], "+BATT"); s.tag((p1[0] + 1.2, p1[1]), "+BATT", "right")
    XC, YX2 = 18.0, p2[1]
    q1 = s.fet("Q801", (XC, 16.75), "n", anchor="drain", rev=True, pins=("4", ("1", "2", "3"), ("5", "6", "7", "8")))
    q2 = s.fet("Q802", (XC, 8.75), "n", anchor="drain", rev=True, pins=("4", ("1", "2", "3"), ("5", "6", "7", "8")))
    s.wire([p2, (XC, YX2), T(q1.drain)], "GV14_X2")
    s.wire([T(q1.source), T(q2.drain)], "/8. CONTACTOR/GV14_MID")
    s.wire([T(q2.source), (XC, 6.4)], "GND"); s.gnd((XC, 6.4))
    for q, en, rdn, rser, rpd, bufref, vnet, cref in (
            (q1, "GV14_EN", "R801", "R802", "R803", "U801", "+5V", "C801"),
            (q2, "BQ_DDSG", "R804", "R805", "R806", "U802", "BQ_REG2", "C802")):
        g = T(q.gate); gn = "Net-(D801-K)" if q is q1 else "Net-(Q802-G)"
        y = g[1]
        s.wire([g, (9.6, y)], gn)
        rs = s.two(rser, "R", (9.6, y), "left", pins=("2", "1"), side="above", text=L1(rser))
        shunt_down(s, rpd, "R", (10.8, y), side="right", length=1.6, text=L1(rpd))
        b, vt, vb = buf(s, bufref, T(rs.end), vnet, vcc_up=2.0)
        ip = T(b.in1)
        s.wire([ip, (0.0, y)], en); s.tag((0.0, y), en, "left")
        shunt_down(s, rdn, "R", (1.6, y), side="right", length=1.6, text=L1(rdn))
        to_gnd(s, vb, 0.2)
        s.wire([vt, (vt[0] - 1.8, vt[1])], vnet); s.tag(vt, vnet, "up")
        shunt_down(s, cref, "C", (vt[0] - 1.8, vt[1]), side="left", length=1.2, text=L1(cref))
    d = s.two("D801", "D", (14.0, 12.0), "up", pins=("1", "3"), side="left", length=2.4, text="D801\nBAS116")
    s.wire([(XC, 12.0), T(d.start)], "/8. CONTACTOR/GV14_MID")
    s.wire([T(d.end), (14.0, T(q1.gate)[1])], "Net-(D801-K)")
    xs = 23.0
    s.wire([(XC, YX2), (xs, YX2)], "GV14_X2")
    r7 = s.two("R807", "R", (xs, YX2), "down", pins=("1", "2"), side="right", length=2.0, text=L1("R807"))
    q3 = s.fet("Q803", (xs, 14.25), "n", anchor="gate", rev=True, pins=("1", "2", "3"))
    gq = T(q3.gate)
    s.wire([T(r7.end), gq], "Net-(D802-K)")
    s.wire([(xs, gq[1] + 0.6), (xs - 1.6, gq[1] + 0.6)], "Net-(D802-K)")
    dz = s.two("D802", "Z", (xs - 1.6, gq[1] + 0.6 - 2.0), "up", pins=("2", "1"), side="left", length=2.0, text="D802\n18 V")
    s.gnd(T(dz.start))
    to_gnd(s, T(q3.source), 0.6)
    dd = T(q3.drain)
    s.wire([dd, (dd[0], dd[1] + 0.8), (dd[0] + 1.2, dd[1] + 0.8)], "SNS_GV14"); s.tag((dd[0] + 1.2, dd[1] + 0.8), "SNS_GV14", "right")
    return s


def power_taps():
    s = Sheet("f01_taps", "Two pack taps enter the board through their own fuses; B+ is clamped by a 15 V TVS and decoupled before anything else uses it")
    c = connector(s, "J203", 4.0, [("6", 22.0, "pack−"), ("4", 19.4, "LOAD+"), ("2", 16.8, "B+")], "J203\npower taps")
    pB, pL, pG = c["2"], c["4"], c["6"]
    s.wire([pG, (7.4, pG[1])], "GND"); s.tp("TP304", (7.4, pG[1]), "right"); to_gnd(s, (6.2, pG[1]), 0.0)
    s.wire([pL, (pL[0] + 1.4, pL[1])], "Net-(J203-Pin_4)")
    f2 = s.two("F202", "F", (pL[0] + 1.4, pL[1]), "right", pins=("1", "2"), side="above", text="F202 2 A")
    s.wire([T(f2.end), (11.0, pL[1])], "LOAD_P"); s.tag((11.0, pL[1]), "LOAD_P", "right", text="LOAD+ (precharge sense, BQ PACK)")
    s.wire([pB, (pB[0] + 1.4, pB[1])], "Net-(J203-Pin_2)")
    f1 = s.two("F201", "F", (pB[0] + 1.4, pB[1]), "right", pins=("1", "2"), side="below", text="F201 5 A")
    yB = pB[1]
    s.wire([T(f1.end), (28.0, yB)], "+BATT")
    s.wire([(10.6, yB), (10.6, yB + 1.0)], "+BATT"); s.tp("TP301", (10.6, yB + 1.0), "right")
    shunt_down(s, "D301", "TVS", (13.6, yB), pins=("1", "2"), text="D301\nSMAJ15A", length=2.0)
    for i, r in enumerate(("C301", "C302", "C303")):
        shunt_down(s, r, "C", (18.6 + 3.4 * i, yB), length=2.0)
    s.tag((28.0, yB), "+BATT", "right")
    return s


def power_buck():
    s = Sheet("f02_buck", "A 1.2 MHz buck makes 5 V from B+; it runs only while the BQ76952's REG1 output holds its EN pin high")
    u = s.ic("U301", (10.0, 10.0), [("left", "VIN", "3"), ("left", "EN", "2"), ("right", "BST", "6"), ("right", "SW", "5"), ("right", "FB", "8"),
                                     ("bottom", "SS", "7"), ("bottom", "RT", "1"), ("bottom", "GND", "4")],
             size=(7.4, 8.4), name="U301  TPS62933 buck", anchor="p3", pinspacing=2.4)
    vin = T(u.p3); s.wire([(vin[0] - 2.0, vin[1]), vin], "+BATT"); s.tag((vin[0] - 2.0, vin[1]), "+BATT", "left")
    en, ss, rt, gd = T(u.p2), T(u.p7), T(u.p1), T(u.p4)
    s.wire([en, (en[0] - 5.6, en[1])], "Net-(U301-EN)")
    shunt_down(s, "R301", "R", (en[0] - 2.4, en[1]), side="left", length=2.6)
    r7 = s.two("R307", "R", (en[0] - 5.6, en[1]), "down", pins=("2", "1"), side="left", length=2.6)
    s.tag(T(r7.end), "BQ_REG1", "down")
    s.wire([ss, (ss[0], ss[1] - 0.6)], "Net-(U301-SS)")
    shunt_down(s, "C307", "C", (ss[0], ss[1] - 0.6), side="left", length=2.0, pins=("1", "2"))
    to_gnd(s, rt, 0.8); to_gnd(s, gd, 0.8)
    bst, sw, fb = T(u.p6), T(u.p5), T(u.p8)
    xc = bst[0] + 1.0
    s.wire([bst, (xc, bst[1])], "Net-(U301-BST)")
    s.two("C304", "C", (xc, bst[1]), "down", pins=("1", "2"), side="right", length=bst[1] - sw[1], text="C304\n100n")
    s.wire([sw, (xc + 3.4, sw[1])], "Net-(U301-SW)")
    l1 = s.two("L301", "L", (xc + 3.4, sw[1]), "right", pins=("1", "2"), side="above", length=2.2, text="L301\n3.3 µH")
    x5 = T(l1.end)[0] + 0.8
    s.wire([T(l1.end), (x5, sw[1])], "+5V")
    r2 = s.two("R302", "R", (x5, sw[1]), "down", pins=("1", "2"), side="right", length=sw[1] - fb[1])
    shunt_down(s, "R303", "R", T(r2.end), side="right", length=2.2, pins=("1", "2"))
    s.wire([fb, T(r2.end)], "Net-(U301-FB)")
    s.wire([(x5, sw[1]), (x5 + 9.4, sw[1])], "+5V")
    shunt_down(s, "C305", "C", (x5 + 3.6, sw[1]), length=2.0)
    shunt_down(s, "C306", "C", (x5 + 6.8, sw[1]), length=2.0)
    s.wire([(x5 + 6.8, sw[1]), (x5 + 6.8, sw[1] + 1.2)], "+5V"); s.tp("TP302", (x5 + 6.8, sw[1] + 1.2), "up")
    s.tag((x5 + 9.4, sw[1]), "+5V", "right")
    return s


def power_3v3():
    s = Sheet("f03_3v3", "The 3.3 V rail takes whichever is higher, the 5 V buck or USB VBUS, so the ESP32 can be flashed with no pack")
    s.tag((0.0, 8.0), "+5V", "left"); s.wire([(0.0, 8.0), (2.0, 8.0)], "+5V")
    d2 = s.two("D302", "S", (2.0, 8.0), "right", pins=("2", "1"), side="above", text="D302 SS14")
    s.tag((0.0, 4.0), "VBUS", "left"); s.wire([(0.0, 4.0), (2.0, 4.0)], "VBUS")
    d3 = s.two("D303", "S", (2.0, 4.0), "right", pins=("2", "1"), side="below", text="D303 SS14")
    r6 = s.two("R306", "R", (1.0, 4.0), "down", pins=("1", "2"), side="right", length=1.6, text="R306\n1Ω")
    shunt_down(s, "C308", "C", T(r6.end), side="right", length=1.4, )
    xn = T(d2.end)[0] + 1.0
    s.wire([T(d2.end), (xn, 8.0), (xn, 4.0), T(d3.end)], "/3. POWER/V_LDO")
    s.wire([(xn, 6.0), (xn + 4.0, 6.0)], "/3. POWER/V_LDO")
    shunt_down(s, "C310", "C", (xn + 1.2, 6.0), side="right", length=1.6)
    u = s.ic("U303", (xn + 4.0, 6.0), [("left", "IN", "3"), ("right", "OUT", "2"), ("bottom", "GND", "1")], size=(3.6, 2.4),
             name="U303\nTLV1117\n3.3 V", anchor="p3")
    to_gnd(s, T(u.p1), 0.4)
    o = T(u.p2)
    s.wire([o, (o[0] + 6.0, o[1])], "+3V3")
    shunt_down(s, "C311", "C", (o[0] + 1.5, o[1]), side="right", length=1.6)
    s.wire([(o[0] + 4.5, o[1]), (o[0] + 4.5, o[1] + 0.8)], "+3V3"); s.tp("TP303", (o[0] + 4.5, o[1] + 0.8), "up")
    s.tag((o[0] + 6.0, o[1]), "+3V3", "right")
    return s


def cells():
    s = Sheet("f04_cells", "Each cell tap reaches the BQ76952 through a 20 Ω resistor, with 220 nF across each cell group to filter the measurement")
    rows = [("1", 30.0, "CELL4"), ("2", 27.0, "CELL3"), ("3", 24.0, "CELL2"), ("4", 21.0, "CELL1"), ("5", 18.0, "CELL0")]
    pins = rows + [("6", 15.0, "GND")] + [(str(6 + i), 15.0 - 1.5 * i, f"NTC{i}") for i in range(1, 6)] + [(("12", "MP"), 5.4, "GND")]
    c = connector(s, "J201", 4.0, pins, "J201  flex (12 pin)", name_side="bottom")
    nodes = ["Net-(U401-VC16)", "Net-(U401-VC10)", "Net-(U401-VC2)", "Net-(U401-VC1)", "Net-(U401-VC0)"]
    taps = ["CELL4_TAP", "CELL3_TAP", "CELL2_TAP", "CELL1_TAP", "CELL0_TAP"]
    u = s.ic("U401", (19.6, 30.0), [("left", "VC16", "48"), ("left", "VC3…VC15", tuple(str(i) for i in range(1, 14))), ("left", "VC2", "14"),
                                      ("left", "VC1", "15"), ("left", "VC0", "16"), ("left", "VSS", "17"),
                                      ("right", "VSS", "17x"), ],
             size=(7.0, 18.0), name="U401  BQ76952 (1 of 3): cell inputs", anchor="p48", pinspacing=3.0) if False else None
    u = s.ic("U401", (19.6, 30.0), [("left", "VC16", "48"), ("left", "VC3…VC15", tuple(str(i) for i in range(1, 14))), ("left", "VC2", "14"),
                                      ("left", "VC1", "15"), ("left", "VC0", "16"),
                                      ("right", "VSS", "17"), ("right", "SRP", "18"), ("right", "SRN", "20"), ("right", "FUSE", "38"), ("right", "LD", "41")],
             size=(9.6, 15.0), name="U401  BQ76952\n(1 of 3): cell inputs", anchor="p48", pinspacing=3.0)
    for i, ((pn, y, _), n, tp) in enumerate(zip(rows, nodes, taps)):
        p0 = c[pn]
        s.wire([p0, (p0[0] + 1.8, y)], tp)
        r = s.two(f"R40{i + 1}", "R", (p0[0] + 1.8, y), "right", pins=("1", "2"), side="above", length=2.0, text=L1(f"R40{i + 1}"))
        vp = T(getattr(u, "p" + {0: "48", 1: "1", 2: "14", 3: "15", 4: "16"}[i]))
        assert abs(vp[1] - y) < 1e-6, (vp, y)
        s.wire([T(r.end), vp], n)
    s.wire([(6.4, 30.0), (6.4, 32.2)], "CELL4_TAP"); s.tp("TP402", (6.4, 32.2), "up")
    s.two("C401", "C", (11.4, 30.0), "down", pins=("1", "2"), side="right", length=3.0)
    s.two("C402", "C", (15.0, 27.0), "down", pins=("1", "2"), side="right", length=3.0)
    s.two("C403", "C", (11.4, 24.0), "down", pins=("1", "2"), side="right", length=3.0)
    shunt_down(s, "C404", "C", (15.0, 21.0), side="right", length=1.6)
    shunt_down(s, "C405", "C", (12.6, 18.0), side="right", length=1.6)
    shunt_down(s, "R406", "R", (6.0, 18.0), side="right", length=2.4, pins=("1", "2"), text=L1("R406"), fix=True)
    to_gnd(s, c["6"], 0.0)
    for i in range(1, 6):
        q = c[str(6 + i)]; s.wire([q, (q[0] + 1.0, q[1])], f"FLEX_NTC{i}"); s.tag((q[0] + 1.0, q[1]), f"FLEX_NTC{i}", "right")
    to_gnd(s, c["12"], 0.0)
    gp = [T(getattr(u, "p" + k)) for k in ("17", "18", "20", "38", "41")]
    xb = gp[0][0] + 1.2
    for q in gp: s.wire([q, (xb, q[1])], "GND")
    s.wire([(xb, gp[0][1]), (xb, gp[-1][1] - 0.8)], "GND"); s.gnd((xb, gp[-1][1] - 0.8))
    return s


def bq_supply():
    s = Sheet("f05_bq_supply", "The BQ76952 is fed from B+ through two diodes: one to its BAT pin, one to an NPN it drives as a pre-regulator")
    u = s.ic("U401", (18.0, 30.0), [("top", "BAT, CP1", ("47", "46")), ("left", "REGIN", "36"), ("left", "BREG", "37"),
                                      ("right", "REG1", "35"), ("right", "REG2", "34"), ("right", "REG18", "24"), ("right", "PACK", "42")],
             size=(7.4, 12.0), name="U401  BQ76952\n(2 of 3): supplies", anchor="p36", pinspacing=2.8, lblloc="bottom")
    bat, rgi, brg = T(u.p47), T(u.p36), T(u.p37)
    yA = bat[1] + 2.0
    s.tag((0.0, yA), "+BATT", "left")
    s.wire([(0.0, yA), (1.0, yA)], "+BATT")
    d1 = s.two("D401", "D", (1.0, yA), "right", pins=("1", "3"), side="above", text="D401\nBAS116")
    s.wire([T(d1.end), (T(d1.end)[0] + 0.6, yA)], "Net-(D401-K)")
    r7 = s.two("R407", "R", (T(d1.end)[0] + 0.6, yA), "right", pins=("1", "2"), side="above")
    s.wire([T(r7.end), (bat[0], yA), bat], "Net-(U401-BAT)")
    shunt_down(s, "C406", "C", (T(r7.end)[0] + 2.2, yA), length=1.6, side="right", text="C406\n1µ", fix=True)
    shunt_down(s, "C407", "C", (T(r7.end)[0] + 5.6, yA), length=1.6, side="right", text="C407\n100p", fix=True)
    xt = T(r7.end)[0] + 9.0
    s.wire([(xt, yA), (xt, yA + 1.0)], "Net-(U401-BAT)"); s.tp("TP401", (xt, yA + 1.0), "up")
    yB = rgi[1] + 1.3933
    q = s.bjt("Q401", (11.6, yB), anchor="collector", pins=("1", "3", "2"), loc="right")
    s.wire([(0.6, yA), (0.6, yB), (1.0, yB)], "+BATT")
    d2 = s.two("D402", "D", (1.0, yB), "right", pins=("1", "3"), side="below", text="D402\nBAS116")
    s.wire([T(d2.end), (T(d2.end)[0] + 0.6, yB)], "Net-(D402-K)")
    r10 = s.two("R410", "R", (T(d2.end)[0] + 0.6, yB), "right", pins=("1", "2"), side="below")
    s.wire([T(r10.end), T(q.collector)], "Net-(Q401-C)")
    shunt_down(s, "C410", "C", (T(r10.end)[0] + 0.8, yB), length=1.4, side="right", text="C410\n1µ", fix=True)
    s.wire([T(q.emitter), rgi], "/4. CELL MONITOR/REGIN")
    shunt_down(s, "C411", "C", (15.4, rgi[1]), length=1.4, side="left", fix=True)
    s.wire([(16.6, rgi[1]), (16.6, rgi[1] + 1.0)], "/4. CELL MONITOR/REGIN"); s.tp("TP404", (16.6, rgi[1] + 1.0), "up")
    b = T(q.base)
    s.wire([b, (b[0] - 0.8, b[1]), (b[0] - 0.8, brg[1]), brg], "/4. CELL MONITOR/BREG")
    shunt_down(s, "R411", "R", (15.0, brg[1]), length=2.0, side="right")
    for pin, net, cap, tp in (("35", "BQ_REG1", "C409", "TP403"), ("34", "BQ_REG2", "C415", None), ("24", "Net-(U401-REG18)", "C408", None)):
        pp = T(getattr(u, "p" + pin))
        xe = pp[0] + (5.4 if net.startswith("BQ") else 1.4)
        s.wire([pp, (xe, pp[1])], net)
        shunt_down(s, cap, "C", (pp[0] + 1.2, pp[1]) if net.startswith("BQ") else (xe, pp[1]), length=1.4, side="right")
        if tp: s.wire([(pp[0] + 4.4, pp[1]), (pp[0] + 4.4, pp[1] + 0.9)], net); s.tp(tp, (pp[0] + 4.4, pp[1] + 0.9), "up")
        if net.startswith("BQ"): s.tag((xe, pp[1]), net, "right")
    pk = T(u.p42)
    s.wire([pk, (pk[0] + 0.8, pk[1])], "Net-(U401-PACK)")
    r8 = s.two("R408", "R", (pk[0] + 0.8, pk[1]), "right", pins=("2", "1"), side="below")
    s.wire([T(r8.end), (T(r8.end)[0] + 0.6, pk[1])], "LOAD_P"); s.tag((T(r8.end)[0] + 0.6, pk[1]), "LOAD_P", "right")
    return s


def L1(ref):
    return f"{ref} {cdraw.val(ref)}"


def bq_io():
    s = Sheet("f06_bq_io", "Three flex thermistors feed the BQ76952 directly, the wake button pulls its TS2 pin low, and the ESP32 talks to it over SPI")
    u = s.ic("U401", (12.0, 0.0), [("left", "TS1", "21", ("z", 21.0)), ("left", "TS3", "23", ("z", 18.0)), ("left", "DFETOFF", "30", ("z", 15.0)),
                                     ("left", "TS2/WAKE", "22", ("z", 3.6)),
                                     ("right", "CS", "29"), ("right", "SCLK", "26"), ("right", "MOSI", "28"), ("right", "MISO", "27"),
                                     ("right", "ALERT", "25"), ("right", "RST_SHUT", "33"), ("right", "DCHG", "31"), ("right", "DDSG", "32")],
             size=(7.6, 24.0), name="U401  BQ76952\n(3 of 3)", pinspacing=2.8, sides={"left": 3.0}, lblloc="top")
    for pin, tag, r, c_, net in (("21", "FLEX_NTC1", "R412", "C412", "/4. CELL MONITOR/TS1"), ("23", "FLEX_NTC2", "R413", "C413", "/4. CELL MONITOR/TS3"),
                                 ("30", "FLEX_NTC3", "R414", "C414", "/4. CELL MONITOR/DFETOFF")):
        pp = T(getattr(u, "p" + pin))
        s.wire([(pp[0] - 11.4, pp[1]), (pp[0] - 9.0, pp[1])], tag); s.tag((pp[0] - 11.4, pp[1]), tag, "left")
        rr = s.two(r, "R", (pp[0] - 9.0, pp[1]), "right", pins=("1", "2"), side="above", length=2.0, text=L1(r), fix=True)
        s.wire([T(rr.end), pp], net)
        shunt_down(s, c_, "C", (pp[0] - 5.4, pp[1]), length=1.6, side="right", text=L1(c_), fix=True)
    tw = T(u.p22)
    xn = tw[0] - 1.2
    yn = tw[1] - 7.0
    s.wire([tw, (xn, tw[1]), (xn, yn)], "/4. CELL MONITOR/TS2_WAKE")
    r18 = s.two("R418", "R", (xn + 0.8, yn), "right", pins=("2", "1"), side="above", length=2.0, text=L1("R418"))
    s.wire([(xn, yn), (xn + 0.8, yn)], "/4. CELL MONITOR/TS2_WAKE")
    xb = T(r18.end)[0] + 1.6
    s.wire([T(r18.end), (xb, yn)], "BTN_IN")
    shunt_down(s, "D403", "TVS", (xb, yn), side="right", length=2.0, pins=("1", "2"), text="D403\nTSD12C")
    c = connector(s, "J208", xb + 6.8, [("1", yn, "BTN"), ("2", yn - 2.0, "GND")], "J208  wake button", side="left", w=2.6)
    s.wire([c["1"], (xb, yn)], "BTN_IN")
    to_gnd(s, c["2"], 0.0)
    yb = yn - 3.6
    s.two("D404", "D", (xn, yb), "up", pins=("1", "3"), side="left", length=3.6, text="D404\nBAS116", fix=True)
    s.wire([(xn, yb), (xn - 8.4, yb)], "BUTTON"); s.tag((xn - 8.4, yb), "BUTTON", "left")
    r19 = s.two("R419", "R", (xn - 6.6, yb), "up", pins=("2", "1"), side="left", length=2.4, text=L1("R419"), fix=True)
    s.tag(T(r19.end), "+3V3", "up")
    for pin, net, pull in (("29", "BQ_CS", "R416"), ("26", "BQ_SCLK", None), ("28", "BQ_MOSI", None), ("27", "BQ_MISO", "R415"),
                           ("25", "BQ_ALERT", None), ("33", "BQ_RST_SHUT", "R409"), ("31", "BQ_DCHG", None), ("32", "BQ_DDSG", None)):
        pp = T(getattr(u, "p" + pin))
        s.wire([pp, (pp[0] + 4.6, pp[1])], net); s.tag((pp[0] + 4.6, pp[1]), net, "right")
        if pull == "R416":
            r = s.two(pull, "R", (pp[0] + 2.6, pp[1]), "up", pins=("2", "1"), side="right", length=2.2, text=L1(pull)); s.tag(T(r.end), "+3V3", "up")
        elif pull:
            shunt_down(s, pull, "R", (pp[0] + 1.8, pp[1]), length=1.6, side="right", pins=("1", "2"), text=L1(pull))
    return s


def mcu():
    s = Sheet("f08_mcu", "The ESP32-S3 talks to the BQ76952 and the shunt over SPI, drives the contactor, relays and LEDs, and reads the analog sense lines")
    left = [("IO0", "27"), ("IO15", "8"), ("IO17", "10"), ("IO11", "19"), ("IO18", "11"), ("IO16", "9"), ("IO10", "18"), ("IO12", "20"),
            ("USB D−", "13"), ("USB D+", "14"), ("TXD0", "37"), ("IO39", "32"), ("GND", ("1", "40", "41")), ("IO45", "26")]
    right = [("IO1", "39"), ("IO9", "17"), ("IO8", "12"), ("IO6", "6"), ("IO7", "7"), ("IO5", "5"), ("IO41", "34"), ("IO4", "4"), ("IO46", "16"),
             ("RXD0", "36"), ("IO47", "24"), ("IO2", "38"), ("IO21", "23"), ("IO48", "25"), ("IO13", "21"), ("IO35", "28"), ("IO36", "29"),
             ("IO37", "30"), ("IO38", "31"), ("IO14", "22")]
    pins = [("top", "EN", "3"), ("top", "3V3", "2")]
    pins += [("left", n, p) for n, p in left] + [("right", n, p) for n, p in right]
    u = s.ic("U501", (0.0, 0.0), pins, size=(7.0, 26.0), name="U501  ESP32-S3-WROOM-1U", pinspacing=1.2, sides={"left": 1.75, "top": 2.6}, lblloc="bottom")
    P = lambda n: T(getattr(u, "p" + n))
    # right side: plain net tags
    for n, p in right:
        pp = P(p); net = PIN2NET[("U501", p)]
        s.wire([pp, (pp[0] + 1.2, pp[1])], net); s.tag((pp[0] + 1.2, pp[1]), net, "right")
    # left side
    for n, p in left:
        p = p if isinstance(p, str) else p[0]
        pp = P(p); net = PIN2NET[("U501", p)]
        if p == "1":
            s.wire([pp, (pp[0] - 2.6, pp[1])], "GND"); s.tp("TP503", (pp[0] - 2.6, pp[1]), "left"); s.gnd((pp[0] - 1.2, pp[1]))
        elif p == "27":
            s.wire([pp, (pp[0] - 1.4, pp[1])], net); s.tp("TP502", (pp[0] - 1.4, pp[1]), "left")
        elif net.startswith("/5. MCU/BQ_"):
            r = {"8": "R508", "10": "R509", "11": "R510", "9": "R511", "18": "R512", "19": "R513"}[p]
            s.wire([pp, (pp[0] - 2.0, pp[1])], net)
            rr = s.two(r, "R", (pp[0] - 2.0, pp[1]), "left", pins=("1", "2"), side="above", length=1.6, text=L1(r), fix=True)
            tn = PIN2NET[(r, "2")]
            s.wire([T(rr.end), (pp[0] - 4.2, pp[1])], tn); s.tag((pp[0] - 4.2, pp[1]), tn, "left")
        elif p == "26":
            s.wire([pp, (pp[0] - 4.4, pp[1])], net); s.tag((pp[0] - 4.4, pp[1]), net, "left")
            shunt_down(s, "R502", "R", (pp[0] - 3.4, pp[1]), side="left", length=2.6, text="R502\n100k", fix=True)
        else:
            s.wire([pp, (pp[0] - 1.2, pp[1])], net); s.tag((pp[0] - 1.2, pp[1]), net, "left")
    # power and reset on top
    en, v3 = P("3"), P("2")
    yb = en[1] + 4.6
    s.wire([v3, (v3[0], yb)], "+3V3")
    s.wire([(en[0] - 1.6, yb), (v3[0] + 7.0, yb)], "+3V3"); s.tag((v3[0] + 7.0, yb), "+3V3", "right")
    shunt_down(s, "C501", "C", (v3[0] + 1.6, yb), side="right", length=1.6, text="C501\n100n", fix=True)
    shunt_down(s, "C502", "C", (v3[0] + 4.4, yb), side="right", length=1.6, text="C502\n10µ", fix=True)
    ye = en[1] + 2.2
    s.wire([en, (en[0], ye)], "/5. MCU/EN")
    s.two("R503", "R", (en[0], yb), "down", pins=("1", "2"), side="right", length=yb - ye, text="R503\n10k", fix=True)
    s.wire([(en[0], ye), (en[0] - 1.8, ye)], "/5. MCU/EN")
    c3 = s.two("C503", "C", (en[0] - 1.8, ye), "left", pins=("1", "2"), side="above", length=1.6, text=L1("C503"), fix=True)
    s.gnd(T(c3.end))
    s.wire([(en[0], ye), (en[0], ye)], "/5. MCU/EN")
    s.wire([(en[0], ye - 0.8), (en[0] - 1.4, ye - 0.8)], "/5. MCU/EN"); s.tp("TP501", (en[0] - 1.4, ye - 0.8), "left")
    return s


def usb():
    s = Sheet("f09_usb", "The USB-C port is for flashing and logs only: 5.1 kΩ on each CC pin asks for 5 V, and a TVS array guards the data lines")
    c = connector(s, "J601", 4.0, [(("A4", "A9", "B4", "B9"), 22.0, "VBUS"), ("A5", 19.6, "CC1"), ("B5", 17.2, "CC2"),
                                    (("A6", "B6"), 14.4, "D+"), (("A7", "B7"), 12.0, "D−"), (("A1", "B1", "A12", "B12", "SH"), 9.6, "GND")],
                  "J601  USB-C", side="right", w=3.0)
    for pin, r in (("A5", "R601"), ("B5", "R602")):
        q = (c[pin][0] + 2.4, c[pin][1]); s.wire([c[pin], q], PIN2NET[(r, "1")])
        rr = s.two(r, "R", q, "right", pins=("1", "2"), side="above", length=2.0, text=L1(r), fix=True)
        s.gnd(T(rr.end))
    to_gnd(s, c["A1"], 0.0)
    u = s.ic("U601", (16.0, 14.4), [("left", "I/O1", "1", ("z", 5.2)), ("left", "I/O2", "3", ("z", 2.8)), ("right", "I/O1", "6", ("z", 5.2)),
                                     ("right", "I/O2", "4", ("z", 2.8)), ("right", "GND", "2", ("z", 0.8)), ("top", "VBUS", "5", ("z", 7.4))],
             size=(8.8, 7.2), name="U601  USBLC6-2", anchor="p1", pinspacing=2.4, lblloc="bottom")
    s.wire([c["A6"], T(u.p1)], "/6. USB-C/USB_CONN_D_P")
    s.wire([c["A7"], T(u.p3)], "/6. USB-C/USB_CONN_D_N")
    vb = T(u.p5)
    s.wire([c["A4"], (vb[0] + 7.0, 22.0)], "VBUS"); s.tag((vb[0] + 7.0, 22.0), "VBUS", "right", text="VBUS (to the\n3.3 V regulator)")
    s.wire([vb, (vb[0], 22.0)], "VBUS")
    shunt_down(s, "C603", "C", (11.4, 22.0), side="right", length=1.6, fix=True)
    g2 = T(u.p2); s.wire([g2, (g2[0] + 0.8, g2[1])], "GND"); s.gnd((g2[0] + 0.8, g2[1]))
    for pin, r, net in (("6", "R604", "USB_D_P"), ("4", "R603", "USB_D_N")):
        pp = T(getattr(u, "p" + pin))
        s.wire([pp, (pp[0] + 2.2, pp[1])], PIN2NET[(r, "1")])
        rr = s.two(r, "R", (pp[0] + 2.2, pp[1]), "right", pins=("1", "2"), side="above" if pin == "6" else "below", length=2.0, text=L1(r), fix=True)
        s.wire([T(rr.end), (T(rr.end)[0] + 2.2, pp[1])], net); s.tag((T(rr.end)[0] + 2.2, pp[1]), net, "right", text=f"{net}\n(ESP32)")
    return s


def shunt():
    s = Sheet("f10_shunt", "The Tesla shunt module speaks 5 V SPI: a TXU0304 shifts the ESP32's 3.3 V lines, and a 10k over 18k divider brings its 5 V overcurrent flag down to 3.2 V")
    u = s.ic("U701", (0.0, 0.0), [("left", "A1", "2", ("z", 9.0)), ("left", "A2", "3", ("z", 7.0)), ("left", "A3", "4", ("z", 5.0)),
                                   ("left", "A4Y", "5", ("z", 3.0)), ("left", "OE", "8", ("z", 1.0)),
                                   ("right", "B1Y", "13", ("z", 9.0)), ("right", "B2Y", "12", ("z", 7.0)), ("right", "B3Y", "11", ("z", 5.0)),
                                   ("right", "B4", "10", ("z", 3.0)), ("right", "GND", "7", ("z", 1.0)),
                                   ("top", "VCCA", "1", ("z", 1.6)), ("top", "VCCB", "14", ("z", 6.0))],
             size=(7.6, 11.4), name="U701  TXU0304", pinspacing=2.0, sides={"top": 3.2}, lblloc="bottom")
    P = lambda n: T(getattr(u, "p" + n))
    for pin, net in (("2", "SH_NSS"), ("3", "SH_SCK"), ("4", "SH_MOSI"), ("5", "SH_MISO")):
        pp = P(pin); s.wire([pp, (pp[0] - 1.4, pp[1])], net); s.tag((pp[0] - 1.4, pp[1]), net, "left", text=f"{net} (ESP32)")
    oe = P("8"); s.wire([oe, (oe[0] - 1.4, oe[1])], "+3V3"); s.tag((oe[0] - 1.4, oe[1]), "+3V3", "left")
    g7 = P("7"); s.wire([g7, (g7[0] + 0.8, g7[1])], "GND"); s.gnd((g7[0] + 0.8, g7[1]))
    va, vb = P("1"), P("14")
    s.wire([va, (va[0], va[1] + 2.4), (va[0] - 8.0, va[1] + 2.4)], "+3V3"); s.tag((va[0] - 8.0, va[1] + 2.4), "+3V3", "left")
    shunt_down(s, "C701", "C", (va[0] - 2.4, va[1] + 2.4), side="left", length=1.4, text="C701\n100n", fix=True)
    s.wire([vb, (vb[0], vb[1] + 2.4), (vb[0] + 8.0, vb[1] + 2.4)], "+5V"); s.tag((vb[0] + 8.0, vb[1] + 2.4), "+5V", "right")
    shunt_down(s, "C702", "C", (vb[0] + 2.4, vb[1] + 2.4), side="right", length=1.4, text="C702\n100n", fix=True)
    xj = P("13")[0] + 10.0
    rows = [("13", "R703", "6", "NSS"), ("12", "R704", "4", "SCK"), ("11", "R705", "7", "MOSI"), ("10", "R706", "3", "MISO")]
    yo = P("10")[1]
    c = connector(s, "J202", xj, [(jp, P(up)[1], nm) for up, _, jp, nm in rows] + [("1", yo - 2.0, "+5V"), ("5", yo - 4.0, "GND"),
                                                                                  ("8", yo - 7.0, "OC")], "J202  Tesla shunt", side="left", w=2.8)
    for up, r, jp, nm in rows:
        pp = P(up)
        rr = s.two(r, "R", (pp[0] + 4.0, pp[1]), "right", pins=("1", "2"), side="above", length=2.0, text=L1(r), fix=True)
        s.wire([pp, (pp[0] + 4.0, pp[1])], PIN2NET[(r, "1")])
        s.wire([T(rr.end), c[jp]], PIN2NET[(r, "2")])
    p5 = c["1"]; s.wire([p5, (p5[0] - 1.6, p5[1])], "+5V"); s.tag((p5[0] - 1.6, p5[1]), "+5V", "left")
    to_gnd(s, c["5"], 0.0)
    po = c["8"]
    r7 = s.two("R707", "R", (po[0] - 2.4, po[1]), "left", pins=("1", "2"), side="above", length=2.0, text=L1("R707"), fix=True)
    s.wire([po, (po[0] - 2.4, po[1])], "SH_OC_5V")
    xn = T(r7.end)[0] - 1.4
    s.wire([T(r7.end), (xn - 5.0, po[1])], "SH_OC"); s.tag((xn - 5.0, po[1]), "SH_OC", "left", text="SH_OC (ESP32)")
    shunt_down(s, "R708", "R", (xn, po[1]), side="right", length=2.0, text=L1("R708"), fix=True)
    return s


def drop(s, x, y, net, dy=0.8):
    s.wire([(x, y), (x, round(y - dy, 4))], net)
    return (x, round(y - dy, 4))


def precharge():
    s = Sheet("f11_precharge", "Precharge needs both P-FETs on: one on a steady enable, one on a 10 kHz pump, so a stuck ESP32 pin cannot leave the 10 Ω resistor powered")
    XP, XR, XC = 23.0, 16.6, 10.0
    q1 = s.fet("Q901", (XP, 26.0), "p", anchor="source", rev=True, pins=("1", "2", "3"))
    q2 = s.fet("Q902", (XP, 16.4), "p", anchor="source", rev=True, pins=("1", "2", "3"))
    s.wire([(6.0, 28.0), (XP, 28.0), T(q1.source)], "+BATT"); s.tag((6.0, 28.0), "+BATT", "left")
    s.wire([T(q1.drain), T(q2.source)], "/9. PRECHARGE/PRE_MID")
    s.wire([(XP, 18.4), (XC, 18.4)], "/9. PRECHARGE/PRE_MID")
    stages = ((q1, 28.0, "R901", "C901", "R902", "Q903", "R903", "R904", "Net-(Q901-G)"),
              (q2, 18.4, "R905", "C902", "R906", "Q904", "R907", "R908", "Net-(Q902-G)"))
    bases = []
    for q, ytop, rpu, cpu, rdn, qn, rb, rbd, gnet in stages:
        g = T(q.gate); yg = g[1]
        s.wire([g, (XC, yg)], gnet)
        s.two(rpu, "R", (XR, ytop), "down", pins=("1", "2"), side="right", length=ytop - yg, text=f"{rpu}\n{val(rpu)}", fix=True)
        s.two(cpu, "C", (XC, ytop), "down", pins=("1", "2"), side="left", length=ytop - yg, text=f"{cpu}\n{val(cpu)}", fix=True)
        r = s.two(rdn, "R", (XR, yg), "down", pins=("1", "2"), side="right", length=3.0, text=f"{rdn}\n{val(rdn)}", fix=True)
        b = s.bjt(qn, T(r.end), anchor="collector", pins=("1", "2", "3"))
        to_gnd(s, T(b.emitter), 0.3)
        bp = T(b.base)
        s.wire([bp, (13.2, bp[1])], f"Net-({qn}-B)")
        r = s.two(rb, "R", (13.2, bp[1]), "left", pins=("2", "1"), side="above", length=2.0, text=f"{rb}\n{val(rb)}", fix=True)
        shunt_down(s, rbd, "R", drop(s, 13.2, bp[1], f"Net-({qn}-B)", 0.4 if qn == "Q903" else 0.8), side="right", length=1.6 if qn == "Q903" else 2.0, text=f"{rbd}\n{val(rbd)}", fix=True)
        bases.append(T(r.end))
    e1 = bases[0]
    s.wire([e1, (9.4, e1[1])], "PRE_EN1"); s.tag((9.4, e1[1]), "PRE_EN1", "left")
    # charge pump on the same row as Q904's base: pump in, AC-couple, rectify, smooth
    e2 = bases[1]; yk = e2[1]; xk = 10.4
    s.wire([e2, (xk, yk)], "Net-(D901-K)")
    shunt_down(s, "C904", "C", drop(s, 9.0, yk, "Net-(D901-K)"), side="right", length=1.6, text="C904\n100n", fix=True)
    shunt_down(s, "R910", "R", drop(s, 5.8, yk, "Net-(D901-K)"), side="right", length=1.6, text="R910\n100k", fix=True)
    xc = 2.6
    d2 = s.two("D901", "S", (xc, yk), "right", pins=(None, "2"), side="below", length=2.0, text="")
    s.wire([T(d2.end), (xk, yk)], "Net-(D901-K)")
    d1 = s.two("D901", "S", (xc, yk - 2.8), "up", pins=("1", "3"), side="left", length=2.0, text="D901\nBAT54S", fix=True)
    s.wire([T(d1.end), (xc, yk)], "Net-(D901-COM)")
    s.gnd(T(d1.start))
    c3 = s.two("C903", "C", (xc, yk), "left", pins=("2", "1"), side="above", length=1.6, text="C903\n10n", fix=True)
    s.wire([T(c3.end), (-0.4, yk)], "Net-(C903-Pad1)")
    r9 = s.two("R909", "R", (-0.4, yk), "left", pins=("2", "1"), side="above", length=2.0, text="R909\n1k", fix=True)
    s.wire([T(r9.end), (-3.0, yk)], "PRE_PUMP"); s.tag((-3.0, yk), "PRE_PUMP", "left")
    # output
    dd = T(q2.drain)
    r11 = s.two("R911", "R", dd, "down", pins=("1", "2"), side="right", length=2.6, text="R911\n10 Ω 5 W", fix=True)
    yl = T(r11.end)[1] - 1.4
    s.wire([T(r11.end), (XP, yl), (XP + 6.4, yl)], "LOAD_P"); s.tag((XP + 6.4, yl), "LOAD_P", "right", text="LOAD+")
    shunt_down(s, "D902", "TVS", drop(s, XP + 1.6, yl, "LOAD_P"), side="right", length=2.0, text="D902\nSMAJ15A", fix=True)
    s.wire([(XP, yl), (XP - 1.6, yl)], "LOAD_P"); s.tp("TP901", (XP - 1.6, yl), "left")
    return s


def charger():
    s = Sheet("f12_charger", "The charger relay closes only when the ESP32 and the BQ76952 both allow charging; a divider tells the ESP32 when the charger has AC power")
    MID = PIN2NET[("Q1001", "2")]
    c = connector(s, "J206", 3.0, [("5", 26.0, "AC sense"), ("1", 24.0, "coil +"), ("3", 22.0, "coil −")], "J206  charger relay")
    p1, p3, p5 = c["1"], c["3"], c["5"]
    s.wire([p1, (p1[0] + 1.2, p1[1])], "+BATT"); s.tag((p1[0] + 1.2, p1[1]), "+BATT", "right")
    XC, YX = 21.0, p3[1]
    q1 = s.fet("Q1001", (XC, 16.75), "n", anchor="drain", rev=True, pins=("1", "2", "3"))
    q2 = s.fet("Q1002", (XC, 7.75), "n", anchor="drain", rev=True, pins=("1", "2", "3"))
    s.wire([p3, (XC, YX), T(q1.drain)], "CHG_RLY_X")
    s.wire([T(q1.source), T(q2.drain)], MID)
    to_gnd(s, T(q2.source), 0.6)
    for q, en, rdn, rser, bufref, vnet, cref in ((q1, "CHG_RLY_EN", "R1001", "R1002", "U1001", "+5V", "C1001"),
                                                  (q2, "BQ_DCHG", "R1003", "R1004", "U1002", "BQ_REG2", "C1002")):
        g = T(q.gate); y = g[1]
        gn = PIN2NET[(q.__dict__.get("_ref", None) or ("Q1001" if q is q1 else "Q1002"), "1")]
        s.wire([g, (12.6, y)], gn)
        rs = s.two(rser, "R", (12.6, y), "left", pins=("2", "1"), side="above", text=L1(rser), fix=True)
        s.wire([T(rs.end), (10.6, y)], PIN2NET[(rser, "1")])
        b, vt, vb = buf(s, bufref, (10.6, y), vnet, vcc_up=3.6)
        ip = T(b.in1)
        s.wire([ip, (0.0, y)], en); s.tag((0.0, y), en, "left")
        shunt_down(s, rdn, "R", (2.4, y), side="right", length=2.0, text=f"{rdn}\n{val(rdn)}", fix=True)
        to_gnd(s, vb, 0.2)
        s.wire([vt, (vt[0] - 2.0, vt[1])], vnet); s.tag(vt, vnet, "up")
        shunt_down(s, cref, "C", (vt[0] - 2.0, vt[1]), side="left", length=1.2, text=L1(cref), fix=True)
    yd = (T(q1.source)[1] + T(q2.drain)[1]) / 2
    d = s.two("D1001", "D", (15.2, yd), "up", pins=("1", "3"), side="right", length=2.0, text="D1001\nBAS116", fix=True)
    s.wire([(XC, yd), T(d.start)], MID)
    s.wire([T(d.end), (15.2, T(q1.gate)[1])], PIN2NET[("Q1001", "1")])
    xs = 27.4
    s.wire([(XC, YX), (xs, YX)], "CHG_RLY_X")
    r5 = s.two("R1005", "R", (xs, YX), "down", pins=("1", "2"), side="right", length=2.0, text=L1("R1005"))
    q3 = s.fet("Q1003", (xs, 14.25), "n", anchor="gate", rev=True, pins=("1", "2", "3"))
    gq = T(q3.gate); kn = PIN2NET[("Q1003", "1")]
    s.wire([T(r5.end), gq], kn)
    s.wire([(xs, gq[1] + 0.6), (xs - 1.6, gq[1] + 0.6)], kn)
    dz = s.two("D1002", "Z", (xs - 1.6, gq[1] + 0.6 - 2.0), "up", pins=("2", "1"), side="left", length=2.0, text="D1002\n18 V", fix=True)
    s.gnd(T(dz.start))
    to_gnd(s, T(q3.source), 0.6)
    dd = T(q3.drain)
    s.wire([dd, (dd[0], dd[1] + 0.8), (dd[0] + 1.2, dd[1] + 0.8)], "SNS_RLY"); s.tag((dd[0] + 1.2, dd[1] + 0.8), "SNS_RLY", "right")
    # AC sense divider
    y = p5[1]; mid = PIN2NET[("R1006", "2")]
    s.wire([p5, (6.0, y)], "AC_SENSE")
    r6 = s.two("R1006", "R", (6.0, y), "right", pins=("1", "2"), side="above", length=2.0, text="R1006\n100k", fix=True)
    s.wire([T(r6.end), (10.6, y)], mid)
    r7 = s.two("R1007", "R", (10.6, y), "right", pins=("1", "2"), side="above", length=2.0, text="R1007\n100k", fix=True)
    s.wire([T(r7.end), (24.6, y)], "AC_SENSE_ADC"); s.tag((24.6, y), "AC_SENSE_ADC", "right")
    shunt_down(s, "R1008", "R", (14.6, y), side="right", length=1.6, text="R1008\n15k", fix=True)
    shunt_down(s, "C1003", "C", (19.4, y), side="right", length=1.6, text="C1003\n100n", fix=True)
    return s


def inverter():
    s = Sheet("f13_inverter", "The inverter remote is a latching relay: a pulse on INV_SET shorts CN301 to hold the inverter off, a pulse on INV_RESET lets it run, and a second contact reports which")
    y5 = 20.0
    s.wire([(0.0, y5), (11.0, y5)], "+5V"); s.tag((0.0, y5), "+5V", "left")
    ks = s.two("K1101", "L", drop(s, 3.0, y5, "+5V"), "down", pins=("1", "12"), side="left", length=2.6, text="K1101\nset coil", fix=True)
    kr = s.two("K1101", "L", drop(s, 11.0, y5, "+5V"), "down", pins=("6", "7"), side="right", length=2.6, text="K1101\nreset coil", fix=True)
    q1 = s.fet("Q1101", (3.0, 14.8), "n", anchor="drain", rev=True, pins=("1", "2", "3"), loc="right")
    q2 = s.fet("Q1102", (11.0, 14.8), "n", anchor="drain", pins=("1", "2", "3"), loc="left")
    s.wire([T(ks.end), T(q1.drain)], PIN2NET[("Q1101", "3")])
    s.wire([T(kr.end), T(q2.drain)], PIN2NET[("Q1102", "3")])
    to_gnd(s, T(q1.source), 0.5); to_gnd(s, T(q2.source), 0.5)
    g1, g2 = T(q1.gate), T(q2.gate)
    s.wire([g1, (g1[0] - 1.0, g1[1])], "INV_SET"); s.tag((g1[0] - 1.0, g1[1]), "INV_SET", "left")
    s.wire([g2, (g2[0] + 1.0, g2[1])], "INV_RESET"); s.tag((g2[0] + 1.0, g2[1]), "INV_RESET", "right")
    # contacts
    xk = 22.0
    c = connector(s, "J207", 27.0, [("1", 20.0, "A"), ("2", 15.6, "B")], "J207  inverter\nremote (CN301)", side="left", w=2.4)
    s.wire([c["1"], (xk, 20.0)], "INV_CN301_A")
    sw = s.two("K1101", "SW", (xk, 20.0), "down", pins=("4", "5"), side="left", length=2.4, text="K1101\n4–5", fix=True)
    s.wire([T(sw.end), (xk, 15.6), c["2"]], "INV_CN301_B")
    st = s.two("K1101", "SW", (xk, 9.6), "up", pins=("9", "8"), side="left", length=2.4, text="K1101\n8–9", fix=True)
    s.gnd(T(st.start))
    s.wire([T(st.end), (xk, 13.0), (xk + 2.0, 13.0)], "INV_STATE"); s.tag((xk + 2.0, 13.0), "INV_STATE", "right")
    return s


def led():
    s = Sheet("f14_led", "The LED strip gets 5 V through an eFuse limited to 2.6 A, which also reports its current to the ESP32; a buffer lifts the 3.3 V data to 5 V")
    u = s.ic("U1201", (10.0, 4.0), [("left", "IN", ("3", "4"), ("z", 9.0)), ("left", "EN/UVLO", "2", ("z", 5.0)), ("left", "dVdt", "1", ("z", 2.4)),
                                     ("right", "OUT", "5", ("z", 9.0)), ("right", "FLT", "6", ("z", 5.0)), ("right", "ILM", "7", ("z", 2.4)),
                                     ("bottom", "GND", ("8", "9"))],
             size=(8.0, 10.2), name="U1201  TPS259530", pinspacing=2.0, lblloc="top")
    P = lambda n: T(getattr(u, "p" + n))
    pin, pen, pdv = P("3"), P("2"), P("1")
    X0 = pin[0] - 9.4
    s.wire([pin, (X0, pin[1])], "+5V"); s.tag((X0, pin[1]), "+5V", "left")
    shunt_down(s, "C1202", "C", drop(s, X0 + 0.8, pin[1], "+5V", 0.5), side="right", length=1.4, text="C1202\n22µ", fix=True)
    shunt_down(s, "C1201", "C", drop(s, X0 + 5.2, pin[1], "+5V", 0.5), side="right", length=1.4, text="C1201\n100n", fix=True)
    s.wire([pen, (X0, pen[1])], "LED_EN"); s.tag((X0, pen[1]), "LED_EN", "left")
    s.wire([pdv, (pdv[0] - 2.0, pdv[1])], PIN2NET[("U1201", "1")])
    shunt_down(s, "C1203", "C", (pdv[0] - 2.0, pdv[1]), side="left", length=1.4, text="C1203\n47n", fix=True)
    to_gnd(s, P("8"), 0.5)
    po, pf, pil = P("5"), P("6"), P("7")
    XJ = po[0] + 15.0
    yd = pil[1] - 6.0
    c = connector(s, "J205", XJ, [("1", po[1], "+5V"), ("2", yd, "DATA"), (("3", "4"), yd - 2.0, "GND")], "J205  LED strip", side="left", w=2.6, name_side="bottom")
    s.wire([po, c["1"]], "LED_5V_SW")
    for i, (ref, kind, txt) in enumerate((("C1204", "C", "C1204\n22µ"), ("C1205", "C", "C1205\n100n"), ("D1201", "S", "D1201\nSS14"))):
        x = po[0] + 1.2 + 4.4 * i
        shunt_down(s, ref, kind, drop(s, x, po[1], "LED_5V_SW", 0.5), side="right", length=1.4, text=txt, fix=True)
    s.wire([pf, (pf[0] + 1.2, pf[1])], "LED_FLT"); s.tag((pf[0] + 1.2, pf[1]), "LED_FLT", "right")
    nil = PIN2NET[("U1201", "7")]
    s.wire([pil, (pil[0] + 2.8, pil[1])], nil)
    shunt_down(s, "R1201", "R", drop(s, pil[0] + 1.2, pil[1], nil, 0.6), side="right", length=1.8, text="R1201\n787Ω", fix=True)
    r5 = s.two("R1205", "R", (pil[0] + 2.8, pil[1]), "right", pins=("1", "2"), side="above", length=2.0, text="R1205 100k", fix=True)
    s.wire([T(r5.end), (pil[0] + 7.8, pil[1])], "LED_IMON"); s.tag((pil[0] + 7.8, pil[1]), "LED_IMON", "right")
    shunt_down(s, "C1206", "C", drop(s, pil[0] + 5.6, pil[1], "LED_IMON", 1.0), side="right", length=1.4, text="C1206\n10n", fix=True)
    # data level shifter, its supply wired from the switched rail
    xb = po[0] + 7.0
    b, vt, vb = buf(s, "U1202", (xb, yd), "LED_5V_SW", vcc_up=1.4)
    ip = T(b.in1)
    xv = XJ - 1.2
    s.wire([vt, (vt[0], vt[1] + 0.4), (xv, vt[1] + 0.4), (xv, po[1])], "LED_5V_SW")
    xd = pdv[0]
    s.wire([ip, (xd, yd)], "LED_DATA"); s.tag((xd, yd), "LED_DATA", "left")
    shunt_down(s, "R1203", "R", drop(s, ip[0] - 2.6, yd, "LED_DATA", 0.6), side="left", length=1.6, text="R1203\n100k", fix=True)
    to_gnd(s, vb, 0.2)
    r4 = s.two("R1204", "R", (xb + 2.4, yd), "right", pins=("1", "2"), side="above", length=2.0, text="R1204\n100Ω", fix=True)
    s.wire([(xb, yd), (xb + 2.4, yd)], PIN2NET[("R1204", "1")])
    s.wire([T(r4.end), c["2"]], "LED_DATA_5V")
    to_gnd(s, c["3"], 0.0)
    return s


def analog():
    s = Sheet("f15_analog", "The ESP32 reads three thermistors and an insulation monitor: the chassis is the midpoint of a B+ to pack− divider, so a leak to either side moves IMD_ADC")
    rows = ((16.0, "R1301", None, None, "BOARD_NTC_ADC", "C1301"),
            (9.6, "R1303", "FLEX_NTC4", "R1304", "FLEX_NTC4_ADC", "C1302"),
            (3.2, "R1305", "FLEX_NTC5", "R1306", "FLEX_NTC5_ADC", "C1303"))
    for y, rp, nn, rs, adc, cf in rows:
        s.wire([(0.0, y), (1.6, y)], "+3V3"); s.tag((0.0, y), "+3V3", "left")
        r = s.two(rp, "R", (1.6, y), "right", pins=("1", "2"), side="above", length=2.0, text=f"{rp}\n{val(rp)}", fix=True)
        xn = 6.0
        node = PIN2NET[(rp, "2")]
        s.wire([T(r.end), (xn, y)], node)
        if nn is None:
            shunt_down(s, "TH1301", "Rth", drop(s, xn, y, node, 0.6), side="right", length=2.0, text="TH1301\n10k NTC", fix=True)
            xa = xn
        else:
            s.wire([(xn, y), (xn, y - 1.4)], nn); s.tag((xn, y - 1.4), nn, "down")
            r2 = s.two(rs, "R", (xn, y), "right", pins=("1", "2"), side="above", length=2.0, text=f"{rs}\n{val(rs)}", fix=True)
            xa = T(r2.end)[0]
        s.wire([(xa, y), (14.4, y)], adc); s.tag((14.4, y), adc, "right")
        shunt_down(s, cf, "C", drop(s, 12.0, y, adc, 0.8), side="right", length=1.4, text=f"{cf}\n{val(cf)}", fix=True)
    # insulation monitor
    X = 33.0
    s.wire([(X, 20.4), (X, 19.8)], "+BATT"); s.tag((X, 20.4), "+BATT", "up")
    r9 = s.two("R1309", "R", (X, 19.8), "down", pins=("1", "2"), side="right", length=2.8, text="R1309 2.2M", fix=True)
    r10 = s.two("R1310", "R", T(r9.end), "down", pins=("1", "2"), side="right", length=2.8, text="R1310 2.2M", fix=True)
    yc = T(r10.end)[1] - 0.6
    s.wire([T(r10.end), (X, yc), (X - 4.6, yc)], "CHASSIS")
    hp = (X - 4.6, yc)
    s.add(elm.Dot(open=True, radius=0.35).at(hp).linewidth(1.4)); s.rec("H201", "1", hp)
    s.plabels.append(("H201\nchassis screw", [(hp[0] - 0.55, hp[1], "right", "center")]))
    sg = s.two("SG1301", "SG", drop(s, X - 2.4, yc, "CHASSIS", 1.2), "down", pins=("1", "2"), side="left", length=2.6, text="SG1301\nspark gap", fix=True)
    s.gnd(T(sg.end))
    gx, gy0, gy1 = T(sg.start)[0], T(sg.start)[1], T(sg.end)[1]
    gm = (gy0 + gy1) / 2
    s.add(elm.Line().at((gx, gy0)).to((gx, gm + 0.5)).color(PART))
    s.add(elm.Arrow(headwidth=0.5, headlength=0.5).at((gx, gm + 0.5)).to((gx, gm + 0.12)).color(PART))
    s.add(elm.Line().at((gx, gy1)).to((gx, gm - 0.5)).color(PART))
    s.add(elm.Arrow(headwidth=0.5, headlength=0.5).at((gx, gm - 0.5)).to((gx, gm - 0.12)).color(PART))
    r11 = s.two("R1311", "R", (X, yc), "down", pins=("1", "2"), side="right", length=2.8, text="R1311 1.8M", fix=True)
    ya = T(r11.end)[1] - 0.6
    s.wire([T(r11.end), (X, ya), (X + 6.6, ya)], "IMD_ADC"); s.tag((X + 6.6, ya), "IMD_ADC", "right")
    shunt_down(s, "R1312", "R", drop(s, X, ya, "IMD_ADC", 0.8), side="right", length=2.0, text="R1312\n200k", fix=True)
    shunt_down(s, "C1305", "C", drop(s, X + 4.4, ya, "IMD_ADC", 0.8), side="right", length=1.4, text="C1305\n100n", fix=True)
    return s


FIGS = {"f01_taps": power_taps, "f02_buck": power_buck, "f03_3v3": power_3v3, "f04_cells": cells, "f05_bq_supply": bq_supply, "f06_bq_io": bq_io, "f07_contactor": contactor, "f08_mcu": mcu, "f09_usb": usb, "f10_shunt": shunt, "f11_precharge": precharge, "f12_charger": charger, "f13_inverter": inverter, "f14_led": led, "f15_analog": analog}

if __name__ == "__main__":
    keys = sys.argv[1:] or list(FIGS)
    for k in keys:
        cdraw.WIDTH = 6.0
        s = FIGS[k]()
        p = s.finish(OUT)
        if s.H > 4.6:                                   # md2pdf would shrink it: redraw as a tall figure, 5.2 in wide
            SHEETS.remove(s); plt.close(s.fig)
            cdraw.WIDTH = 5.2
            s = FIGS[k]()
            p = s.finish(OUT)
            if s.H > 8.6: print("   TOO TALL", s.H)
        print(p, f"{s.width:.1f} x {s.H:.2f} in")
        for w in text_overlaps(s): print("  ", w)
    errs = check(SHEETS)
    drawn = set().union(*[s.parts for s in SHEETS])
    errs = [e for e in errs if not e.startswith("not drawn") or e.split()[2].split(".")[0] in drawn]
    print("NETLIST CHECK:", "PASS" if not errs else f"{len(errs)} errors")
    for e in errs[:40]: print("  ", e)
