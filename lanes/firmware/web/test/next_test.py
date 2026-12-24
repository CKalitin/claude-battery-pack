"""Checks of dashboard/next.html against the pretend pack of next_server.py. Run: python3 next_test.py [screenshot folder] [part], part = data, states or control (default: all three, one after another)."""
import json, os, sys, tempfile
from next_server import *
from playwright.sync_api import sync_playwright
OUT=os.path.join(sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp(),""); PART=sys.argv[2] if len(sys.argv)>2 else ""; os.makedirs(OUT,exist_ok=True)
p=Pack(); U=serve(p); n=bad=0; errs=[]
def T(c,m):
    global n,bad; n+=1
    if not c: bad+=1; print("FAIL",m,flush=True)
def page(b,w=1280,h=720,**k):
    c=b.new_context(viewport={"width":w,"height":h},color_scheme="light",timezone_id="America/Vancouver",reduced_motion="reduce",**k); g=c.new_page(); g.set_default_timeout(20000)
    g.on("pageerror",lambda e:errs.append(f"{w}: {e}")); g.on("dialog",lambda d:(errs.append("dialog"),d.dismiss())); g.on("request",lambda r:r.url.startswith(U) or errs.append("outside request "+r.url)); g.on("console",lambda m:errs.append(f"{w}: {m.text}") if m.type=="error" and not any(q in m.text for q in("401","409","503","ERR_")) else None); return g
def ready(g,hist=True):
    g.goto(U); g.wait_for_function("()=>L!==null"); 
    if hist: g.wait_for_selector("#time path[data-row=Current]",state="attached")
posts=lambda:[x for x in p.log if x[0]=="POST"]
# every height drawn for a row, turned back into a value on the same scale, next to the levels the pack sent
DRAWN="""([row,k,allowed])=>{const m=G.M[k],ok=[...new Set(allowed.map(v=>m.yy(v).toFixed(1)))].map(Number),out=[];let c=0;
 for(const q of document.querySelectorAll(`#time path[data-row="${row}"]`)){let y=null;for(const t of q.getAttribute('d').matchAll(/([MLH])([-\\d.]+)(?: ([-\\d.]+))?/g)){if(t[1]!=='H')y=+t[3];c++;if(!ok.some(v=>Math.abs(v-y)<=.11))out.push(y)}}
 const seen=new Set([...document.querySelectorAll(`#time path[data-row="${row}"]`)].flatMap(q=>[...q.getAttribute('d').matchAll(/[ML][-\\d.]+ ([-\\d.]+)/g)].map(t=>t[1])));return{c,wrong:out.slice(0,5),nw:out.length,missing:ok.filter(y=>![...seen].some(s=>Math.abs(s-y)<=.11)).length}}"""
def levels(rows,col):   # what the rows really hold: no mean of a switching row
    A=[]
    for r in rows:
        if r[2]==NO: continue
        for h in ((0,1) if r[5] else (0,)):
            i=r[2+h]/10; v=r[6+4*h:10+4*h]
            if col=="Current": A.append(i)
            elif NO not in v: A.append(sum(v)/1000*(i if col=="Power" else 1))
    return A
def data(b):
    p.set("normal"); g=page(b); ready(g); rows=p.rows(86400)[1]; dense=[r for r in rows if r[5]>1]; T(len(rows)==1440 and len(dense)>100,"the test day has crowded minutes")
    T(g.evaluate("MIN.rows.length")>=1440 and g.evaluate("r=>r.every((q,k)=>q.every((v,j)=>MIN.rows[k][j]===v))",rows[:-1]),"rows read exactly as sent")
    for k,col in ((1,"Power"),(2,"Current"),(3,"Voltage")):
        d=g.evaluate(DRAWN,[col,k,levels(rows,col)]); T(d["c"]>300 and d["nw"]==0,f"{col}: every drawn level was recorded {d}"); T(d["missing"]==0,f"{col}: every recorded level is drawn {d}")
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
    g.locator("#dys").hover(position={"x":300,"y":120}); T("kWh out" in g.evaluate("$('dys').textContent"),"day bars answer the pointer"); g.context.close()
def states(b):
    for w,h in ((1280,720),(1920,1080),(390,844),(360,640),(844,390),(768,1024)):
        p.set("normal"); g=page(b,w,h); ready(g); g.wait_for_timeout(250); T(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),f"{w}x{h} no sideways scroll"); r=g.evaluate("(()=>{const a=$('pack').getBoundingClientRect(),s=$('say').getBoundingClientRect();return[a.bottom,a.left,a.right,s.right,s.bottom,s.left]})()"); T(r[0]<=h+1 and r[1]>=0 and r[2]<=w+1 and r[3]<=w,f"{w}x{h} pack and summary fit the first screen {r}")
        cut=g.evaluate("[...document.querySelectorAll('svg text')].filter(t=>{const r=t.getBoundingClientRect();return r.width&&(r.left<-1||r.right>innerWidth+1)}).map(t=>t.textContent)"); T(not cut,f"{w}x{h} no label cut off {cut}"); g.screenshot(path=OUT+f"first-{w}x{h}.png"); g.screenshot(path=OUT+f"live-{w}x{h}.png",full_page=True)
        g.click("#pg-analysis"); g.wait_for_selector("#dys rect",state="attached"); T(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),f"{w}x{h} analysis no sideways scroll"); g.screenshot(path=OUT+f"analysis-{w}x{h}.png",full_page=True); g.context.close()
    p.set("gaps"); g=page(b); ready(g); a=g.evaluate("""()=>{const [a,b]=[G.x(7200+3*3600+90),G.x(7200+4.2*3600-90)];let hit=0;for(const q of document.querySelectorAll('#time path[data-row]')){let x=null;for(const t of q.getAttribute('d').matchAll(/([MLH])([-\\d.]+)/g)){const X=+t[2];if(t[1]!=='M'&&Math.max(x,X)>a&&Math.min(x,X)<b)hit++;x=X}}return hit}"""); T(a==0,"nothing drawn across a gap"); T("no data" in g.evaluate("$('time').textContent"),"the gap is named"); g.locator("#lay").scroll_into_view_if_needed(); bx=g.locator("#lay").bounding_box(); g.mouse.move(bx["x"]+g.evaluate("G.x(7200+3.6*3600)"),bx["y"]+200); T(g.evaluate("$('over').textContent").count("no data")>=5,"pointer in a gap says no data"); g.screenshot(path=OUT+"gaps-1280x720.png",full_page=True); g.context.close()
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
        g.fill("#cpw",PW); g.click("#b-close"); ask(); T("become live" in g.inner_text("#ask") and p.state=="READY" and g.evaluate("document.activeElement.id")=="askno",tag+" asks first, focus on Cancel"); g.screenshot(path=OUT+f"ask-{w}x{h}.png"); T(g.evaluate("(()=>{const r=$('menu').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight+1})()"),tag+" menu fits")
        k=len(posts()); g.click("#askno"); g.wait_for_timeout(200); T(len(posts())==k and p.state=="READY",tag+" cancel sends nothing"); g.click("#b-close"); ask(); g.keyboard.press("Escape"); T(g.is_hidden("#ask") and g.is_visible("#menu"),tag+" Escape cancels the question")
        g.click("#b-close"); ask(); k=len(posts()); g.click("#pcb"); T(g.is_hidden("#menu") and g.is_hidden("#ask") and len(posts())==k,tag+" closing the menu drops the question"); g.click("#pcb")
        g.click("#b-close"); ask(); g.click("#askyes"); g.wait_for_selector("#b-open:enabled"); T(p.state=="CLOSED" and "precharge started" in m(),tag+" closed"); g.click("#b-open"); ask(); p.state="CHARGING"; g.wait_for_timeout(1300); T(g.is_visible("#ask"),tag+" charging starts: question stays"); g.click("#askyes"); g.wait_for_selector("#b-close:enabled"); T(p.state=="READY",tag+" opened")
        g.click("#b-close"); ask(); p.fault="E_OC"; p.st="E_BOOT"; g.wait_for_selector("#b-clear:visible"); T(g.is_hidden("#ask") and "state changed" in m(),tag+" a new fault closes the question"); g.click("#b-clear"); ask(); T("E_OC and E_BOOT" in g.inner_text("#ask") and posts()[-1][3]=={"cmd":"clear","seen":"E_OC-E_BOOT"},tag+" clear names both faults"); g.screenshot(path=OUT+f"fault-{w}x{h}.png"); g.click("#askyes"); g.wait_for_selector("#b-close:enabled"); T(p.fault is None and p.state=="READY",tag+" cleared, not closed")
        T(all(PW not in x[1] and PW not in json.dumps(x[3]) for x in p.log) and g.evaluate("localStorage.length+sessionStorage.length")==0 and PW not in g.url,tag+" password only in the header"); g.context.close()
    p.set("open",fault="E_X2"); g=page(b,390,844); ready(g); g.click("#pcb"); T(g.is_hidden("#b-clear") and "switching" in g.inner_text("#asub"),"E_X2: no clear button"); g.fill("#cpw",PW)
    p.fault="<img src=x onerror=alert(1)>"; p.evil="<img src=x onerror=alert(2)>"; g.wait_for_selector("#b-clear:visible"); g.click("#b-clear"); g.wait_for_function("$('cmsg').textContent.startsWith('Refused')"); T("<img" in m() and g.locator("img").count()==0,"refusal and fault shown as text")
    p.set("open",ctl=False); g.wait_for_selector("#ctl",state="hidden"); T("off in this firmware" in m(),"control off: buttons gone"); p.set("open",why="a self-test is running"); g.wait_for_selector("#ctl:visible"); T(g.is_disabled("#b-close") and "Not now: a self-test" in m(),"reason shown")
    p.set("open"); g.wait_for_selector("#b-close:enabled"); g.click("#b-close"); g.wait_for_selector("#ask:visible"); k=len(posts()); p.drop=True; g.click("#askyes"); g.wait_for_function("$('cmsg').textContent.includes('not known')"); g.wait_for_timeout(1500); T(len(posts())==k+1,"lost answer: says not known, no retry"); p.drop=False
    g.click("#b-close"); g.wait_for_selector("#ask:visible"); k=len(posts()); g.wait_for_timeout(10300); T(g.is_hidden("#ask") and "10 s" in m() and len(posts())==k,"question ends after 10 s"); g.click("#b-close"); g.wait_for_selector("#ask:visible"); p.dead=True; g.wait_for_selector("body.stale"); T(g.is_hidden("#ask") and g.is_disabled("#b-close") and len(posts())==k+1,"connection lost: question closed, buttons off"); p.dead=False; g.wait_for_selector("body:not(.stale)")
    g.click(".ota summary"); g.set_input_files("#otaf",{"name":"fw.bin","mimeType":"application/octet-stream","buffer":b"x"*3000}); g.fill("#otat",PW); g.click("#otab"); g.wait_for_function("$('otas').textContent.includes('accepted')"); T(posts()[-1][1:]==("/api/ota",PW,{"bytes":3000}) and g.input_value("#otat")=="","firmware update sent, password forgotten"); p.state="CLOSED"; g.fill("#otat",PW); g.click("#otab"); g.wait_for_function("$('otas').textContent.includes('refused: contactor closed')"); T(True,"firmware update refused in words")
    p.state="READY"; g.fill("#cpw",PW); g.evaluate("()=>{pwUsed=Date.now()-3e5;forget()}"); T(g.input_value("#cpw")=="" and "forgotten" in m(),"password forgotten after 5 min unused"); g.reload(); T(g.input_value("#cpw")=="","reload forgets the password"); g.context.close()
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for k,fn in (("data",data),("states",states),("control",control)):
        if PART in("",k):
            try: fn(b)
            except Exception as e: T(False,f"{k} stopped: {str(e)[:700]} line {e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else 0}")
    b.close()
T(not errs,f"script errors: {len(errs)} {errs[:4]}"); print(PART or "all",n,"checks,",bad,"failures"); sys.exit(bad>0)
