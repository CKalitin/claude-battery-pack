import pcbnew,sys,json,subprocess,shutil
V=lambda x,y:pcbnew.VECTOR2I(pcbnew.FromMM(205+x),pcbnew.FromMM(100+y))
T=[('Net-(J203-Pin_2)','+BATT',.8),('Net-(J203-Pin_2)','/LOAD_P',.8),('Net-(J203-Pin_2)','/CHASSIS',.8),('Net-(J203-Pin_2)','/GV14_X2',.8),('Net-(J203-Pin_4)','Net-(J203-Pin_2)',.8),('Net-(J203-Pin_2)','/LED_DATA_5V',.5),('Net-(J203-Pin_4)','/LED_DATA_5V',.5),('/GV14_X2','GND',1.1),('/GV14_X2','+5V',.9),('/GV14_X2','/BQ_REG2',.9),('/GV14_X2','/LED_5V_SW',.9),('/GV14_X2','Net-(Q902-D)',.9),('/GV14_X2','/9. PRECHARGE/PRE_MID',.9),('/GV14_X2','Net-(J203-Pin_4)',.9),('/LOAD_P','/BQ_REG2',.9),('Net-(Q902-D)','+BATT',.9),('/GV14_X2','/PRE_PUMP',.9)]
b=pcbnew.LoadBoard('bms.kicad_pcb');pl=[]
for k,(n,o,g) in enumerate(T):
    y=-70+k*3.2;x=-100
    for z,net in enumerate((n,o)):
        t=pcbnew.PCB_TRACK(b);yy=y+z*(g+.25);t.SetStart(V(x,yy));t.SetEnd(V(x+2,yy));t.SetWidth(pcbnew.FromMM(.25));t.SetLayer(0)
        q=b.FindNet(net)
        if q is None: print('no net',net);continue
        t.SetNet(q);b.Add(t)
pcbnew.SaveBoard('bms.kicad_pcb',b)
b=pcbnew.LoadBoard('bms.kicad_pcb')
for n,x,y in(('/LOAD_P',86.1,27.5),('/LED_DATA_5V',102.5,27.5),('GND',102.5,16.0),('+BATT',86.1,16.0)):
    t=pcbnew.PCB_TRACK(b);t.SetStart(V(x-1.5,y));t.SetEnd(V(x+1.5,y));t.SetWidth(pcbnew.FromMM(.25));t.SetLayer(0);t.SetNet(b.FindNet(n));b.Add(t)
pcbnew.SaveBoard('bms.kicad_pcb',b)
