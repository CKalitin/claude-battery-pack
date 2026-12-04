#!/usr/bin/env python3
"""Rev C1 (PCB-23): U301 LMR604305 (WQFN-HR) -> TPS62933DRLR (SOT-583, hand-solderable pads).
Swaps the footprint in place, adds R303 (FB bottom) and C307 (SS), re-nets R302 (now FB top),
removes the old U301 local copper and draws the new local copper. Only the buck area changes.
Runs on the rev C board (git show c21c5779~1:lanes/pcb/bms/hw/bms.kicad_pcb), not on its own output.
Usage: python3 pcb23_buck.py ../../bms.kicad_pcb"""
import os, sys
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, G)
import pcbnew, pcb_build as B
MM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
p = sys.argv[1]; b = pcbnew.LoadBoard(p)
comps, pinnet = B.export_netlist()
for n in sorted(set(pinnet.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b, n))
NET = lambda n: b.FindNet(n)
T = lambda v: v / 1e6

# ---- 1. remove old U301-local copper ---------------------------------------------------------
OLD = {'Net-(U301-SW)', 'Net-(U301-BOOT)', 'Net-(U301-RT)', 'Net-(U301-EN)'}
def near(t, pts, tol=0.02):
    s, e = t.GetStart(), t.GetEnd()
    return any(abs(T(q.x) - x) < tol and abs(T(q.y) - y) < tol for q in (s, e) for x, y in pts)
KILL_PTS = {  # endpoints of old buck-local copper on shared nets (listed from the rev C board)
    '+BATT': [(238.88, 146.57), (238.23, 145.75), (237.0, 146.72), (236.25, 146.03), (235.82, 146.72)],
    'GND': [(239.5, 143.38), (237.0, 148.28), (241.45, 147.3), (242.5, 147.5), (243.3, 147.4), (243.62, 145.9), (243.62, 144.98), (240.47, 146.97), (238.8, 147.5)],
    '+5V': [(240.48, 148.03), (241.53, 148.03), (243.2, 149.7)],
}
dead = 0
for t in list(b.GetTracks()):
    n = t.GetNetname()
    if n in OLD or (n in KILL_PTS and near(t, KILL_PTS[n])):
        b.Delete(t); dead += 1
print('deleted', dead)

# ---- 2. footprints ------------------------------------------------------------------------------
old = b.FindFootprintByReference('U301')
path = old.GetPath()
b.Delete(old)
def newfp(ref, x, y, a):
    c = comps[ref]
    f = B.load_fp(c['footprint']); f.SetReference(ref); f.SetValue(c['value'])
    for k, v in c['fields'].items():
        if k not in ('Footprint', 'Reference', 'Value'): f.SetField(k, v)
    f.SetPath(pcbnew.KIID_PATH(c['sheet_tstamps'].rstrip('/') + '/' + c['tstamp']))
    f.Value().SetLayer(pcbnew.F_Fab); B.hide_fields(f)
    b.Add(f); f.SetOrientationDegrees(a); f.SetPosition(V(x, y))
    return f
CX, CY = 239.3, 146.8
u = newfp('U301', CX, CY, 0)
r303 = newfp('R303', 242.0, 144.6, 0)
c307 = newfp('C307', 243.35, 146.93, -90)
mv = {'R302': (242.0, 143.0, 180), 'C304': (241.75, 148.2, -90), 'C301': (236.6, 147.5, -90), 'R301': (239.5, 143.9, 90)}
for r, (x, y, a) in mv.items():
    f = b.FindFootprintByReference(r); f.SetOrientationDegrees(a); f.SetPosition(V(x, y))
for f in b.GetFootprints():
    r = f.GetReference()
    for q in f.Pads():
        n = pinnet.get((r, q.GetNumber()))
        if n and q.GetNetname() != n: q.SetNet(NET(n))
    if r in comps and f.GetValue() != comps[r]['value']:
        print('value', r, f.GetValue(), '->', comps[r]['value']); f.SetValue(comps[r]['value'])
        for k, v in comps[r]['fields'].items():
            if k not in ('Footprint', 'Reference', 'Value'): f.SetField(k, v)
        B.hide_fields(f)
for q in u.Pads():
    if q.GetNetname() == 'GND': q.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
def pad(ref, num):
    f = b.FindFootprintByReference(ref)
    q = [q for q in f.Pads() if q.GetNumber() == num][0]
    return T(q.GetPosition().x), T(q.GetPosition().y)
for k in '12345678': print('U301', k, pad('U301', k), pinnet[('U301', k)])

# ---- 3. new copper ---------------------------------------------------------------------------------
def trk(net, pts, w, layer=pcbnew.F_Cu):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetWidth(MM(w))
        t.SetLayer(layer); t.SetNet(NET(net)); b.Add(t)
def via(net, x, y, d=0.6, drill=0.3):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(MM(d)); v.SetDrill(MM(drill))
    v.SetNet(NET(net)); b.Add(v)
L = CX - 0.89; R = CX + 0.89          # pad centres; pads 0.97 long, outer ends at +-1.375
LO, RO = CX - 1.375, CX + 1.375
y1, y2, y3, y4 = CY - 0.75, CY - 0.25, CY + 0.25, CY + 0.75
c301p, c301g = pad('C301', '1'), pad('C301', '2')
# input loop: VIN pin 3 -> C301 +, GND pin 4 -> C301 GND, C301 -> C302 (+BATT via kept at 235.82,146.72)
trk('+BATT', [(L, y3), (c301p[0], y3)], 0.28)
# C301 moved 0.4 mm left for the EN escape: the two +BATT vias at 235.82/236.25 would sit in its pad,
# so they go; C301 + joins C302 + directly and one new via sits clear of both pads
trk('+BATT', [c301p, (235.9, 146.03), (234.4, 146.03)], 0.5)
via('+BATT', 235.75, 145.2)
trk('+BATT', [(235.9, 146.03), (235.75, 145.2)], 0.4)
trk('GND', [(L, y4), (237.6, y4), c301g], 0.28)
trk('GND', [c301g, (234.4, 148.97)], 0.6)
trk('GND', [c301g, (237.0, 149.19)], 0.4)                       # existing GND via
# review M1 (pcb23-c1-buck-review.md): no exposed pad, heat leaves through the pins -> GND via ring at pin 4,
# a via in the pin-1 island, a second +BATT via at C301
via('GND', 238.65, 148.85)
trk('GND', [(L, y4), (L, y4 + 0.5), (238.65, 148.85)], 0.28)
via('GND', 239.2, 148.2)
trk('GND', [(CX - 0.5, y4), (239.2, 148.2)], 0.28)
via('GND', 237.85, 148.95)
trk('GND', [(237.6, y4), (237.85, 148.95)], 0.28)
via('GND', 238.6, 145.45)
trk('GND', [(L, y1), (238.6, 145.45)], 0.28)
via('+BATT', 236.5, 145.5)
trk('+BATT', [c301p, (236.5, 145.5)], 0.4)
# RT pin 1 -> GND pin 4 under the body (centre gap 0.81 mm); 0.3 wide for heat (0.255 mm to the signal pads)
trk('GND', [(L, y1), (CX, y1), (CX, y4), (L, y4)], 0.3)
# R301 GND pad -> existing GND via
trk('GND', [pad('R301', '2'), (238.32, 143.38)], 0.4)
# EN pin 2: out the left end, up between C301 and the IC, to R301 / R307
r301e, r307e = pad('R301', '1'), pad('R307', '2')
trk('Net-(U301-EN)', [(L, y2), (237.55, y2), (237.55, 145.3), (237.85, r301e[1]), r301e], 0.2)
trk('Net-(U301-EN)', [(237.55, 145.3), (237.55, 144.35), r307e], 0.2)
# SW pin 5 -> C304 SW pad and down into the L301 SW pour
c304b, c304s = pad('C304', '1'), pad('C304', '2')
trk('Net-(U301-SW)', [(R, y4), (R, 148.0)], 0.28)
trk('Net-(U301-SW)', [(R, 148.0), (R, c304s[1]), c304s], 0.8)
trk('Net-(U301-SW)', [(R, c304s[1]), (239.0, c304s[1] + 1.19), (238.43, c304s[1] + 1.19)], 0.8)
# BST pin 6 -> C304 BST pad
trk('Net-(U301-BST)', [(R, y3), (241.1, y3), c304b], 0.28)
# SS pin 7 -> C307 (over C304's courtyard)
c307s, c307g = pad('C307', '1'), pad('C307', '2')
print('C307', c307s, c307g, 'C304', c304b, c304s)
trk('Net-(U301-SS)', [(R, y2), (241.1, y2), (241.55, c307s[1]), c307s], 0.2)
via('GND', c307g[0], c307g[1] + 0.95)
trk('GND', [c307g, (c307g[0], c307g[1] + 0.95)], 0.4)
# FB pin 8 -> divider R303 (to GND) / R302 (to +5V)
r303f, r303g = pad('R303', '1'), pad('R303', '2')
r302v, r302f = pad('R302', '1'), pad('R302', '2')
print('R303', r303f, r303g, 'R302', r302v, r302f)
trk('Net-(U301-FB)', [(R, y1), (RO, y1), (r303f[0], y1 - 0.55), r303f, r302f], 0.2)
via('GND', r303g[0] + 0.9, r303g[1])
trk('GND', [r303g, (r303g[0] + 0.9, r303g[1])], 0.4)
trk('+5V', [r302v, (244.6, r302v[1]), (245.2, r302v[1] + 0.6), (245.2, 146.9)], 0.25)   # +5V via at 245.2,146.9
pcbnew.SaveBoard(p, b)
print('saved')

# ---- 4. silkscreen references (every designator visible beside its part) -------------------------
b = pcbnew.LoadBoard(p)
REFS = {'U301': (238.9, 149.75, 0), 'R303': (244.55, 144.45, 90), 'R302': (243.65, 141.95, 0),
        'C304': (242.95, 150.05, 0), 'C301': (236.7, 145.1, 0), 'C307': (244.55, 147.75, 90)}
for r, (x, y, a) in REFS.items():
    t = b.FindFootprintByReference(r).Reference()
    t.SetTextSize(V(0.8, 0.8)); t.SetTextThickness(MM(0.15))
    t.SetPosition(V(x, y)); t.SetTextAngleDegrees(a)
for d in b.GetDrawings():                 # board identity
    if d.GetClass() == 'PCB_TEXT' and d.GetText() == 'BMS  rev C  2026-12':
        d.SetText('BMS  rev C1  2026-12')
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(p, b)
print('silk placed')
