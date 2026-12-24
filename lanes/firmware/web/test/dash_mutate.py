"""Shows that the checks of dash_test.py can fail: each fault below is planted in a temporary copy of the page, and the named check must then fail.
Run: python3 dash_mutate.py [name part]. Two browsers at once; about 12 minutes."""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=open(os.path.join(HERE,"../dashboard/index.html")).read()
M=[   # part, check that must fail (start of its text), old text, new text
("pointer","pointer's time at 360",'q>bb.x?"none":""','q>bb.x?"":""'),
("pointer","pointer gone at","e.style.display=bb&&p<bb.x+bb.width&&q>bb.x?\"none\":\"\";","if(bb&&p<bb.x+bb.width&&q>bb.x)e.style.display=\"none\";"),
("measured","a day with little energy","kwh=v=>v<100?","kwh=v=>v<0?"),
("measured","an incomplete day says so",'l&&o<.5?"under 1 Wh out seen":',""),
("measured","an incomplete day without a load",'DAY[k].pk?"at least ":"no load seen"','"at least 0 W"'),
("measured","the average too","On average ${used(sum(w,q=>q.out)/w.length,dq)}","On average at least ${f(sum(w,q=>q.out)/w.length/1000,1)} kWh out"),
("measured","day of rows: energy",'${sh?"at least ":""}${wh(E[0])}','${wh(E[0])}'),
("measured","energy by the hour says",'+(sh?` At least this much: ${part(all,t1-t0)}.`:"")',''),
("measured","an hour without a voltage","v=Array(c).fill(null)","v=Array(c).fill(0)"),
("measured","energy is added as sent",'out:d.getUint16(o+12,true)/50,','out:d.getUint16(o+12,true)/50*(c?tot/c:1),'),
("measured","missing time is 5 min","tot-c<=2?tot:c","c"),
("measured","the unfinished record","tot=k===n-1&&","tot=k===n&&"),
("measured","an incomplete day without charging",'l&&i<.5?"under 1 Wh in seen":',''),
("measured","days: at least","used(sum(w,q=>q.out)/w.length,dq)","used(sum(w,q=>q.out)/w.length,false)"),
("measured","peak: at least",'pt=(dq=tt>cv)?`, ${part(cv,tt)}`:""','pt=(dq=tt>cv,"")'),
("measured","charge and temperature:","tt+=r.tot;if(q==null","tt+=r.cov;if(q==null"),
("measured","an incomplete day says so","const lacks=q=>q.tot>q.cov","const lacks=q=>false"),
("measured","a complete day gets no extra","const lacks=q=>q.tot>q.cov","const lacks=q=>true"),
("measured","mean power over the measured 5 min","o[1]+r.cov]","o[1]+r.tot]"),
("measured","truly 0 W is 0","kn=g=>q=>q.cov||!q.tot?g(q):null","kn=g=>q=>q.cov?g(q)||null:null"),
("measured","a day with nothing measured has","kn=g=>q=>q.cov||!q.tot?g(q):null","kn=g=>q=>g(q)"),
("weld","390 weld warning: headline",'if(stuck(d))O.push("the output is live");\n  else if(d.fault)','if(d.fault)'),
("weld","390 E_WELD: drawing",'hot?"live":"off"','"off"'),
("weld","390 E_X2: drawing",'hot?"commanded open":tri','tri'),
("weld","390 E_WELD: banner",'stuck(d)?`. The output is LIVE','false?`. The output is LIVE'),
("weld","390 weld warning: banner",'else if(stuck(d))banner','else if(false)banner'),
("weld","live output and failed self-test",'else if(stuck(d))banner','else if(stuck(d)&&d.selftest.state!=="fail")banner'),
("weld","live output and failed self-test",'...(d.selftest&&d.selftest.state==="fail"?','...(false?'),
("weld","clear question E_WELD",'c.includes("E_WELD")','false'),
("weld","clear question E_OC E_WELD",'c.includes("E_WELD")','c==="E_WELD"'),
("weld","clear question E_OC None",'c.includes("E_WELD")','true'),
("weld","390 weld warning: after",'old.${stuck(L)?','old.${false?'),
("weld","closed: as before",'d.output_live===true&&d.contactor===false','d.output_live===true'),
("weld","another fault: as before",'d.output_live===true&&d.contactor===false','d.contactor===false'),
("latch","one latch: one code","filter(Boolean), seen","concat(\"x and E_BOOT\"), seen"),
("latch","a clear needs a press","a new 3 s press","a 3 s press"),
("latch","a second latch closes",'"")) + "/" + fc.seen;','"")) + "/" + !!fault;'),
("latch","E_X2 as the second",'both.list.includes("E_X2")','both.list[0]==="E_X2"'),
("question","open question stays through CLOSING",'"PRECHARGE", "CLOSING", ','"PRECHARGE", '),
("question","open question stays through CHARGING",'"CLOSED", "CHARGING"]','"CLOSED"]'),
("question","asked during precharge, opened",'post("/api/control/confirm", {cmd, code})','post("/api/control/arm", {cmd, seen: "x"})'),
("question","open question ends at OPENING",'"CLOSED", "CHARGING"]','"CLOSED", "CHARGING", "OPENING"]'),
("question","open question ends at READY",'"CLOSED", "CHARGING"]','"CLOSED", "CHARGING", "READY"]'),
("question","open question ends at E_OC",'"CLOSED", "CHARGING"]','"CLOSED", "CHARGING", "FAULT"]'),
("question","a close question ends",": key === now.key",": true"),
("question","frozen data",'if(ask)endAsk("The connection was lost, so nothing was sent.");',''),
("forget","4 min 50 s","FORGET_MS = 300000","FORGET_MS = 280000"),
("forget","over 5 min without use","now - pwUsed >= FORGET_MS || ",""),
("forget","a control action starts",'pwUsed = Date.now();\n  const key',"const key"),
("forget","hidden for 3 min 20 s","now - hiddenAt >= FORGET_MS","now - hiddenAt >= 190000"),
("forget","hidden 4 min 51 s","now - hiddenAt >= FORGET_MS","now - hiddenAt >= 280000"),
("forget","hidden over 5 min"," || (hiddenAt && now - hiddenAt >= FORGET_MS)",""),
("forget","a phone that slept","() => { forget(); hiddenAt","() => { hiddenAt"),
("restart","restart in the same state",'if(ask)endAsk("The pack restarted, so nothing was sent. Look again.")',''),
("restart","no row from before","{SEC=mk(1,600);MIN=mk(60,1440);boot=null;","{boot=null;"),
("restart","the zoom into the old","view=cur=sel=null;past.length=0;minAt","minAt"),
("restart","the day view says why",'histWhy=MIN.rows.length?"":','histWhy=MIN.rows.length||SEC.rows.length?"":'),
("restart","clock times follow",("off=Date.now()/1000-up;","if(Math.abs(o-off)>3)off=o;"),("","if(Math.abs(o-off)>3&&off>Date.now()/1000-60)off=o;")),
("restart","boot number changed","x.boot!==boot||",""),
("restart","same boot number, uptime falls: old rows dropped (a","||x.up<was-1",""),
("restart","same boot number, uptime falls: old rows dropped (l","d.t<lastT-1,first","false,first"),
("states","390 recording stopped","recStop=x.up0===1","recStop=false"),
("states","recording works","recStop=x.up0===1","recStop=true"),
("light","a device in dark mode","color-scheme:light;","color-scheme:light dark;"),
("data","pair 1:","return c.map(v=>v-m)","return c.map(v=>v-c[1])"),
("data","pair 3:","return c.map(v=>v-m)","return[c[0]-m,c[1]-m,c[3]-m,c[2]-m]"),
("data","temperature 2:","[15,16,17,18,19].map(k=>r[k]===NO?null:r[k]/10)","[15,15,17,18,19].map(k=>r[k]===NO?null:r[k]/10)"),
("data","temperature 5:","[15,16,17,18,19].map(k=>r[k]===NO?null:r[k]/10)","[15,16,17,18,19].map(k=>r[k]===NO?null:k===19?(r[k]+r[k-1])/20:r[k]/10)"),
("data","charge:","r[14]===NO?null:[r[14]/10]),all","r[14]===NO?null:[Math.round(r[14]/10)]),all"),
("data","day bars answer","kWh out, ${f(neg[k],1)} kWh in`","kWh out, ${f(neg[k],1)} in`"),
("control","390 password only in the header",'if (!$("cpw").value) {','document.cookie = "a=1"; if (!$("cpw").value) {'),
("control","390 question open: no sideways",".ask{",".ask{width:900px;"),
("control","fault code in the question",'$("askt").textContent = t(code)','$("askt").innerHTML = t(code)'),
("control","lost answer",'await post("/api/control/confirm", {cmd, code}); msg(','await post("/api/control/confirm", {cmd, code}).catch(() => post("/api/control/confirm", {cmd, code})); msg('),
("last","390 last fault: one line",'$("last").hidden=!lastFault(d);',''),
("last","a latched fault: only","x=d&&!d.fault&&d.last_fault","x=d&&d.last_fault"),
("last","390 last fault: also in the close question",'(lastFault(L) && lastFault(L) + " ") + ',''),
("last","390 last fault: not in the open question",'open: ["Open the contactor?", () => ','open: ["Open the contactor?", () => "Last fault. " + '),
("last","1280 last fault: the line and the pack",'-(lh&&lh+12)',""),
("last","last fault shown as text",'$("last").textContent=lastFault(d)','$("last").innerHTML=lastFault(d)'),
("last","last fault without advice",'x.text?` ${x.text}.`:""','` ${x.text}.`'),
]
def run(m):
    part,want,a,b=m
    if isinstance(a,str): a,b=(a,),(b,)
    if any(q not in SRC for q in a): return m,"the text to change is not in the page"
    with tempfile.TemporaryDirectory() as d:
        f=os.path.join(d,"page.html"); s=SRC
        for q,z in zip(a,b): s=s.replace(q,z)
        open(f,"w").write(s); o=subprocess.run([sys.executable,os.path.join(HERE,"dash_test.py"),d,part],env={**os.environ,"DASH_PAGE":f},capture_output=True,text=True,timeout=400).stdout
    return m,"" if any(l.startswith("FAIL "+want) for l in o.splitlines()) else "NOT CAUGHT: "+o[-300:]
todo=[m for m in M if len(sys.argv)<2 or sys.argv[1] in m[0]+" "+m[1]]; bad=0
with ThreadPoolExecutor(2) as ex:
    for m,e in ex.map(run,todo): bad+=bool(e); print("ok  " if not e else "MISS",m[0]+":",m[1],e,flush=True)
print(len(todo),"planted faults,",len(todo)-bad,"caught"); sys.exit(bad>0)
