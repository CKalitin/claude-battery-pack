import os,sys
G=os.path.expanduser('~/agents/pcb/lanes/pcb/bms/hw/gen'); sys.path.insert(0,G)
import pcbnew, pcb_build as B, placement as PL, floor as FL
MM=pcbnew.FromMM; p=sys.argv[1]; b=pcbnew.LoadBoard(p)
comps,pinnet=B.export_netlist()
for n in sorted(set(pinnet.values())):
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n))
rip=set()
def setnets(f,ref):
    for q in f.Pads():
        n=pinnet.get((ref,q.GetNumber())) if q.GetNumber() else None
        if n and q.GetNetname()!=n: rip.add(q.GetNetname()); rip.add(n); q.SetNet(b.FindNet(n))
for ref,c in sorted(comps.items()):
    if not c['footprint']: continue
    f=b.FindFootprintByReference(ref)
    if f is None:
        f=B.load_fp(c['footprint']); f.SetReference(ref); f.SetValue(c['value'])
        for k,v in c['fields'].items():
            if k not in('Footprint','Reference','Value'): f.SetField(k,v)
        f.SetPath(pcbnew.KIID_PATH(c['sheet_tstamps'].rstrip('/')+'/'+c['tstamp']))
        f.Value().SetLayer(pcbnew.F_Fab); B.hide_fields(f); b.Add(f); x,y,a=FL.P[ref]
        f.SetOrientationDegrees(a); f.SetPosition(pcbnew.VECTOR2I(MM(100+x),MM(100+y))); setnets(f,ref); print('added',ref); continue
    setnets(f,ref)
    if f.GetValue()!=c['value']:
        print('value',ref,f.GetValue(),'->',c['value']); f.SetValue(c['value'])
        for k,v in c['fields'].items():
            if k not in('Footprint','Reference','Value'): f.SetField(k,v)
        B.hide_fields(f)
MOVE=set('R807 C415 C414 R1309'.split())
for r in MOVE:
    f=b.FindFootprintByReference(r); x,y,a=FL.P[r]
    for q in f.Pads(): rip.add(q.GetNetname())
    f.SetOrientationDegrees(a); f.SetPosition(pcbnew.VECTOR2I(MM(100+x),MM(100+y)))
rip|={'/BQ_REG1','/GV14_EN','/BQ_REG2','/BQ_SCLK','/BQ_RST_SHUT','Net-(U301-SW)','Net-(U401-PACK)','/BOARD_NTC_ADC','Net-(R1309-Pad2)','/BUTTON','/CHG_RLY_EN'}
rip-={'GND','+5V','+3V3','+BATT',''}
print('rip',sorted(rip))
for t in list(b.GetTracks()):
    n=t.GetNetname()
    if n in rip and (not t.IsLocked() or n in('/GV14_EN',)): b.Delete(t)
    elif n=='/BQ_RST_SHUT' : b.Delete(t)                                  # its bus lane too (m5)
    elif n=='/GV14_X2' and t.GetClass()!='PCB_VIA' and t.GetWidth()<MM(1): b.Delete(t)   # L1 loop
    elif n=='/LED_DATA' or n=='/PRE_PUMP': b.Delete(t)
T=lambda v:v/1e6-100
for t in list(b.GetTracks()):
    n=t.GetNetname(); x,y=T(t.GetStart().x),T(t.GetStart().y); x2,y2=T(t.GetEnd().x),T(t.GetEnd().y)
    if n=='+BATT' and not t.IsLocked() and max(x,x2)<32 and max(y,y2)>11.5: b.Delete(t)              # m3 old R1309 feed
    elif n=='+BATT' and t.IsLocked() and 30<x<33.5 and 39<y<40.5: b.Delete(t)
    elif n=='+5V' and not t.IsLocked() and 39<x<43.2 and 25.9<y<38: b.Delete(t)                        # L4 +5V beside REG2
for z in list(b.Zones()):
    if z.GetIsRuleArea(): b.Delete(z)
PL.HOLES=FL.HOLES; B.keepouts(b,PL)
for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetNetname()=='GND' and z.GetLayer() in (pcbnew.F_Cu,pcbnew.B_Cu):
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(MM(.3)); z.SetThermalReliefSpokeWidth(MM(.5))
FULL={'Q802','U301','U501','U1201','D301','D902','U303','SG1301','Q801'}
for f in b.GetFootprints():
    for q in f.Pads():
        if (f.GetReference() in FULL or (f.GetReference(),q.GetNumber())==('J202','5')) and q.GetNetname()=='GND': q.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        elif q.GetAttribute()==pcbnew.PAD_ATTRIB_PTH and q.GetNetname()=='GND' and f.GetReference()!='U501': q.SetLocalThermalSpokeWidthOverride(MM(1.0))
pcbnew.SaveBoard(p,b)
