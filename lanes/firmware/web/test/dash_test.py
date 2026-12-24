"""Checks of dashboard/index.html against the pretend pack of dash_server.py. Run: python3 dash_test.py [screenshot folder] [part], part = one of the names at the bottom, or several with commas (default: all, one after another).
DASH_PAGE=<file> tests another copy of the page; dash_mutate.py uses that to show that the tests can fail."""
import re, json, os, sys, tempfile
from dash_server import *
from playwright.sync_api import sync_playwright
OUT=os.path.join(sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp(),""); PART=sys.argv[2] if len(sys.argv)>2 else ""; os.makedirs(OUT,exist_ok=True)
p=Pack(); U=serve(p); n=bad=0; errs=[]
def T(c,m):
    global n,bad; n+=1
    if not c: bad+=1; print("FAIL",m,flush=True)
def page(b,w=1280,h=720,**k):
    c=b.new_context(viewport={"width":w,"height":h},timezone_id="America/Vancouver",reduced_motion="reduce",**{"color_scheme":"light",**k}); g=c.new_page(); g.set_default_timeout(20000)
    g.on("pageerror",lambda e:errs.append(f"{w}: {e}")); g.on("dialog",lambda d:(errs.append("dialog"),d.dismiss())); g.on("request",lambda r:r.url.startswith(U) or errs.append("outside request "+r.url)); g.on("console",lambda m:errs.append(f"{w}: {m.text}") if m.type=="error" and not any(q in m.text for q in("401","409","503","ERR_")) else None); return g
def ready(g,hist=True):
    g.goto(U); g.wait_for_function("()=>L!==null"); 
    if hist: g.wait_for_selector("#time path[data-row=Current]",state="attached")
posts=lambda:[x for x in p.log if x[0]=="POST"]
# every height drawn for a row, turned back into a value on the same scale, next to the levels the pack sent
DRAWN="""([row,k,allowed,g])=>{const sel=`#time path[data-row="${row}"]`+(g==null?"":`[data-g="${g}"]`);const m=G.M[k],ok=[...new Set(allowed.map(v=>m.yy(v).toFixed(1)))].map(Number),out=[];let c=0;
 for(const q of document.querySelectorAll(sel)){let y=null;for(const t of q.getAttribute('d').matchAll(/([MLH])([-\\d.]+)(?: ([-\\d.]+))?/g)){if(t[1]!=='H')y=+t[3];c++;if(!ok.some(v=>Math.abs(v-y)<=.11))out.push(y)}}
 const seen=new Set([...document.querySelectorAll(sel)].flatMap(q=>[...q.getAttribute('d').matchAll(/[ML][-\\d.]+ ([-\\d.]+)/g)].map(t=>t[1])));return{c,wrong:out.slice(0,5),nw:out.length,missing:ok.filter(y=>![...seen].some(s=>Math.abs(s-y)<=.11)).length}}"""
def levels(rows,col):   # what the rows really hold: no mean of a switching row
    A=[]
    for r in rows:
        if r[2]==NO: continue
        for h in ((0,1) if r[5] else (0,)):
            i=r[2+h]/10; v=r[6+4*h:10+4*h]
            if col=="Current": A.append(i)
            elif col[0]=="pair": A.append(v[col[1]]-sum(v)/4)
            elif NO not in v: A.append(sum(v)/1000*(i if col=="Power" else 1))
    return A
def data(b):
    p.set("normal"); g=page(b); ready(g); rows=p.rows(86400)[1]; dense=[r for r in rows if r[5]>1]; T(len(rows)==1440 and len(dense)>100,"the test day has crowded minutes")
    T(g.evaluate("MIN.rows.length")>=1440 and g.evaluate("r=>r.every((q,k)=>q.every((v,j)=>MIN.rows[k][j]===v))",rows[:-1]),"rows read exactly as sent")
    for k,col in ((1,"Power"),(2,"Current"),(3,"Voltage")):
        d=g.evaluate(DRAWN,[col,k,levels(rows,col)]); T(d["c"]>300 and d["nw"]==0,f"{col}: every drawn level was recorded {d}"); T(d["missing"]==0,f"{col}: every recorded level is drawn {d}")
    for q in range(4):
        d=g.evaluate(DRAWN,["Each pair",4,levels(rows,("pair",q)),q]); T(d["c"]>300 and d["nw"]==0 and d["missing"]==0,f"pair {q+1}: drawn levels are the recorded ones, all of them {d}")
    for q in range(5):
        d=g.evaluate(DRAWN,["Temperature",5,[r[15+q]/10 for r in rows if r[15+q]!=NO],q]); T(d["c"]>300 and d["nw"]==0 and d["missing"]==0,f"temperature {q+1}: drawn values are the recorded ones, all of them {d}")
    d=g.evaluate(DRAWN,["Charge",0,[r[14]/10 for r in rows if r[14]!=NO]]); T(d["c"]>300 and d["nw"]==0 and d["missing"]==0,f"charge: drawn values are the recorded ones {d}")
    mean=[r[2]/10+(r[3]-r[2])/10*r[4]/1e4 for r in dense]; T(all(min(abs(m-v) for v in (2,31,1.2,26))>3 for m in mean[:100]) and g.evaluate("(m)=>{const y=m.map(v=>G.M[2].yy(v)),Y=[...document.querySelectorAll('#time path[data-row=Current]')].flatMap(q=>[...q.getAttribute('d').matchAll(/[ML][-\\d.]+ ([-\\d.]+)/g)].map(t=>+t[1]));return !Y.some(v=>y.some(q=>Math.abs(q-v)<.3))}",mean[:100]),"the mean of a switching load is drawn nowhere")
    e=g.evaluate("(()=>{const e=energy(segs(MIN,MIN.up0,end(MIN)));return e})()"); W=[0,0]
    for t in range(86400):
        q=p.I[t]*sum(p.mv(p.I[t],p.C[t]))/1000/3600; W[q<0]+=abs(q)
    T(abs(e[0]-W[0])<W[0]*.01 and abs(e[1]-W[1])<W[1]*.01,f"energy within 1% of the second-by-second truth {e} {W}")
    # the pointer: own layer, both levels, red bars
    g.locator("#lay").scroll_into_view_if_needed(); bx=g.locator("#lay").bounding_box(); X=lambda up:bx["x"]+g.evaluate("t=>G.x(t)",UP0+up)
    g.evaluate("()=>{window.mut=0;new MutationObserver(m=>mut+=m.filter(q=>q.type==='childList').length).observe($('time'),{childList:true,subtree:true})}")
    y=bx["y"]+300; g.mouse.move(X(8*3600),y); t=g.inner_text("#rt")+" "+g.evaluate("$('over').textContent"); T("2.0 to 31.0 A" in t,"pointer on a crowded stretch reads both levels: "+t)
    g.mouse.move(X(16*3600),y); t=g.evaluate("$('over').textContent"); T("22.0 A" in t and " to 22" not in t,"pointer on a steady load reads one level")
    for k in range(20): g.mouse.move(X(3600*(1+k)),y)
    T(g.evaluate("mut")<=2,"moving the pointer doesn't redraw the chart"); g.screenshot(path=OUT+"hover-1280x720.png")
    # drag to zoom, back; two fingers
    g.mouse.move(X(7.95*3600),y); g.mouse.down(); g.mouse.move(X(8.6*3600),y,steps=4); g.mouse.up(); v=g.evaluate("view"); T(v and abs(v[0]-UP0-7.95*3600)<200 and abs(v[1]-UP0-8.6*3600)<200 and g.is_visible("#back"),f"drag zooms {v}")
    d=g.evaluate(DRAWN,["Current",2,levels(rows,"Current")]); T(d["nw"]==0 and d["c"]>20,"zoomed: still only recorded levels"); g.screenshot(path=OUT+"zoom-1280x720.png"); g.click("#back"); T(g.evaluate("view")is None,"zoom out")
    g.evaluate("""([a,b])=>{const e=$('lay'),r=e.getBoundingClientRect(),f=(t,i,x)=>e.dispatchEvent(new PointerEvent(t,{pointerId:i,pointerType:'touch',clientX:x,clientY:r.top+200,bubbles:true}));f('pointerdown',11,a);f('pointerdown',12,a+40);f('pointermove',12,b);f('pointerup',12,b);f('pointerup',11,a)}""",[X(10*3600),X(14*3600)]); v=g.evaluate("view"); T(v and abs(v[1]-v[0]-4*3600)<400,f"two fingers zoom {v}"); g.click("#back")
    for k,s in ((600,"10 min"),(3600,"1 h"),(21600,"6 h"),(86400,"24 h")):
        g.click(f"#rg-{k}"); g.wait_for_function("k=>G&&Math.abs(G.t1-G.t0-k)<1",arg=k); T(g.locator("#time path[data-row=Current]").count()>0,s+" drawn"); 
        if k==600:
            g.wait_for_function("SEC.rows.length>500"); g.wait_for_timeout(300); d=g.evaluate(DRAWN,["Current",2,[26.0,1.2]]); T(d["nw"]==0 and d["c"]>10,f"10 min from 1 s rows {d}"); g.screenshot(path=OUT+"range10-1280x720.png",full_page=True)
    g.locator("#hrs").scroll_into_view_if_needed(); g.locator("#hrs").hover(position={"x":300,"y":100}); T(g.locator("#hrs rect[fill='var(--red)'],#hrs rect[fill='#e08a98']").count()>0 and " to " in g.evaluate("$('hrs').textContent"),"bar under the pointer turns red, with its hours")
    # analysis from the 10 min records
    g.click("#pg-analysis"); g.wait_for_selector("#dys rect",state="attached"); R=p.records(int(time.time())); T(abs(g.evaluate("REC.length")-len(R))<=1,"all records read"); out=sum(struct.unpack_from("<H",r,12)[0] for r in R)/50; T(abs(g.evaluate("REC.reduce((s,r)=>s+r.out,0)")-out)<out*.01,"energy of two weeks"); T("3.9 m\u03a9" in g.inner_text("#iv-a") or "4.0 m\u03a9" in g.inner_text("#iv-a"),"resistance from the two levels: "+g.inner_text("#iv-a"))
    T(g.evaluate("DAY.filter(d=>!d.cov).length")>=1 and "kWh" in g.inner_text("#dys-a"),"days off stay empty"); T(g.evaluate("[...document.querySelectorAll('*')].every(e=>getComputedStyle(e).textTransform==='none')"),"no capitals by style (m\u03a9)")
    g.locator("#dys").hover(position={"x":300,"y":120}); T(re.search(r": [\d.]+ k?Wh out, [\d.]+ k?Wh in",g.evaluate("$('dys').textContent")) and "kWh in" in g.inner_text("#dys-a"),"day bars answer the pointer"); g.context.close()
def states(b):
    for w,h in ((1280,720),(1920,1080),(390,844),(360,640),(844,390),(768,1024)):
        p.set("normal"); g=page(b,w,h); ready(g); g.wait_for_timeout(250); T(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),f"{w}x{h} no sideways scroll"); r=g.evaluate("(()=>{const a=$('pack').getBoundingClientRect(),s=$('say').getBoundingClientRect();return[a.bottom,a.left,a.right,s.right,s.bottom,s.left]})()"); T(r[0]<=h+1 and r[1]>=0 and r[2]<=w+1 and r[3]<=w,f"{w}x{h} pack and summary fit the first screen {r}")
        cut=g.evaluate("[...document.querySelectorAll('svg text')].filter(t=>{const r=t.getBoundingClientRect();return r.width&&(r.left<-1||r.right>innerWidth+1)}).map(t=>t.textContent)"); T(not cut,f"{w}x{h} no label cut off {cut}"); g.screenshot(path=OUT+f"first-{w}x{h}.png"); g.screenshot(path=OUT+f"live-{w}x{h}.png",full_page=True)
        g.click("#pg-analysis"); g.wait_for_selector("#dys rect",state="attached"); T(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),f"{w}x{h} analysis no sideways scroll"); g.screenshot(path=OUT+f"analysis-{w}x{h}.png",full_page=True); g.context.close()
    p.set("gaps"); g=page(b); ready(g); a=g.evaluate("""()=>{const [a,b]=[G.x(7200+3*3600+90),G.x(7200+4.2*3600-90)];let hit=0;for(const q of document.querySelectorAll('#time path[data-row]')){let x=null;for(const t of q.getAttribute('d').matchAll(/([MLH])([-\\d.]+)/g)){const X=+t[2];if(t[1]!=='M'&&Math.max(x,X)>a&&Math.min(x,X)<b)hit++;x=X}}return hit}"""); T(a==0,"nothing drawn across a gap"); T("at least" in g.inner_text("#rt").replace("\u00a0"," ") and "23 of 24 h measured" in g.inner_text("#rt").replace("\u00a0"," "),"a gap in the rows: at least: "+g.inner_text("#rt")); T("no data" in g.evaluate("$('time').textContent"),"the gap is named"); g.locator("#lay").scroll_into_view_if_needed(); bx=g.locator("#lay").bounding_box(); g.mouse.move(bx["x"]+g.evaluate("G.x(7200+3.6*3600)"),bx["y"]+200); T(g.evaluate("$('over').textContent").count("no data")>=5,"pointer in a gap says no data"); g.screenshot(path=OUT+"gaps-1280x720.png",full_page=True); g.context.close()
    p.set("sensors"); g=page(b,360,640); ready(g); s=g.inner_text("#say"); k=g.evaluate("$('pk1').textContent"); T("charge not known" in s.replace("\u00a0"," ") and "no voltage reading" in s and "NaN" not in g.content() and "undefined" not in g.inner_text("body") and k.count("\u2014")>=6,"missing sensors: dashes, no made-up numbers: "+s); T("commanded" not in k,"inverter state unknown: not claimed"); T("26.0 A out" in s.replace("\u00a0"," ") or "1.2 A out" in s.replace("\u00a0"," "),"current without voltage: "+s); T("energy not known" in g.inner_text("#rt").replace("\u00a0"," ") and "Not known" in g.inner_text("#hrs-a"),"no energy claimed without a voltage"); T(not g.evaluate("[...document.querySelectorAll('svg text')].filter(t=>t.getBoundingClientRect().right>innerWidth+1).length"),"sensors: no label cut off"); T("not known until" in g.evaluate("$('time').textContent") and "isn't known" in g.inner_text("#run-a") and "No cell voltages" in g.inner_text("#grp-a"),"charts say what is missing"); g.screenshot(path=OUT+"sensors-360x640.png",full_page=True); g.context.close()
    for scn,txt in (("nohist","keeps no history"),("fresh","No history yet")):
        p.set(scn); g=page(b,390,844); ready(g,False); g.wait_for_function("t=>$('rt').textContent.includes(t)",arg=txt); T(True,scn); T("NaN" not in g.content() and "V" in g.evaluate("$('pk1').textContent"),scn+": live values still there"); g.click("#pg-analysis"); g.wait_for_function("t=>$('an-a').textContent.includes(t)",arg="no history" if False else ("keeps no history" if scn=="nohist" else "No record yet")); T(g.is_hidden("#ans"),scn+": analysis says so"); g.screenshot(path=OUT+scn+"-390x844.png",full_page=True); g.context.close()
    p.set("noclock"); g=page(b); ready(g); g.click("#pg-analysis"); g.wait_for_selector("#pwr rect",state="attached"); T("have no date" in g.inner_text("#an-a"),"records without a clock are named, not dated"); g.context.close()
    p.set("charging"); g=page(b); ready(g); s=g.inner_text("#say").replace("\u00a0"," "); T("charging at" in s and "full in about" in s and "Full at" in g.inner_text("#run-a"),"charging: "+s); g.context.close()
    p.set("open"); g=page(b,390,844); ready(g); s=g.inner_text("#say").replace("\u00a0"," "); T("contactor open" in s and " W" not in s and g.locator("#pack .flow").count()==0 and "off" in g.evaluate("$('pk1').textContent") and "stays as it is" in g.inner_text("#run-a"),"open: no flow, no power: "+s); g.screenshot(path=OUT+"open-390x844.png",full_page=True)
    # lost connection, then back; frozen data; other warnings
    p.set("normal",fault="E_OC"); g.wait_for_selector("#alert.fault"); p.dead=True; g.wait_for_selector("body.stale"); t=g.inner_text("#alert"); T("No data" in t and "Every value below is old" in t and "last seen fault: E_OC" in t,"connection lost is said, with the last fault"); g.evaluate("scrollTo(0,0)"); g.screenshot(path=OUT+"lost-390x844.png"); p.dead=False; p.fault=None; g.wait_for_selector("body:not(.stale)"); T(g.is_hidden("#alert"),"back by itself"); p.freeze=p.up(); g.wait_for_selector("body.stale"); T("stopped changing" in g.inner_text("#asub"),"frozen data counts as lost"); p.freeze=None; g.wait_for_selector("body:not(.stale)")
    p.live_extra={"cells":[3.3,2.85,3.3,3.3],"temps":{"cell":[24,56.2,24,24,24],"board":66,"box_air":None}}; g.wait_for_selector("#alert.warn"); t=g.inner_text("#alert"); T("cell pair 2 at 2850 mV" in t and "56.2 \u00b0C" in t and "board 66.0" in t and g.locator("#pack .r").count()>=3,"warnings: "+t); p.live_extra={"selftest":{"state":"fail","first":"E_REF"}}; g.wait_for_function("$('acode').textContent==='SELF-TEST FAILED'"); T("E_REF" in g.inner_text("#alert"),"self-test failure named"); g.context.close()
def control(b):
    for w,h in ((390,844),(1280,720)):
        p.set("open"); g=page(b,w,h); ready(g); tag=str(w); en=lambda i:g.is_enabled("#"+i); m=lambda:g.inner_text("#cmsg").strip(); ask=lambda:g.wait_for_selector("#ask:visible")
        T(g.is_hidden("#menu"),tag+" menu starts closed"); g.click("#pcb"); T(g.is_visible("#ctl") and en("b-close") and not en("b-open") and g.is_hidden("#b-clear") and "Wi-Fi password" in g.inner_text("#pwh"),tag+" ready: close only, password explained")
        g.click("#b-close"); T("password" in m() and not posts(),tag+" no password: nothing sent"); g.fill("#cpw","wrong"); g.click("#b-close"); g.wait_for_function("$('cmsg').textContent.includes('locked out')"); T(g.is_hidden("#ask"),tag+" wrong password refused")
        g.fill("#cpw",PW); g.click("#b-close"); ask(); T("become live" in g.inner_text("#ask") and p.state=="READY" and g.evaluate("document.activeElement.id")=="askno",tag+" asks first, focus on Cancel"); g.screenshot(path=OUT+f"ask-{w}x{h}.png"); T(g.evaluate("(()=>{const r=$('menu').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight+1})()"),tag+" menu fits"); T(g.evaluate("document.documentElement.scrollWidth<=innerWidth&&$('menu').scrollWidth<=$('menu').clientWidth"),tag+" question open: no sideways scroll, in the page or the menu")
        k=len(posts()); g.click("#askno"); g.wait_for_timeout(200); T(len(posts())==k and p.state=="READY",tag+" cancel sends nothing"); g.click("#b-close"); ask(); g.keyboard.press("Escape"); T(g.is_hidden("#ask") and g.is_visible("#menu"),tag+" Escape cancels the question")
        g.click("#b-close"); ask(); k=len(posts()); g.click("#pcb"); T(g.is_hidden("#menu") and g.is_hidden("#ask") and len(posts())==k,tag+" closing the menu drops the question"); g.click("#pcb")
        g.click("#b-close"); ask(); g.click("#askyes"); g.wait_for_selector("#b-open:enabled"); T(p.state=="CLOSED" and "precharge started" in m(),tag+" closed"); g.click("#b-open"); ask(); p.state="CHARGING"; g.wait_for_timeout(1300); T(g.is_visible("#ask"),tag+" charging starts: question stays"); g.click("#askyes"); g.wait_for_selector("#b-close:enabled"); T(p.state=="READY",tag+" opened")
        g.click("#b-close"); ask(); p.fault="E_OC"; p.st="E_BOOT"; g.wait_for_selector("#b-clear:visible"); T(g.is_hidden("#ask") and "state changed" in m(),tag+" a new fault closes the question"); g.click("#b-clear"); ask(); T("E_OC and E_BOOT" in g.inner_text("#ask") and posts()[-1][3]=={"cmd":"clear","seen":"E_OC-E_BOOT"},tag+" clear names both faults"); g.screenshot(path=OUT+f"fault-{w}x{h}.png"); g.click("#askyes"); g.wait_for_selector("#b-close:enabled"); T(p.fault is None and p.state=="READY",tag+" cleared, not closed")
        T(all(PW not in x[1] and PW not in json.dumps(x[3]) for x in p.log) and g.evaluate("localStorage.length+sessionStorage.length")==0 and PW not in g.url and not g.context.cookies(),tag+" password only in the header"); g.context.close()
    p.set("open",fault="E_X2"); g=page(b,390,844); ready(g); g.click("#pcb"); T(g.is_hidden("#b-clear") and "switching" in g.inner_text("#asub"),"E_X2: no clear button"); g.fill("#cpw",PW)
    p.fault="<img src=x onerror=alert(1)>"; p.evil="<img src=x onerror=alert(2)>"; g.wait_for_selector("#b-clear:visible"); g.click("#b-clear"); g.wait_for_function("$('cmsg').textContent.startsWith('Refused')"); T("<img" in m() and g.locator("img").count()==0,"refusal and fault shown as text"); p.evil=None; g.click("#b-clear"); g.wait_for_selector("#ask:visible"); T("<img" in g.inner_text("#askt") and g.locator("img").count()==0,"fault code in the question shown as text"); g.click("#askno")
    p.set("open",ctl=False); g.wait_for_selector("#ctl",state="hidden"); T("off in this firmware" in m(),"control off: buttons gone"); p.set("open",why="a self-test is running"); g.wait_for_selector("#ctl:visible"); T(g.is_disabled("#b-close") and "Not now: a self-test" in m(),"reason shown")
    p.set("open"); g.wait_for_selector("#b-close:enabled"); g.click("#b-close"); g.wait_for_selector("#ask:visible"); k=len(posts()); p.drop=True; g.click("#askyes"); g.wait_for_function("$('cmsg').textContent.includes('not known')"); g.wait_for_timeout(2500); T(len(posts())==k+1,"lost answer: says not known, no retry"); p.drop=False
    g.click("#b-close"); g.wait_for_selector("#ask:visible"); k=len(posts()); g.wait_for_timeout(10300); T(g.is_hidden("#ask") and "10 s" in m() and len(posts())==k,"question ends after 10 s"); g.click("#b-close"); g.wait_for_selector("#ask:visible"); p.dead=True; g.wait_for_selector("body.stale"); T(g.is_hidden("#ask") and g.is_disabled("#b-close") and len(posts())==k+1,"connection lost: question closed, buttons off"); p.dead=False; g.wait_for_selector("body:not(.stale)")
    g.click(".ota summary"); g.set_input_files("#otaf",{"name":"fw.bin","mimeType":"application/octet-stream","buffer":b"x"*3000}); g.fill("#otat",PW); g.click("#otab"); g.wait_for_function("$('otas').textContent.includes('accepted')"); T(posts()[-1][1:]==("/api/ota",PW,{"bytes":3000}) and g.input_value("#otat")=="","firmware update sent, password forgotten"); p.state="CLOSED"; g.fill("#otat",PW); g.click("#otab"); g.wait_for_function("$('otas').textContent.includes('refused: contactor closed')"); T(True,"firmware update refused in words")
    p.state="READY"; g.fill("#cpw",PW); g.evaluate("()=>{pwUsed=Date.now()-3e5;forget()}"); T(g.input_value("#cpw")=="" and "forgotten" in m(),"password forgotten after 5 min unused"); g.reload(); T(g.input_value("#cpw")=="","reload forgets the password"); g.context.close()
def small(b,scn="open",**k):   # a phone with the menu open and the password in
    p.set(scn,**k); g=page(b,390,844); ready(g,False); g.click("#pcb"); g.wait_for_selector("#ctl:visible"); g.fill("#cpw",PW); return g,lambda:g.inner_text("#cmsg").strip()
def asked(g,cmd): g.wait_for_selector(f"#b-{cmd}:enabled"); g.click(f"#b-{cmd}"); g.wait_for_selector("#ask:visible"); return len(posts())
def latch(b):   # two latches: the running pack's fault and the self-test's
    g,m=small(b,fault="E_OC"); k=asked(g,"clear"); s=g.inner_text("#askt"); T("E_OC" in s and " and E_" not in s,"one latch: one code in the question"); T("new 3 s press" in g.inner_text("#asub"),"a clear needs a press that begins after the fault")
    p.st="E_BOOT"; g.wait_for_function("$('acode').textContent==='E_OC and E_BOOT'"); T(g.is_hidden("#ask") and len(posts())==k and "state changed" in m(),"a second latch closes the question, nothing sent")
    p.fault="E_PRE"; p.st="E_X2"; g.wait_for_function("$('acode').textContent==='E_PRE and E_X2'"); T("switching the pack's power off and on" in g.inner_text("#asub") and "press" not in g.inner_text("#asub") and g.is_hidden("#b-clear"),"E_X2 as the second latch: power cycle only"); g.context.close()
def question(b):   # an open question outlives harmless changes, and only those
    seen=lambda s:g.wait_for_function("s=>$('state').textContent===s",arg=s.lower()); g,m=small(b,state="PRECHARGE"); asked(g,"open")
    for s in ("CLOSING","CLOSED","CHARGING","CLOSED"): p.state=s; seen(s); T(g.is_visible("#ask"),"open question stays through "+s)
    k=len(posts()); 
    if g.is_visible("#ask"): g.click("#askyes"); g.wait_for_function("/answered|Refused/.test($('cmsg').textContent)")
    T(p.state=="READY" and posts()[-1][3]["cmd"]=="open" and len(posts())==k+1,"asked during precharge, opened once closed")
    for s,fl in (("OPENING",None),("READY",None),("CLOSED","E_OC")):
        p.fault=None; p.state="CLOSED"; seen("CLOSED"); k=asked(g,"open"); p.state=s; p.fault=fl; seen("FAULT" if fl else s); T(g.is_hidden("#ask") and len(posts())==k and "state changed" in m(),f"open question ends at {fl or s}"); g.is_visible("#ask") and g.click("#askno")
    p.fault=None; p.state="READY"; seen("READY"); k=asked(g,"close"); p.state="PRECHARGE"; seen("PRECHARGE"); T(g.is_hidden("#ask") and len(posts())==k and "state changed" in m(),"a close question ends at any change"); g.is_visible("#ask") and g.click("#askno")
    p.state="READY"; seen("READY"); k=asked(g,"close"); p.freeze=p.up(); g.wait_for_selector("body.stale"); T(g.is_hidden("#ask") and g.is_disabled("#b-close") and len(posts())==k and "connection was lost" in m(),"frozen data: question closed, buttons off"); g.context.close()
def forget(b):   # the password is forgotten; the page's clock is moved by hand
    p.set("open"); g=page(b,390,844); g.clock.install(); g.goto(U); g.clock.run_for(1500); g.click("#pcb"); g.wait_for_selector("#b-close:enabled"); v=lambda:g.input_value("#cpw"); go=g.clock.run_for
    hide=lambda h:g.evaluate("v=>{Object.defineProperty(document,'hidden',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}",h)
    g.fill("#cpw",PW); go(290000); T(v()==PW,"4 min 50 s without use: kept"); go(15000); T(v()=="" and "forgotten" in g.inner_text("#cmsg"),"over 5 min without use: forgotten")
    p.t0-=1000; go(1500); g.wait_for_selector("#b-close:enabled"); g.fill("#cpw",PW); go(200000); p.t0-=1000; go(1500); g.wait_for_selector("#b-close:enabled"); g.click("#b-close"); g.wait_for_selector("#ask:visible"); g.click("#askno"); go(200000); T(v()==PW,"a control action starts the 5 min again")
    g.fill("#cpw",""); g.fill("#cpw",PW); hide(True); go(200000); hide(False); T(v()==PW,"hidden for 3 min 20 s: kept"); g.fill("#cpw",PW); hide(True); go(1000); g.evaluate("()=>{pwUsed=Date.now()+1e9}"); go(290000); T(v()==PW,"hidden 4 min 51 s: kept"); go(15000); T(v()=="","hidden over 5 min: forgotten, whatever the last use")
    hide(False); g.evaluate("()=>{pwUsed=Date.now()+1e9}"); g.fill("#cpw",PW); g.evaluate("()=>{pwUsed=Date.now()+1e9}"); hide(True); g.clock.set_fixed_time(g.evaluate("Date.now()")+400000); T(v()==PW,"asleep: no timer ran yet"); hide(False); T(v()=="","a phone that slept: forgotten on return"); g.context.close()
def restart(b):   # the pack restarts while the page is open
    g,m=small(b); k=asked(g,"close"); p.restart(); g.wait_for_function("L.t<100"); T(g.is_hidden("#ask") and len(posts())==k and "restarted" in m(),"restart in the same state, no outage seen: the question closes, nothing sent"); g.context.close()
    p.set("normal"); g=page(b); ready(g); g.wait_for_function("SEC.rows.length>500"); g.evaluate("zoom(now()-7200,now()-3600)"); T(g.evaluate("view!==null"),"zoomed before the restart"); p.restart(state="CLOSED"); g.wait_for_function("L.t<100"); g.wait_for_timeout(1500); s=g.evaluate("({r:MIN.rows.length,v:view,e:end(SEC),n:now(),t:L.t,p:past.length,rt:$('rt').textContent,k:document.querySelectorAll('#time path').length,o:Date.now()/1000-L.t-off})")
    T(s["r"]<=1 and s["e"]<100 and s["n"]<100,f"no row from before the restart is kept {s}"); T(s["v"] is None and s["p"]==0 and g.is_hidden("#back"),"the zoom into the old history ends"); T("No history yet" in s["rt"] and s["k"]==0,"says that the history starts again: "+s["rt"]); T(abs(s["o"])<3,"clock times follow the new uptime"); T("NaN" not in g.content() and " W out" in g.inner_text("#say").replace("\u00a0"," "),"live values go on")
    g.click("#rg-600"); g.wait_for_function("SEC.rows.length>3&&document.querySelector('#time path[data-row=Current]')"); T(g.evaluate("SEC.rows.length")<100,"the 10 min view fills from the new start"); g.click("#rg-86400"); T("No history yet" in g.inner_text("#rt"),"the day view says why it is still empty: "+g.inner_text("#rt")); g.context.close()
    # a longer outage: the new uptime is already past the old one, only the boot number tells
    p.set("fresh"); g=page(b); ready(g,False); g.click("#rg-600"); g.wait_for_function("SEC.rows.length>3"); a=g.evaluate("SEC.up0"); p.dead=True; g.wait_for_selector("body.stale"); p.restart(300,"CLOSED"); p.dead=False; g.wait_for_selector("body:not(.stale)"); g.wait_for_function("boot===4"); g.wait_for_function("SEC.rows.length>5"); T(a<100 and g.evaluate("SEC.up0")>=300 and g.evaluate("SEC.rows.length>3&&SEC.rows.every(r=>r)"),f"boot number changed: old rows dropped even when the uptime is higher {a} {g.evaluate('[SEC.up0,SEC.rows.length,SEC.rows.filter(r=>!r).length,L.t,hb]')}"); g.context.close()
def light(b):
    p.set("normal"); g=page(b,390,844,color_scheme="dark"); ready(g); T(g.evaluate("getComputedStyle(document.body).backgroundColor")=="rgb(255, 255, 255)" and g.evaluate("getComputedStyle(document.documentElement).colorScheme")=="light","a device in dark mode gets the light page"); g.context.close()
def pointer(b):   # the pointer's time on the axis: what it touches goes whole, and no two texts of the axis overlap
    p.set("gaps")
    for w,h in ((360,640),(390,844),(1280,720)):
        g=page(b,w,h); ready(g); g.locator("#lay").scroll_into_view_if_needed(); bad=[]; hid=0
        for k in range(61):
            q=g.evaluate("""k=>{cur=G.lx+(G.Rr-G.lx)*k/60;point();const B=[...document.querySelectorAll('#time text,#over .at')].filter(t=>+t.getAttribute('y')>G.by&&getComputedStyle(t).display!=='none').map(t=>[t.textContent,t.getBoundingClientRect(),t.getAttribute('y')]),R=[];
              B.forEach((a,i)=>B.slice(i+1).forEach(c=>{if(a[1].left<c[1].right&&a[1].right>c[1].left&&a[1].top+3<c[1].bottom&&a[1].bottom-3>c[1].top)R.push(a[0]+' / '+c[0])}));const at=document.querySelector('#over .at').getBoundingClientRect();
              return{R,cover:[...document.querySelectorAll('#over rect')].filter(r=>+r.getAttribute('y')>G.by).length,hid:[...document.querySelectorAll('#time .ax')].filter(t=>t.style.display==='none').length}}""",k); bad+=q["R"]+["a white patch"]*q["cover"]; hid+=q["hid"]
        T(not bad and hid>0,f"pointer's time at {w} px: no axis text is covered in part {sorted(set(bad))[:6]} {hid}"); g.evaluate("cur=G.x(G.t1-20.6*3600);point()"); g.locator("#time").screenshot(path=OUT+f"pointer-{w}x{h}.png")
        g.evaluate("cur=null;point()"); T(g.evaluate("[...document.querySelectorAll('#time .ax')].every(t=>t.style.display!=='none')"),f"pointer gone at {w} px: every axis time is back"); g.context.close()
def measured(b):   # records whose current or voltage was missing for part of the time (api.md, "Energy not measured")
    t=lambda i:g.inner_text(i).replace("\u00a0"," "); up=lambda r:struct.unpack_from("<IIHHHHH",r); an=lambda:(g.click("#pg-analysis"),g.wait_for_selector("#dys rect",state="attached"))
    hov=lambda i,k,n:(g.locator(i).scroll_into_view_if_needed(),(lambda x:g.mouse.move(x["x"]+44+(k+.5)*(x["width"]-44)/n,x["y"]+100))(g.locator(i).bounding_box()),g.evaluate("i=>$(i).textContent",i[1:]))[2]
    tip=lambda i:g.evaluate("i=>[...$(i).querySelectorAll('text.r')].map(t=>t.textContent).find(s=>s.includes(':'))||''",i)
    p.set("partial"); g=page(b); ready(g); s=t("#rt"); T("at least" in s and "22 of 24 h measured" in s,"day of rows: energy as measured, and for how long: "+s); T("22 of 24 h measured" in t("#hrs-a"),"energy by the hour says it once: "+t("#hrs-a"))
    hov("#hrs",4,25); s=g.evaluate("[...$('hrs').querySelectorAll('text.r')].map(t=>t.textContent).join('|')"); T("not known" in s,"an hour without a voltage is not known, not 0: "+s)
    an(); R=p.records(int(time.time())); X=[up(r) for r in R]; out=sum(x[4] for x in X)/50; full=len(X)-1; lost=300+600+72*600+288*600
    q=g.evaluate("(()=>{const s=g=>REC.reduce((a,r)=>a+g(r),0);return{o:s(r=>r.out),c:s(r=>r.cov),t:s(r=>r.tot),last:REC[REC.length-1].tot,two:REC.filter(r=>r.tot===600&&r.cov===600).length}})()")
    T(abs(q["o"]-out)<.5,f"energy is added as sent, nothing filled in {q} {out}"); T(q["t"]-q["c"]==lost,f"missing time is 5 min, 10 min, half a day and two days; 2 s count as complete {q['t']-q['c']} {lost}"); T(235<=q["last"]<=250,f"the unfinished record spans only up to now {q['last']}")
    a,c=round(q["c"]/3600),round(q["t"]/3600); w=f"{a} of {c} h measured"; s=t("#dys-a"); T("at least" in s and s.count("measured")==1,"days: at least, said once: "+s); T("at least" in t("#pk-a") and "measured" in t("#pk-a"),"peak: at least: "+t("#pk-a")); T(w in t("#pwr-a"),f"power levels: {w}: "+t("#pwr-a")); T("time measured" in t("#typ-a"),"mean power is for the time measured: "+t("#typ-a"))
    h=c-a; T(all(f"Not known for {k} h" in t(i) for i,k in (("#lvl-a",h),("#tmp-a",h))) and "Never seen" in t("#lvl-a"),f"charge and temperature: {h} h not known: "+t("#lvl-a")+" "+t("#tmp-a")); T(abs(g.evaluate("[...$('lvl').querySelectorAll('rect')].length&&REC.filter(r=>r.cov&&r.soc!=null).reduce((s,r)=>s+r.cov,0)")-q["c"])<700,"hours not known are in no bar")
    D=g.evaluate("DAY.map((d,k)=>({k,c:d.cov,t:d.tot,o:d.out,pk:d.pk,g:d.s.filter(v=>v).length}))"); no=[d["k"] for d in D if d["t"] and not d["c"]]; some=[d for d in D if 0<d["c"]<d["t"]]; ok=[d for d in D if d["c"] and d["c"]==d["t"]]; T(len(some)>=2 and len(ok)>=5,f"the test has incomplete and complete days {len(some)} {len(ok)}")
    d=max(some,key=lambda d:d["t"]-d["c"]); g.evaluate("k=>{DAY[k].out=DAY[k].pk=0;day=null;day=k;byday()}",d["k"]); T("no load seen" in tip("pk") and " 0 W" not in tip("pk"),"an incomplete day without a load: no \"at least 0 W\": "+tip("pk")); g.evaluate("k=>{DAY[k].pk=40;day=null}",d["k"]); g.evaluate("k=>{day=k;byday()}",d["k"]); s=t("#rid-a"); T("under 1 Wh out seen" in s and "at least 0 " not in s+tip("dys") and "measured" in s and "under 1 Wh out seen, at least" in tip("dys") and "at least" in tip("pk"),f"an incomplete day says so: {s} | {tip('dys')} | {tip('pk')}"); g.screenshot(path=OUT+"partial-day-1280x720.png",full_page=True)
    q=g.evaluate("[0,12,99,100,1234].map(kwh)"); T(q==["0 Wh","12 Wh","99 Wh","0.1 kWh","1.2 kWh"],f"below 0.1 kWh in Wh {q}");
    g.evaluate("for(const r of REC)r.out/=50;anal()"); d=max(some,key=lambda d:d["o"]); g.evaluate("k=>{day=k;byday()}",d["k"]); s=t("#rid-a"); T(re.search(r"at least [1-9]\d? Wh out",s) and re.search(r"at least [1-9]\d? Wh out",tip("dys")),f"a day with little energy says how many Wh: {s} | {tip('dys')}"); T(re.search(r"at least [1-9]\d? Wh out",t("#dys-a")),"the average too: "+t("#dys-a")); g.evaluate("for(const r of REC)r.out*=50;anal()")
    d=ok[1]; hov("#dys",d["k"],14); s=t("#rid-a"); T("least" not in s and "measured" not in s and "least" not in tip("dys")+tip("pk"),f"a complete day gets no extra text: {s}")
    T(g.evaluate("(()=>{const r=REC.filter(r=>r.cov===300&&r.tot===600);return r.length===1})()"),"one half-measured record"); z=g.evaluate("(()=>{const r=REC.find(r=>r.cov===300),m=r.ux+300,d=DAY[dnum(m)-today()+13],k=Math.floor((m+tz(m))%86400/600);return[d.s[k],r.out*12,d.s[k][0]*3600/d.s[k][1],r.out*6]})()"); T(abs(z[1]-z[2])<.01,f"mean power over the measured 5 min, not the 10 {z}")
    ZL="""([i,k,n])=>{const e=$(i),w=e.parentElement.clientWidth,bw=(w-44)/n,x=44+(k+.5)*bw;return[...e.querySelectorAll('line[stroke="#161616"]')].some(l=>+l.getAttribute('x1')<x&&+l.getAttribute('x2')>x)}"""
    z=[d for d in ok if d["o"]==0 and d["pk"]==0 and d["g"]==144]; T(len(z)>=1,"the test has a day of truly 0 W"); 
    if z: k=z[0]["k"]; hov("#dys",k,14); s=t("#rid-a"); T(": 0 Wh out" in s and "least" not in s and ": 0 Wh out" in tip("dys") and " 0 W" in tip("pk") and g.evaluate(ZL,["dys",k,14]),f"truly 0 W is 0, with its line: {s} | {tip('dys')} | {tip('pk')}")
    T(len(no)>=1,"the test has a day with nothing measured"); 
    if no: T(not g.evaluate(ZL,["dys",no[0],14]) and not g.evaluate(ZL,["pk",no[0],14]) and D[no[0]]["g"]==0,"a day with nothing measured has no zero line, no bar and no curve")
    g.context.close(); p.set("half"); g=page(b,360,640); ready(g); an(); s=t("#rid-a"); T("at least" in s and all("of" in t(i) for i in("#dys-a","#pwr-a")),"every record half measured: "+s+" "+t("#dys-a")); cut=g.evaluate("[...document.querySelectorAll('svg text')].filter(t=>{const r=t.getBoundingClientRect();return r.width&&(r.left<0||r.right>innerWidth+1)}).map(t=>t.textContent)"); T(not cut,f"phone: no label cut off {cut}")
    o=g.evaluate("(()=>{const r=$('dys').querySelector('text.r:last-of-type');const T=[...$('dys').querySelectorAll('text')],u=T.find(t=>t.textContent==='kWh').getBoundingClientRect(),q=T.find(t=>t.textContent.includes('at least')).getBoundingClientRect();return q.left-u.right})()"); T(o>=0,f"phone: the day's text clears the unit {o}"); g.screenshot(path=OUT+"half-360x640.png",full_page=True); g.context.close()
PARTS=dict(pointer=pointer,measured=measured,data=data,states=states,control=control,latch=latch,question=question,forget=forget,restart=restart,light=light)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for k,fn in PARTS.items():
        if not PART or k in PART.split(","):
            try: fn(b)
            except Exception as e: T(False,f"{k} stopped: {str(e)[:700]} line {e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else 0}")
    b.close()
T(not errs,f"script errors: {len(errs)} {errs[:4]}"); print(PART or "all",n,"checks,",bad,"failures"); sys.exit(bad>0)
