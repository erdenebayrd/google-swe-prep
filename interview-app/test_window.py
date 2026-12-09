import asyncio, json, sys
from testenv import HERE, url, chrome
from playwright.async_api import async_playwright
src=(HERE/"test_harness.py").read_text(encoding="utf-8")
ns={}
exec(src.split("FAIL=[]")[0],ns)   # rebuilds l.html from the current index.html
base=open('l.html').read()
DESK='''const caps={sample,files,dictation};
const _ls=k=>{try{return JSON.parse(localStorage.getItem(k)||"{}")}catch(e){return {}}};
window.__setCalls=()=>+(localStorage.getItem("__setCalls")||0);
caps.desktop={install:{state:async()=>"installed"},
  window:{getOptions:async()=>({options:_ls("__saved"),applied:_ls("__applied")}),
    setOptions:async o=>{localStorage.setItem("__setCalls",window.__setCalls()+1);const mode=localStorage.getItem("__mode")||"apply";
      if(mode!=="loop")localStorage.setItem("__saved",JSON.stringify(o));
      if(mode==="apply"){localStorage.setItem("__applied",JSON.stringify(o));return {applied:"now",reloading:true,options:o}}
      return {applied:"next_open",reloading:false,options:o}}},
  app:{dock:{setIcon:async u=>{window.__icon=u;return {written:true}}}}};'''
assert "const caps={sample,files,dictation};" in base
open('l_desk.html','w').write(base.replace("const caps={sample,files,dictation};",DESK))
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
WIN={"titleBarStyle":"default","movable":True,"resizable":True,"minimizable":True,"maximizable":True,"fullscreenable":True,"minWidth":600,"minHeight":480}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**chrome())
        for mode in ["apply","next_open","loop"]:
            print(f"\n== installed app window, platform mode: {mode} ==")
            ctx=await b.new_context(viewport={"width":1100,"height":760});pg=await ctx.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.clock.install();await pg.goto(url("l_desk.html"))
            await pg.evaluate(f"localStorage.clear();sessionStorage.clear();localStorage.setItem('__mode','{mode}')")
            await pg.reload();await pg.clock.run_for(800)
            calls=await pg.evaluate("window.__setCalls()")
            saved=await pg.evaluate("JSON.parse(localStorage.getItem('__saved')||'null')")
            check("first open: window options set once to a normal Mac window",calls==1,calls)
            if mode!="loop": check("options: standard title bar, movable, resizable, full screen allowed, no fixed size",saved==WIN,saved)
            icon=await pg.evaluate("window.__icon||''")
            check("app icon set (PNG under 256 KB)",icon.startswith("data:image/png;base64,") and len(icon)*3/4<256*1024,len(icon))
            note=await pg.is_visible("#winNote")
            check("quit-and-reopen note only when the change waits for the next open",note==(mode!="apply"),await pg.text_content("#winNote"))
            for i in range(4):
                await pg.reload();await pg.clock.run_for(800)
            calls2=await pg.evaluate("window.__setCalls()")
            check("reopening never sets the options again in a loop",calls2==(1 if mode!="loop" else 2),calls2)
            if mode=="next_open": check("note still shown until the app is reopened",await pg.is_visible("#winNote"))
            check("no page errors",not errs,errs)
            await ctx.close()

        print("\n== full screen button (any view) ==")
        ctx=await b.new_context(viewport={"width":1100,"height":760});pg=await ctx.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.clock.install();await pg.goto(url("l.html"));await pg.clock.run_for(600)
        check("no desktop API: nothing breaks, no note",not await pg.is_visible("#winNote") and not errs,errs)
        check("Full screen button on the home screen",await pg.is_visible("#fsHome") and (await pg.text_content("#fsHome")).strip()=="Full screen")
        await pg.click("#fsHome");await pg.wait_for_timeout(300)
        check("click goes full screen",await pg.evaluate("!!document.fullscreenElement"))
        check("button turns into Exit full screen",(await pg.text_content("#fsHome")).strip()=="Exit full screen")
        await pg.screenshot(path="fs_home.png")
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        check("Full screen button in the call bar, still full screen in the room",await pg.is_visible("#fsRoom") and await pg.get_attribute("#fsRoom","title")=="Exit full screen" and await pg.evaluate("!!document.fullscreenElement"))
        await pg.screenshot(path="fs_room.png")
        await pg.click("#fsRoom");await pg.wait_for_timeout(300)
        check("call-bar button leaves full screen, interview keeps going",not await pg.evaluate("!!document.fullscreenElement") and await pg.is_visible("#room"))
        await pg.set_viewport_size({"width":390,"height":760});await pg.clock.run_for(100);await pg.screenshot(path="fs_room_phone.png")
        check("no page errors",not errs,errs)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
sys.exit(1 if FAIL else 0)
