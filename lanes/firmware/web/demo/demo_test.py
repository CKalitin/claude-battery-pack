"""Clicks through the built demo at 390 and 1280 px. Usage: demo_test.py FOLDER (holds the built index.html; screenshots go there too)"""
from playwright.sync_api import sync_playwright
import html, os, pathlib, re, subprocess, sys
S=os.path.join(os.path.abspath(sys.argv[1]),""); HERE=pathlib.Path(__file__).resolve().parent; SRC=open(S+"index.html").read(); bad=n=0
def T(c,m):
    global bad,n
    n+=1
    if not c: bad+=1; print("FAIL",m)
def click_through(b,w,h):
    c=b.new_context(viewport={"width":w,"height":h},color_scheme="dark"); g=c.new_page(); errs=[]; req=[]; g.on("pageerror",lambda e:errs.append(str(e))); g.on("request",lambda r:req.append(r.url)); g.goto("file://"+S+"index.html")
    say=lambda:g.inner_text("#demo #say"); cm=lambda:g.inner_text("#cmsg"); a=lambda x:g.click(f'#demo [data-a="{x}"]'); t=lambda x:g.click(f'#demo [data-t="{x}"]'); up=lambda:g.evaluate("L.t")
    def wait(s,ms=9000):
        try: g.wait_for_function("s=>document.getElementById('state').textContent===s",arg=s,timeout=ms); T(True,"")
        except Exception: T(False,f"{w}: wanted {s}, got {g.inner_text('#state')} / {cm()} / {say()}")
    def do(k,yes=True):
        g.wait_for_selector(f"#b-{k}:enabled",timeout=5000); g.click("#b-"+k); g.wait_for_selector("#ask:visible",timeout=3000)
        if yes: g.click("#askyes")
    def lid(ms): g.locator("#demo #lid").scroll_into_view_if_needed(); g.hover("#demo #lid"); g.mouse.down(); g.wait_for_timeout(ms); g.mouse.up()
    wait("closed"); g.wait_for_function("MIN.rows.length===1440&&SEC.rows.length===600")
    T(g.evaluate("getComputedStyle(document.body).backgroundColor")=="rgb(255, 255, 255)",f"{w}: light, also on a dark device")
    box=lambda:g.evaluate("(()=>{const d=document.getElementById('demo').getBoundingClientRect(),m=document.querySelector('main').getBoundingClientRect();return[d.bottom,m.top,getComputedStyle(document.getElementById('demo')).position,document.documentElement.scrollWidth<=innerWidth,d.height]})()")
    x=box(); T(x[0]<=m0(x) and x[2]=="static" and x[3],f"{w}: the strip lies above the page {x}"); T(g.is_visible("#demo #lid")==(w>=900),f"{w}: the strip starts folded on a phone"); T("demo" in g.inner_text("#demo summary"),"the password hint shows, folded or not")
    if w<900: T(x[4]<=60,f"{w}: folded strip is small {x}")
    g.screenshot(path=S+f"demo-live-{w}.png",full_page=True)
    if w<900: g.click("#demo summary")
    x=box(); T(x[0]<=x[1] and x[3],f"{w}: open, it covers nothing either {x}"); g.screenshot(path=S+f"demo-strip-{w}.png")
    # the page's own style and the strip's don't mix
    T(g.evaluate("getComputedStyle(document.getElementById('demo').shadowRoot.getElementById('lid')).fontSize")=="14px" and g.evaluate("getComputedStyle(document.getElementById('pcb')).fontSize")=="16px","styles stay apart")
    # website control
    g.click("#pcb"); g.fill("#cpw","nope"); g.click("#b-open"); g.wait_for_function("$('cmsg').textContent.includes('wrong password')"); g.fill("#cpw","demo"); do("open"); wait("ready"); T(g.is_visible("#menu"),"menu open")
    t("held"); g.wait_for_selector("#b-close:disabled"); T(g.is_visible("#menu"),f"{w}: a tap on the strip leaves the page's menu open"); T("lid button" in say() or "Too soon" in say(),"held: "+say()); g.wait_for_timeout(1700); t("held")   # over 1.5 s: letting go sooner is a short press, which closes
    do("close"); wait("precharge"); do("open",False); wait("closed"); T(g.is_visible("#ask"),"open question survives closing"); g.click("#askyes"); wait("ready"); g.click("#pcb")
    # lid button, rule 6
    g.wait_for_timeout(1200); lid(200); wait("closed"); lid(60); T("at once" in say(),"a press opens: "+say()); g.wait_for_timeout(200); lid(100); T("Too soon" in say(),"1 s of rest first: "+say()); wait("ready"); g.wait_for_timeout(500); T(g.inner_text("#state")=="ready","and it stays open")
    g.wait_for_timeout(1200); lid(200); wait("closed"); g.hover("#demo #lid"); g.mouse.down(); wait("opening",3000); T(True,""); g.mouse.up(); wait("ready")
    a("E_OC"); wait("fault"); g.wait_for_timeout(1100); lid(300); T("doesn't clear" in say(),"short press in a fault: "+say()); g.wait_for_timeout(1200); lid(3200); T("Fault cleared" in say(),"3 s clears: "+say()); wait("boot test"); wait("ready"); g.wait_for_timeout(1200)
    g.hover("#demo #lid"); g.mouse.down(); g.wait_for_timeout(300); g.evaluate("document.getElementById('demo').shadowRoot.querySelector('[data-a=E_OC]').click()"); g.wait_for_timeout(3000); g.mouse.up(); T("Another fault" in say(),"a hold clears only the fault it started with: "+say()); wait("fault")
    # faults on the website
    a("two"); g.click("#pcb"); g.wait_for_function("$('acode').textContent.includes('E_BOOT')"); do("clear",False); T("E_OC and E_BOOT" in g.inner_text("#askt"),"both codes"); g.screenshot(path=S+f"demo-clear-{w}.png"); g.click("#askyes"); wait("boot test"); wait("ready")
    a("E_BQ"); wait("fault"); g.wait_for_selector("#b-clear:enabled"); g.click("#b-clear"); g.wait_for_function("$('cmsg').textContent.includes('3.00 V')"); t("ac"); do("clear"); wait("boot test"); wait("ready"); do("close"); wait("charging"); T(g.evaluate("L.i")<-1,"charging current"); t("ac"); wait("closed")
    a("E_X2"); wait("fault"); T(g.is_hidden("#b-clear"),"X2: no clear button"); T(g.evaluate("L.output_live===true&&L.load_v>12"),"X2: the coil is powered, so the output is live"); g.click("#pcb")
    # restart: the day starts again, the two weeks stay
    r0=g.evaluate("boot"); a("restart"); g.wait_for_function("L.t<60"); wait("ready"); g.wait_for_function("r=>boot===r+1",arg=r0); T(g.evaluate("MIN.rows.length")<=1,"history of the day starts again"); g.click("#pg-analysis"); g.wait_for_function("REC&&REC.length>1400"); T(True,"two weeks kept"); g.click("#pg-live")
    a("reset"); wait("closed"); g.wait_for_function("MIN.rows.length===1440"); T(True,"start over brings the day back")
    # other trouble
    t("wifi"); wait("no data"); t("wifi"); wait("closed"); t("miss"); g.wait_for_function("L.v===null&&L.cells[1]===null"); g.wait_for_timeout(4000); t("miss"); g.wait_for_function("L.v>12"); g.evaluate("recAt=0"); g.click("#pg-analysis"); g.wait_for_function("REC[REC.length-1].cov<REC[REC.length-1].tot"); T("at least" in g.inner_text("#dys-a"),"missing sensor: at least"); g.click("#pg-live")
    t("hot"); g.wait_for_function("$('atext').textContent.includes('56.2')"); t("hot"); t("idle"); g.wait_for_function("$('atext').textContent.includes('switches itself off')"); t("idle"); t("load"); t("sw"); g.wait_for_timeout(12500); g.click("#rg-600"); g.wait_for_function("SEC.rows.slice(-9).some(r=>r&&r[2]>250)&&SEC.rows.slice(-9).some(r=>r&&r[2]<20)"); T(True,"switching load shows both levels")
    if w>900:   # a 10 s hold switches off, on release; a press wakes the pack, and doesn't close it
        lid(10300); T("the pack is off" in say(),"10 s: "+say()); wait("no data"); lid(200); T("wakes up" in say(),"wake: "+say()); wait("boot test"); wait("ready"); g.wait_for_timeout(1200); lid(200); wait("closed")
    # keyboard
    g.focus("#demo #lid"); g.keyboard.down("Space"); g.keyboard.up("Space"); T("at once" in say(),"lid button by keyboard")
    T(not errs,f"{w}: {errs}"); T([u for u in req if not u.startswith("file://")]==[] and len(req)==1,f"{w}: no request leaves the page {req}"); T(box()[3],f"{w}: no sideways scroll"); c.close()
m0=lambda x:x[1]
DATA="""(()=>{const A=REC.filter(r=>r.ux>=wall(MIN.up0)&&r.ux+600<=wall(end(MIN))),E=energy(segs(MIN,A[0].ux-off,A[A.length-1].ux+600-off)),s=(a,g)=>a.reduce((x,r)=>x+g(r),0),R=MIN.rows;
return{rows:R.length,gaps:R.filter(r=>!r).length,fast:R.filter(r=>r&&r[5]>=8).length,chg:R.filter(r=>r&&r[3]<-150).length,rest:R.filter(r=>r&&Math.abs(r[3])<10).length,peak:Math.max(...R.map(r=>r?r[1]:0)),E,O:s(A,r=>r.out),N:s(A,r=>r.in),soc:[Math.min(...REC.map(r=>r.soc)),Math.max(...REC.map(r=>r.soc))],bad:REC.filter(r=>r.cov!==r.tot).length,out:DAY.map(d=>Math.round(d.out)),inn:DAY.map(d=>Math.round(d.in)),off:DAY.filter(d=>!d.cov).length,at:DAY[12].pk&&hm(DAY[12].at),day:DAY.map(d=>d.s.map(v=>v?Math.round(v[0]):-1).join()),iv:$('iv-a').textContent,all:$('analysis').textContent}})()"""
def data(b):   # the same shapes at any hour, in any time zone
    seen=[]
    for tz in ("America/Vancouver","Asia/Kolkata"):
        for at in ("2026-12-24T01:10:00Z","2026-12-24T07:55:00Z","2026-12-24T12:00:00Z","2026-12-24T19:30:00Z"):
            c=b.new_context(viewport={"width":1280,"height":720},timezone_id=tz); g=c.new_page(); g.clock.install(time=at); g.goto("file://"+S+"index.html"); g.clock.run_for(3000); g.wait_for_function("MIN.rows.length===1440"); g.click("#pg-analysis"); g.clock.run_for(1000); g.wait_for_function("REC&&DAY.length"); d=g.evaluate(DATA); k=f"{tz} {at}: "
            T(d["gaps"]==0 and d["fast"]>=100 and d["chg"]>=120 and d["rest"]>=200 and d["peak"]>700,k+f"a lively day: switching, charging, rests, a peak {[d[q] for q in('gaps','fast','chg','rest','peak')]}")
            T(abs(d["E"][0]-d["O"])<.03*d["O"]+15 and abs(d["E"][1]-d["N"])<.03*d["N"]+15,k+f"rows and records tell the same energy {d['E']} {d['O']} {d['N']}"); T(d["soc"][0]>8 and d["soc"][1]<=100,k+f"charge stays sensible {d['soc']}")
            T(len(set(d["day"][:13]))==13 and len(set(d["out"][:13]))>=12 and d["off"]==1,k+f"no day is repeated, one day off {d['out']}"); T(d["bad"]==0,k+"all measured"); T(d["at"][:2] in("06","07"),k+"yesterday's peak is at breakfast on the visitor's clock "+str(d["at"])); T("3.9 m" in d["iv"] or "4.0 m" in d["iv"],k+d["iv"]); T("NaN" not in d["all"] and "undefined" not in d["all"],k+"no NaN"); seen.append(d["out"][1:11])
            if tz[0]=="A" and at[11:13]=="01": g.screenshot(path=S+"demo-analysis-1280.png",full_page=True)
            c.close()
    T(all(s==seen[0] for s in seen),f"fixed seed: the same days every time {seen}")
def sandbox(b):   # as in the artifact's frame: no origin, no storage
    c=b.new_context(viewport={"width":390,"height":844}); g=c.new_page(); errs=[]; g.on("pageerror",lambda e:errs.append(str(e))); g.set_content(f'<body style="margin:0"><iframe sandbox="allow-scripts" style="border:0;width:390px;height:844px" srcdoc="{html.escape(SRC)}"></iframe>'); f=g.frames[1]
    f.wait_for_function("MIN.rows.length===1440"); T(f.evaluate("(()=>{try{localStorage;return 0}catch(e){return 1}})()")==1,"the frame has no storage"); f.click("#pg-analysis"); f.wait_for_function("REC&&REC.length>1400"); T(f.is_visible("#dys") and f.is_hidden("#live"),"analysis opens in the frame"); g.screenshot(path=S+"demo-analysis-390.png")
    f.click("#pg-live"); f.click("#pcb"); f.fill("#cpw","demo"); f.click("#b-open"); f.wait_for_selector("#ask:visible"); f.click("#askyes"); f.wait_for_function("$('state').textContent==='ready'"); T(not errs,f"frame: {errs}"); c.close()
def unchanged():
    show=lambda f:subprocess.run(["git","show",f"HEAD:./../dashboard/{f}"],cwd=HERE,capture_output=True,text=True); r=show("next.html"); page=(r if r.returncode==0 else show("index.html")).stdout
    s=SRC.replace("<body>\n"+(HERE/"demo.html").read_text(),"<body>"); s=re.sub(r'<title>Pack control demo</title>\n<meta name="claude:search"[^>]*>',"<title>Pack</title>",s); T(s==page,"apart from the title, the page in the demo is the committed one"); T(not re.search(r'(src|href)="?https?:|localStorage|sessionStorage|@import|url\(',SRC),"one file, nothing from outside")
unchanged()
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for f in (lambda:click_through(b,390,844),lambda:click_through(b,1280,720),lambda:data(b),lambda:sandbox(b)):
        try: f()
        except Exception as e: import traceback; T(False,"stopped: "+str(e)[:300]+traceback.format_exc()[-900:])
    b.close()
print("demo test:",n,"checks,",bad,"failures"); sys.exit(bad>0)
