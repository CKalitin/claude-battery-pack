from playwright.sync_api import sync_playwright
import os, sys
S=os.path.join(os.path.abspath(sys.argv[1]),""); bad=0   # folder holding the built index.html
def T(c,m):
    global bad
    if not c: bad+=1; print("FAIL",m)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,h in ((390,844),(1280,900)):
        g=b.new_context(viewport={"width":w,"height":h},color_scheme="light").new_page(); errs=[]; g.on("pageerror",lambda e:errs.append(str(e)))
        g.goto("file://"+S+"index.html"); st=lambda: g.inner_text("#state").lower(); cm=lambda: g.inner_text("#cmsg"); a=lambda x:g.click(f'.demo [data-a="{x}"]'); t=lambda x:g.click(f'.demo [data-t="{x}"]')
        def wait(s): 
            try: g.wait_for_function("s=>document.getElementById('state').textContent.toLowerCase()===s",arg=s,timeout=9000)
            except Exception: T(False,f"{w}: wanted {s}, got {st()} / {cm()}")
        def do(c,yes=True):
            g.wait_for_selector(f"#b-{c}:enabled",timeout=5000); g.click("#b-"+c); g.wait_for_selector("#ask:visible",timeout=3000)
            if yes: g.click("#askyes")
        wait("ready"); g.screenshot(path=S+f"ready-{w}.png",full_page=True)
        g.fill("#cpw","nope"); g.click("#b-close"); g.wait_for_timeout(400); T("wrong password" in cm(),"wrong pw: "+cm())
        g.fill("#cpw","demo"); t("held"); g.wait_for_timeout(1400); T(g.is_disabled("#b-close"),"held blocks close"); t("held")
        do("close"); wait("precharge"); do("open",False); wait("closed"); T(g.is_visible("#ask"),"open question survives closing"); g.click("#askyes"); wait("ready")
        do("close"); wait("closed"); t("load"); g.wait_for_timeout(1500); T(float(g.inner_text("#pw"))>200,"load power"); t("ac"); wait("charging"); a("two"); wait("fault")
        do("clear",False); T("E_OC and E_BOOT" in g.inner_text("#askt"),"both codes"); g.screenshot(path=S+f"clear-{w}.png",full_page=True); g.click("#askyes"); wait("boot_test"); wait("ready"); t("ac")
        a("E_BQ"); wait("fault"); g.wait_for_selector("#b-clear:enabled"); g.click("#b-clear"); g.wait_for_timeout(500); T("3.00 V" in cm(),"low cell refuse: "+cm()); t("ac"); g.wait_for_timeout(1200); do("clear"); wait("boot_test")
        a("E_X2"); wait("fault"); T(g.is_hidden("#b-clear"),"X2 no clear"); a("reset"); wait("ready"); a("short"); wait("closed"); t("wifi"); wait("no data"); t("wifi"); wait("closed")
        T(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),f"{w} overflow"); T(not errs,str(errs))
    b.close()
print("demo test:",bad,"failures")
