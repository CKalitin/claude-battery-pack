import json, threading, time, secrets, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
import os, sys, tempfile
OUT=os.path.join(sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp(),""); PAGE=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../dashboard/index.html")).read(); PW="test-only-password-1"
class P: pass
p=P(); 
def reset(state="READY",fault=None,ctl=True,why=None): p.state=state;p.fault=fault;p.st=None;p.ctl=ctl;p.why=why;p.code=None;p.log=[];p.t0=time.time();p.drop=False;p.evil=None;p.freeze=False
reset()
def live():
    f=p.fault; cl=p.state in("CLOSED","CHARGING")
    c={"close":p.state=="READY" and not f and not p.why,"open":cl or p.state in("PRECHARGE","CLOSING"),"clear":bool(f) and f!="E_X2","why":p.why} if p.ctl else None
    return {"t":5 if p.freeze else round(time.time()-p.t0+100,3),"state":"FAULT" if f else p.state,"fault":{"code":f,"id":None,"since":90,"latched":True,"text":p.evil or ("over 300 A for 30 s" if f=="E_OC" else "precharge time-out twice")} if f else None,"soc":.62,"soc_known":True,"v":13.21,"i":12.4 if cl else 0,"cells":[3.301,3.299,3.304,3.3],"balancing":[False]*4,"temps":{"cell":[24.1,24.6,23.9,24.3,24.0],"board":31.2,"box_air":None},"contactor":cl,"charger_relay":False,"ac":False,"inverter":None,"cell_low_mv":2900,"limit_a":157,"group_res_uohm":None,"group_odd":None,"energy":None,"cal":{"mask":0,"rejected":False},"imd":{"calibrated":False},"runtime_s":None,"full_s":None,"faults":{"core":f,"selftest":p.st},"auto_off_s":None,"auto_off_warn":False,"selftest":{"state":"pass","first":None},"warnings":[],"control":c}
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,c,b,t="application/json"):
        b=b.encode(); s.send_response(c); s.send_header("Content-Type",t); s.send_header("Content-Length",str(len(b))); s.end_headers()
        try: s.wfile.write(b)
        except (BrokenPipeError,ConnectionResetError): pass   # the page or the test closed first
    def do_GET(s):
        p.log.append(("GET",s.path,None,None))
        if s.path.startswith("/api/live"): s.out(200,json.dumps(live()))
        elif s.path.startswith("/api/history"): s.out(200,'{"period_s":10,"t":[],"v":[],"i":[]}')
        else: s.out(200,PAGE,"text/html; charset=utf-8")
    def do_POST(s):
        b=s.rfile.read(int(s.headers["Content-Length"])).decode(); q=dict(urllib.parse.parse_qsl(b)); p.log.append(("POST",s.path,s.headers.get("X-BMS-Token"),q))
        if p.drop: s.connection.close(); return
        if s.headers.get("X-BMS-Token")!=PW: return s.out(401,'{"ok":false,"refused":"password missing, wrong or locked out (5 wrong: 60 s)"}')
        if s.path.endswith("arm"):
            if p.evil: return s.out(409,json.dumps({"ok":False,"refused":p.evil}))
            if q["seen"]!=(f"{p.fault or 'none'}-{p.st or 'none'}" if q["cmd"]=="clear" else "FAULT" if p.fault else p.state) and q["cmd"]!="open": return s.out(409,'{"ok":false,"refused":"the pack is not in the state the page showed, look again"}')
            p.code=secrets.token_hex(8); return s.out(200,json.dumps({"ok":True,"code":p.code,"valid_s":12}))
        if q["code"]!=p.code: return s.out(409,'{"ok":false,"refused":"used"}')
        p.code=None
        if q["cmd"]=="close": p.state="CLOSED"; n="closing: precharge started"
        elif q["cmd"]=="open": p.state="READY"; n="opening"
        else: p.fault=p.st=None; p.state="READY"; n="fault cleared, self-test running"
        s.out(200,json.dumps({"ok":True,"note":n}))
srv=ThreadingHTTPServer(("127.0.0.1",0),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f"http://127.0.0.1:{srv.server_port}/"
n=f=0
def T(c,m):
    global n,f; n+=1
    if not c: f+=1; print("FAIL",m)
posts=lambda: [x for x in p.log if x[0]=="POST"]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in ((390,844),(1280,900)):
        for th in ("light","dark"):
            tag=f"{w}-{th}"; reset(); cx=b.new_context(viewport={"width":w,"height":h},color_scheme=th); g=cx.new_page(); errs=[]; g.on("pageerror",lambda e:errs.append(str(e))); g.on("console",lambda m:errs.append(m.text) if m.type=="error" and "401" not in m.text and "409" not in m.text and "ERR_" not in m.text else None)
            msg=lambda: g.inner_text("#cmsg").strip(); en=lambda i: g.is_enabled("#"+i)
            g.goto(U); g.wait_for_selector("#ctl:visible"); T(en("b-close") and not en("b-open") and not g.is_visible("#b-clear"),tag+" READY: close only")
            g.click("#b-close"); T("password" in msg() and not posts(),tag+" no password: nothing sent")
            g.fill("#cpw","wrong"); g.click("#b-close"); g.wait_for_function("document.querySelector('#cmsg').textContent.includes('locked out')"); T(not g.is_visible("#ask"),tag+" wrong password refused")
            g.fill("#cpw",PW); g.click("#b-close"); g.wait_for_selector("#ask:visible"); T("become live" in g.inner_text("#ask") and p.state=="READY" and g.evaluate("document.activeElement.id")=="askno",tag+" asks first, focus on Cancel")
            g.locator("#ctlp").scroll_into_view_if_needed(); g.screenshot(path=OUT+f"close-ask-{tag}.png",full_page=True)
            T(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),tag+" no sideways scroll")
            k=len(posts()); g.click("#askno"); g.wait_for_timeout(300); T(len(posts())==k and p.state=="READY",tag+" cancel sends nothing")
            g.click("#b-close"); g.wait_for_selector("#ask:visible"); g.keyboard.press("Escape"); T(not g.is_visible("#ask"),tag+" Escape cancels")
            g.click("#b-close"); g.wait_for_selector("#ask:visible"); g.click("#askyes"); g.wait_for_selector("#b-open:enabled"); T(p.state=="CLOSED" and "precharge started" in msg() and not en("b-close"),tag+" closed, state from live"); g.screenshot(path=OUT+f"closed-{tag}.png",full_page=True)
            g.click("#b-open"); g.wait_for_selector("#ask:visible"); p.state="CHARGING"; g.wait_for_timeout(1300); T(g.is_visible("#ask"),tag+" charging starts: question stays"); g.click("#askyes"); g.wait_for_selector("#b-close:enabled"); T(p.state=="READY",tag+" opened")
            g.click("#b-close"); g.wait_for_selector("#ask:visible"); p.fault="E_OC"; p.st="E_BOOT"; g.wait_for_selector("#b-clear:visible"); T(not g.is_visible("#ask") and "state changed" in msg(),tag+" state change closes the question")
            g.click("#b-clear"); g.wait_for_selector("#ask:visible"); T("E_OC and E_BOOT" in g.inner_text("#ask") and "E_OC and E_BOOT"==g.text_content("#acode") and posts()[-1][3]=={"cmd":"clear","seen":"E_OC-E_BOOT"},tag+" clear names both faults"); g.screenshot(path=OUT+f"clear-ask-{tag}.png",full_page=True)
            g.click("#askyes"); g.wait_for_selector("#b-close:enabled"); T(p.state=="READY" and not g.is_visible("#b-clear"),tag+" cleared, not closed")
            T(all(PW not in x[1] and PW not in json.dumps(x[3]) for x in p.log) and g.evaluate("localStorage.length+sessionStorage.length")==0 and PW not in g.url and not cx.cookies(),tag+" password only in the header")
            T(not errs,tag+" script errors "+str(errs)); cx.close()
    cx=b.new_context(viewport={"width":390,"height":844},color_scheme="dark"); g=cx.new_page(); errs=[]; g.on("pageerror",lambda e:errs.append(str(e))); g.on("dialog",lambda d:(errs.append("dialog"),d.dismiss())); msg=lambda: g.inner_text("#cmsg").strip()
    reset("READY","E_X2"); g.goto(U); g.wait_for_selector("#ctl:visible"); T(not g.is_visible("#b-clear") and "switching" in g.inner_text("#asub"),"E_X2: no clear button")
    p.fault="<img src=x onerror=alert(1)>"; p.evil="<img src=x onerror=alert(2)>"; g.wait_for_selector("#b-clear:visible"); g.fill("#cpw",PW); g.click("#b-clear"); g.wait_for_function("document.querySelector('#cmsg').textContent.startsWith('Refused')"); T("<img" in msg() and g.locator("#ctlp img, #alert img").count()==0,"refusal text shown as text")
    p.evil=None; g.click("#b-clear"); g.wait_for_selector("#ask:visible"); T("<img" in g.inner_text("#askt") and g.locator("#ctlp img").count()==0,"fault code in the question shown as text"); g.click("#askno")
    reset("READY",None,False); g.wait_for_selector("#ctl",state="hidden"); T("off in this firmware" in msg(),"control null: controls hidden"); g.screenshot(path=OUT+"off-390-dark.png",full_page=True)
    reset("READY",None,True,"a self-test is running"); g.wait_for_selector("#ctl:visible"); T(g.is_disabled("#b-close") and "Not now: a self-test" in msg(),"reason shown")
    reset(); g.wait_for_selector("#b-close:enabled"); g.click("#b-close"); g.wait_for_selector("#ask:visible"); k=len(posts()); g.wait_for_timeout(10400); T(not g.is_visible("#ask") and len(posts())==k and "10 s" in msg(),"question closes after 10 s, nothing sent")
    g.click("#b-close"); g.wait_for_selector("#ask:visible"); p.drop=True; k0=len(posts()); g.click("#askyes"); g.wait_for_function("document.querySelector('#cmsg').textContent.includes('not known')"); T(True,"lost answer: says not known"); g.wait_for_timeout(2500); T(len(posts())==k0+1,f"exactly one confirm sent, no retry (saw {len(posts())-k0})")
    p.drop=False; g.click("#b-close"); g.wait_for_selector("#ask:visible"); p.freeze=True; g.wait_for_function("document.body.classList.contains('stale')",timeout=8000); T(not g.is_visible("#ask") and g.is_disabled("#b-close"),"stale data: question closed, buttons off")
    g.reload(); T(g.input_value("#cpw")=="","reload forgets the password"); T(not errs,"errors "+str(errs))
    # a second latch while the question is open
    p.freeze=False; reset("READY","E_OC"); g.wait_for_selector("#b-clear:visible:enabled"); g.fill("#cpw",PW); g.click("#b-clear"); g.wait_for_selector("#ask:visible"); T("E_OC" in g.inner_text("#askt") and " and E_" not in g.inner_text("#askt"),"one latch: one code"); k=len(posts()); p.st="E_BOOT"; g.wait_for_selector("#ask",state="hidden"); T(len(posts())==k and "state changed" in msg(),"a second latch closes the question")
    p.fault="E_PRE"; p.st="E_X2"; g.wait_for_function("document.querySelector('#asub').textContent.includes('switching')"); T(True,"E_X2 as the second latch: power cycle text")
    # an open question outlives harmless changes, and only those (review 2 M2)
    reset("PRECHARGE"); g.fill("#cpw",PW); g.wait_for_selector("#b-open:enabled"); g.click("#b-open"); g.wait_for_selector("#ask:visible")
    for st in ("CLOSING","CLOSED","CHARGING","CLOSED"): p.state=st; g.wait_for_function("s=>document.querySelector('#state').textContent.toUpperCase().includes(s)",arg=st); T(g.is_visible("#ask"),"open question stays through "+st)
    k=len(posts()); g.click("#askyes"); g.wait_for_selector("#b-close:enabled"); T(p.state=="READY" and posts()[-1][3]["cmd"]=="open" and len(posts())==k+1,"asked during precharge, opened once closed")
    for st,fl in (("OPENING",None),("READY",None),("CLOSED","E_OC")):
        reset("CLOSED"); g.wait_for_selector("#b-open:enabled"); g.click("#b-open"); g.wait_for_selector("#ask:visible"); k=len(posts()); p.state=st; p.fault=fl; g.wait_for_selector("#ask",state="hidden"); T(len(posts())==k and "state changed" in msg(),f"open question ends at {fl or st}")
    reset(); g.wait_for_selector("#b-close:enabled"); g.click("#b-close"); g.wait_for_selector("#ask:visible"); p.state="PRECHARGE"; g.wait_for_selector("#ask",state="hidden"); T("state changed" in msg(),"a close question still ends at any change")
    # the password is forgotten (page clock moved by hand)
    c2=b.new_context(viewport={"width":390,"height":844},color_scheme="light"); h=c2.new_page(); h.clock.install(); reset(); h.goto(U); h.clock.run_for(1500); h.wait_for_selector("#b-close:enabled"); pwv=lambda: h.input_value("#cpw")
    h.fill("#cpw",PW); h.clock.run_for(290000); T(pwv()==PW,"4 min 50 s: kept"); h.clock.run_for(15000); T(pwv()=="" and "forgotten" in h.inner_text("#cmsg"),"over 5 min without use: forgotten")
    p.t0-=1000; h.clock.run_for(1500); h.wait_for_selector("#b-close:enabled"); h.fill("#cpw",PW); h.clock.run_for(200000); h.click("#b-close"); h.wait_for_selector("#ask:visible"); h.click("#askno"); h.clock.run_for(200000); T(pwv()==PW,"a control action starts the 5 min again")
    hide=lambda v: h.evaluate("v=>{Object.defineProperty(document,'hidden',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}",v)
    h.fill("#cpw",""); h.fill("#cpw",PW); hide(True); h.clock.run_for(200000); hide(False); T(pwv()==PW,"hidden for 3 min 20 s: kept"); hide(True); h.clock.run_for(1000)
    h.evaluate("()=>{pwUsed=Date.now()+1e9}"); h.clock.run_for(290000); T(pwv()==PW,"hidden 4 min 51 s: kept"); h.clock.run_for(15000); T(pwv()=="","hidden over 5 min: forgotten, whatever the last use")
    hide(False); h.evaluate("()=>{pwUsed=Date.now()}"); h.fill("#cpw",PW); hide(True); h.clock.set_fixed_time(h.evaluate("Date.now()")+400000); hide(False); T(pwv()=="","a phone that slept (no timer ran): forgotten on return"); c2.close()
    # light screenshots (review 1)
    for w,hh in ((390,844),(1280,900)):
        c3=b.new_context(viewport={"width":w,"height":hh},color_scheme="light"); g3=c3.new_page(); reset(); g3.goto(U); g3.wait_for_selector("#b-close:enabled"); g3.fill("#cpw",PW); shot=lambda nm: g3.screenshot(path=OUT+f"r1-{nm}-{w}-light.png",full_page=True); shot("ready")
        g3.click("#b-close"); g3.wait_for_selector("#ask:visible"); shot("close-question"); g3.click("#askyes"); g3.wait_for_selector("#b-open:enabled"); shot("closed")
        p.state="READY"; p.fault="E_OC"; p.st="E_BOOT"; g3.wait_for_selector("#b-clear:visible:enabled"); g3.click("#b-clear"); g3.wait_for_selector("#ask:visible"); shot("clear-question"); c3.close()
    g.goto(U+"?mock=1"); g.wait_for_timeout(500); g.click("#b-open"); T("Simulated" in msg(),"mock: no pack to control")
    b.close()
print(n,"checks,",f,"failures")
