"""A pretend pack for dashboard/index.html: /api/live, the binary /api/history and the control calls, in the formats of web/api.md.
Its currents are made up, second by second, and packed into rows the way the firmware does (two levels, never a mean of a switching load).
By hand: python3 dash_server.py [scenario] [port], then open http://127.0.0.1:8099/ . Scenarios: normal, charging, gaps, sensors, partial, half, fresh, nohist, open, last, noclock, stopped.
The website password of this pretend pack is the test-only text below; it is no real pack's."""
import json, math, os, re, secrets, struct, sys, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE=os.path.dirname(os.path.abspath(__file__)); PAGE=os.environ.get("DASH_PAGE") or os.path.join(HERE,"../dashboard/index.html"); PW="test-only-password-1"; NO=-32768; UP0=7200; DAY=86400
ADVICE="Before switching on, unplug the DC load and check the 50 A inverter fuse"   # as core/pc_live.c
def _txt(k): return re.search(r'#define '+k+r' "([^"]+)"',open(os.path.join(HERE,"../../fw/core/pack_core.h")).read()).group(1)
HOURS=_txt("PC_TXT_HOURS"); LOCK={"on":True,"saved":True,"text":_txt("PC_TXT_LOCK"),"count":1,"max_ma":19800,"last":{"ma":19800,"age_ms":0,"load_mv":13400,"relay_before":True,"relay_after":True,"by":"switched off (button, website or idle time)"},"measured_uohm":None}
WELD="output still at pack voltage 15 min after opening: welded contactor or another source on the output; check before touching the output"   # as core/pc_live.c
OFFS=(0.0,-1.5,2.0,0.5); RES=(0.95,1.0,1.02,0.98)   # mV and mΩ of the four pairs
def amps(t,scn):   # t: seconds after the start of the pretend day; history is 0 to 86400
    h=t/3600
    if scn in("open","last"): return 0.0
    if scn=="charging" and h>=22.5: return -24.0
    if h<7: return 5.0 if t%1800<600 else 0.4                      # a fridge
    if h<9: return 31.0 if t%11<4 else 2.0                         # switches many times a minute
    if 9.5<=h<9.6: return 82.0
    if 11<=h<13.5: return -25.0                                    # charging
    if 15<=h<17: return 22.0
    if h>=23.2: return 26.0 if t%95<50 else 1.2                    # about one switch a minute, up to now
    return 0.4
class Pack:
    def __init__(p,scn="normal"): p.set(scn)
    def set(p,scn="normal",state=None,fault=None,ctl=True,why=None):
        with p.lock:
            p.scn=scn; p.t0=time.time(); p.I=[]; p.C=[]; p.soc=58.0; p.state=state or ("READY" if scn in("open","last") else "CHARGING" if scn=="charging" else "CLOSED")
            p.fault=fault; p.st=None; p.ctl=ctl; p.weld=False; p.why=why; p.code=None; p.log=[]; p.drop=False; p.dead=False; p.evil=None; p.freeze=None; p.live_extra={}; p.step=40; p.locked=p.wait=False; p.lockx={}; p.last={"code":"E_DROP","text":ADVICE} if scn=="last" else None; p.boot=3; p.born=(20,DAY) if scn=="fresh" else None; p.sim()
    def now(p): return DAY+time.time()-p.t0            # on the pretend day's clock
    def up(p): return UP0+p.now() if not p.born else p.born[0]+p.now()-p.born[1]
    def restart(p,up=5,state="READY",same=False): p.boot+=not same; p.born=(up,p.now()); p.state=state; p.code=None   # uptime and the history in memory start again; a one-time code is gone. same: the boot number repeats (fw/spec/history.md)
    lock=threading.RLock()                             # one for good: a request that is still running never sees half of a new scenario
    def sim(p):
        with p.lock:
            for t in range(len(p.I),int(p.now())+1):
                i=amps(t,p.scn); p.soc=min(100,max(0,p.soc-i/210/36)); p.I.append(i); p.C.append(p.soc)
    def mv(p,i,soc): return [round(3290+soc*.35+o-i*r) for o,r in zip(OFFS,RES)]
    def gone(p,t): return p.scn=="gaps" and (3*3600<=t<4.2*3600 or 23.6*3600<=t<23.75*3600)
    def row(p,a,n,full):
        s=p.I[a:a+n]; lo,hi=min(s),max(s)
        if p.gone(a): return [NO]*(20 if full else 14)
        two=hi-lo>2; m=(lo+hi)/2; H=[v for v in s if two and v>m]; L=[v for v in s if not(two and v>m)]; il=sum(L)/len(L); ih=sum(H)/len(H) if H else il
        sw=sum((x>m)!=(y>m) for x,y in zip(s,s[1:])) if two else 0; soc=p.C[a]; r=[round(lo*10),round(hi*10),round(il*10),round(ih*10),round(len(H)/len(s)*10000),sw]+p.mv(il,soc)+p.mv(ih,soc)
        if p.scn=="sensors": r[7]=r[11]=NO                         # one sense wire is off: no voltage of pair 2, so none of the pack
        if p.scn=="partial" and full and 3*3600<=a<5*3600: r[7]=r[11]=NO   # two hours without a voltage
        if full: r+=[round(soc*10) if p.scn!="sensors" else NO]+[NO if p.scn=="sensors" and k in(1,3) else round(10*(21+3*a/DAY+.4*k)) for k in range(5)]
        return r
    def rows(p,s):
      with p.lock:
        p.sim(); full=s>600; n=60 if full else 1; k1=len(p.I)//n; first=0 if not p.born else math.ceil(p.born[1]/n); k0=min(k1,max(first,k1-min(1440 if full else 600,s//n)))
        return round(UP0+k0*n if not p.born else p.born[0]+k0*n-p.born[1]),[p.row(k*n,n,full) for k in range(k0,k1)],n
    def history(p,q):
        s=int(q.get("s",600)); un=int(q.get("now",0))
        if "days" in q: return struct.pack("<4sIIIIHH",b"PCD1",600,int(p.scn=="stopped"),int(p.up()),un,48,p.boot)+b"".join(p.records(un))
        up0,R,n=p.rows(s); w=20 if n==60 else 14; return struct.pack("<4sIIIIHH",b"PCH1",n,up0,int(p.up()),un,w*2,p.boot)+b"".join(struct.pack(f"<{w}h",*r) for r in R)
    def records(p,un):
        out=[]; un=un or int(time.time())
        if p.scn=="fresh": return out
        up=int(p.up())
        for k in range(14*144+1):   # the last one is still being written
            age=(14*144-k)*600+240; u=un-age; bt=p.boot if up>=age else p.boot-1; first=up-age if up>=age else k*600; cov=600 if k<14*144 else 239; full=cov; h=(u%DAY)/3600; d=k//144
            if d in(3,4) or (d==8 and h<9 and p.scn!="partial"): continue               # the pack was off
            run=17<=h<21; chg=7<=h<9+(d%3); sw=14 if run or h<6 else 0; hi=(12+(d*7)%23) if run else 5.0; lo=1.5; share=.5 if sw else 0; i=lo+(hi-lo)*share if sw else .4; pk=int(hi*13.2 if sw else 40)
            if run and k%31==0: pk=700+d*20
            o=0 if chg else i*13.2/6; inn=25*13.4/6*.9 if chg else 0; bins=[0]*10
            if sw:
                b=min(10,int(hi*13.2/50));  
                if b: bins[b-1]=230
            q,s0=(65535 if chg else pk),round(10*(55+25*((h-13)/24))); o*=full/600; inn*=full/600
            if p.scn in("partial","half"):   # current or voltage missing for part of the time: the energy is only what was measured
                if d in(8,9) and p.scn=="partial": o=inn=0; q=0; sw=0; bins=[0]*10        # two days with truly no load, so one is a whole date
                if p.scn=="partial" and k==7*144+20: cov=300; o=(o or 5.5)/2; inn/=2       # 5 of 10 min, never without a load: at some times of day two planted faults went unseen
                if p.scn=="partial" and k==7*144+40: cov=0                                # a whole record
                if p.scn=="partial" and d==7 and k%144==60: cov=598                       # 2 s: complete
                if p.scn=="partial" and d==10 and k%144<72: cov=0                         # half a day
                if p.scn=="partial" and d in(11,12): cov=0                                # two days, so one is a whole date
                if p.scn=="half": cov//=2; o/=2; inn/=2                                   # every record half measured
                if not cov: o=inn=0; q=65535; s0=65535; sw=0; bins=[0]*10
            v=lambda a:round(13200-3.95*a)
            out.append(struct.pack("<IIHHHHHHHhhhHHHH10BH",first,0 if p.scn=="noclock" and k%3 else u,bt,cov,round(o*50),round(inn*50),q,120,s0,round(10*(20+h/8)),round(lo*10) if sw else NO,round(hi*10) if sw else NO,v(lo) if sw else 65535,v(hi) if sw else 65535,round(share*10000),sw,*bins,0))
        return out
    def live(p):
        p.sim(); t=p.now(); f=p.fault; cl=p.state in("CLOSED","CHARGING"); i=p.I[-1] if cl else 0.0; c=[round(v/1000,3) for v in p.mv(i,p.soc)]; soc=p.soc/100; miss=p.scn=="sensors"
        if miss: c[1]=None
        ctl={"close":p.state=="READY" and not f and not p.why,"open":p.state in("PRECHARGE","CLOSING","CLOSED","CHARGING"),"clear":bool(f) and "E_X2" not in(f,p.st),"unlock":(p.locked or p.lockx.get("measure",False)) and p.state=="READY","step":p.state=="READY" and not f,"again":p.wait and not f,"why":p.why} if p.ctl else None
        d={"t":p.freeze or round(p.up(),3),"state":"FAULT" if f else p.state,"fault":{"code":f,"id":None,"since":p.up()-90,"latched":True,"text":p.evil or "over 300 A for 30 s"} if f else None,"soc":None if miss else round(soc,3),"soc_known":not miss,"v":None if miss else round(sum(c),3),"i":round(i,1),"cells":c,"balancing":[False,False,True,False],
          "temps":{"cell":[24.0,None if miss else 24.4,24.8,None if miss else 25.2,25.6],"board":None if miss else 31.2,"box_air":None if miss else 26.3},"contactor":cl,"output_live":cl or p.weld or bool({f,p.st}&{"E_WELD","E_X2"}),"load_v":None if miss else round(sum(c),3) if cl or p.weld else .2,"charger_relay":i<0,"ac":i<0,"inverter":None if miss else i>10,"cell_low_mv":2900,"limit_a":157,"group_res_uohm":None if miss else [950,1000,1020,980],"group_odd":None,"energy":None if miss else {"in_wh":42100,"out_wh":39800,"in_ah":3200,"out_ah":3010,"cycles":14.3},"cal":{"mask":0,"rejected":False,"load_cal":False},"imd":{"calibrated":False},
          "runtime_s":soc*210/i*3600 if i>0 and not miss else None,"full_s":(1-soc)*210/-i*3600 if i<0 else None,"faults":{"core":f,"selftest":p.st},"auto_off_s":None,"auto_off_warn":False,"selftest":{"state":"pass","first":None},"warnings":[WELD] if p.weld else [],"control":ctl}
        d["last_fault"]=p.last if not f and not p.st else None
        S=[40,80,120,150,175]; d.update({"step_a":p.step,"step_next_a":next((x for x in S if x>p.step),None),"limit_a":p.step,"limit_why":"step","no_close":None,"sum_gap":{"mv":310,"ago_s":3600,"limit_mv":600} if cl else None,"charge_time":{"s":28800 if p.wait else 11520,"max_s":28800,"wait":HOURS if p.wait else None},"lock":dict(LOCK) if p.locked else {**LOCK,"on":False,"text":None,"count":0,**p.lockx} if p.lockx else None})
        d.update(p.live_extra); return d
def handler(p):
    class H(BaseHTTPRequestHandler):
        def log_message(s,*a): pass
        def out(s,c,b,t="application/json"):
            b=b if isinstance(b,bytes) else b.encode()
            try: s.send_response(c); s.send_header("Content-Type",t); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
            except (BrokenPipeError,ConnectionResetError): pass
        def do_GET(s):
            u=urllib.parse.urlparse(s.path); q=dict(urllib.parse.parse_qsl(u.query)); p.log.append(("GET",s.path,None,None))
            if u.path=="/": return s.out(200,open(PAGE,"rb").read(),"text/html; charset=utf-8")
            if p.dead: s.close_connection=True; s.connection.close(); return
            if u.path=="/api/live": return s.out(200,json.dumps(p.live()))
            if u.path=="/api/history": return s.out(503,'{"error":"no history in this build"}') if p.scn=="nohist" else s.out(200,p.history(q),"application/octet-stream")
            s.out(404,"{}")
        def do_POST(s):
            b=s.rfile.read(int(s.headers["Content-Length"])); ota=s.path=="/api/ota"; q={"bytes":len(b)} if ota else dict(urllib.parse.parse_qsl(b.decode())); p.log.append(("POST",s.path,s.headers.get("X-BMS-Token"),q))
            if p.drop: s.close_connection=True; s.connection.close(); return
            no=lambda c,t: s.out(c,json.dumps({"ok":False,"refused":t}))
            if s.headers.get("X-BMS-Token")!=PW: return no(401,"password missing, wrong or locked out (5 wrong: 60 s)")
            if ota: return s.out(200,'{"ok":true}') if p.state=="READY" else no(409,"contactor closed")
            if s.path.endswith("arm"):
                if p.evil: return no(409,p.evil)
                if q["cmd"]!="open" and q["seen"]!=(f"{p.fault or 'none'}-{p.st or 'none'}" if q["cmd"]=="clear" else str(p.step) if q["cmd"]=="step" else "WAIT" if q["cmd"]=="again" else "LOCKED" if q["cmd"]=="unlock" else "FAULT" if p.fault else p.state): return no(409,"the pack is not in the state the page showed, look again")
                if q["cmd"]=="unlock" and float(q["mv"])>.4*float(q["a"]): return no(409,"over 0.40 mOhm: don't use this contactor, it has to be replaced. It stays locked")
                p.arg=q; p.code=secrets.token_hex(8); return s.out(200,json.dumps({"ok":True,"code":p.code,"valid_s":12}))
            if q["code"]!=p.code: return no(409,"used")
            p.code=None
            if q["cmd"]=="close": p.state="CLOSED"; n="closing: precharge started"
            elif q["cmd"]=="open": p.state="READY"; n="opening"
            elif q["cmd"]=="step": p.step=int(p.arg["a"]); n="current step changed. Every start of the pack goes back to 40 A"
            elif q["cmd"]=="again": p.wait=False; n="charging may go on, for up to 8 h"
            elif q["cmd"]=="unlock": p.locked=False; p.lockx={}; n="values stored, the contactor is not locked"
            else: p.fault=p.st=None; p.state="READY"; n="fault cleared, self-test running"
            s.out(200,json.dumps({"ok":True,"note":n}))
    return H
def serve(p,port=0):
    s=ThreadingHTTPServer(("127.0.0.1",port),handler(p)); s.daemon_threads=True; threading.Thread(target=s.serve_forever,daemon=True).start(); return f"http://127.0.0.1:{s.server_port}/"
if __name__=="__main__": print(serve(Pack(sys.argv[1] if len(sys.argv)>1 else "normal"),int(sys.argv[2]) if len(sys.argv)>2 else 8099)); threading.Event().wait()
