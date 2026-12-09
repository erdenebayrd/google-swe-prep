import asyncio, sys
from testenv import HERE, url, chrome
from playwright.async_api import async_playwright
src=(HERE/"test_harness.py").read_text(encoding="utf-8")
ns={}
exec(src.split("FAIL=[]")[0],ns)   # rebuilds l.html from the current index.html
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
async def newpage(b,scheme="light",w=1280,h=820):
    pg=await b.new_page(viewport={"width":w,"height":h},color_scheme=scheme)
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.clock.install();await pg.goto(url("l.html"));await pg.clock.run_for(600)
    return pg,errs
async def val(pg): return await pg.input_value("#code")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**chrome())
        print("== coding round: the shared doc is a plain code pad ==")
        pg,errs=await newpage(b,"dark")
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(2400);await pg.wait_for_timeout(1800)
        check("doc is the white pad, even in dark mode",await pg.evaluate("document.getElementById('doc').classList.contains('padded')") and await pg.evaluate("getComputedStyle(document.getElementById('pad')).backgroundColor")=="rgb(255, 255, 255)")
        check("no hint text or placeholder in the pad",await pg.text_content("#docHint")=="" and await pg.get_attribute("#code","placeholder")=="")
        check("language menu shows, Python by default",await pg.is_visible("#lang") and await pg.input_value("#lang")=="python")
        iname=(await pg.text_content("#iname")).split(" ·")[0]
        check("interviewer's initial shown as in the doc",await pg.text_content("#peerI")==iname[0],(await pg.text_content("#peerI"),iname))
        hl=await pg.inner_html("#hl")
        head=hl.split("-"*40)[0]
        check("pasted problem stays plain text (no colouring)","<span" not in head and head.startswith("PROBLEM"),head[:80])
        check("spell check, autocorrect and autocomplete off",await pg.evaluate("(c=>c.spellcheck===false&&c.getAttribute('autocorrect')==='off'&&c.getAttribute('autocomplete')==='off'&&c.getAttribute('autocapitalize')==='off')(document.getElementById('code'))"))
        # type Python with auto-indent
        await pg.click("#code");await pg.keyboard.press("Control+End")
        await pg.keyboard.type("def two_sum(nums, target):");await pg.keyboard.press("Enter")
        await pg.keyboard.type("seen = {}");await pg.keyboard.press("Enter")
        await pg.keyboard.type("for i, x in enumerate(nums):");await pg.keyboard.press("Enter")
        await pg.keyboard.type("if target - x in seen:");await pg.keyboard.press("Enter")
        await pg.keyboard.type("return [seen[target - x], i]  # found it");await pg.keyboard.press("Enter")
        v=await val(pg);tail=v.split("-"*40+"\n\n")[-1]
        exp="def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]  # found it\n            "
        check("Enter keeps indentation and indents after a colon",tail==exp,repr(tail))
        check("no auto-closing brackets or quotes","[seen[target - x], i]" in tail and tail.count("(")==tail.count(")"))
        hl=await pg.inner_html("#hl")
        check("keywords coloured: def, for, in, if, return",all(f'<span class="k">{k}</span>' in hl for k in ["def","for","in","if","return"]))
        check("comment coloured",'<span class="c"># found it</span>' in hl)
        check("method names not coloured (keywords only)",'<span class="k">enumerate</span>' not in hl)
        # shift+tab dedents the current line, tab indents
        await pg.keyboard.press("Shift+Tab");await pg.keyboard.type("seen[x] = i")
        v=await val(pg);check("Shift+Tab dedents one level",v.endswith("\n        seen[x] = i"),repr(v[-30:]))
        await pg.keyboard.press("Home");await pg.keyboard.press("Tab")
        v=await val(pg);check("Tab inserts 4 spaces and keeps focus in the doc",v.endswith("\n            seen[x] = i") and await pg.evaluate("document.activeElement.id")=="code",repr(v[-30:]))
        # multi-line indent
        n0=len(v)
        await pg.evaluate("(()=>{const c=document.getElementById('code');const v=c.value;const a=v.indexOf('    seen = {}');c.setSelectionRange(a,v.indexOf('\\n',v.indexOf('for i'))) })()")
        await pg.keyboard.press("Tab")
        v=await val(pg);check("Tab on a multi-line selection indents every line",("\n        seen = {}\n        for i, x" in v) and len(v)==n0+8,repr(v[-160:]))
        await pg.keyboard.press("Shift+Tab")
        v=await val(pg);check("Shift+Tab on the selection dedents them back",("\n    seen = {}\n    for i, x" in v) and len(v)==n0)
        # undo works through the editor's own inserts
        await pg.keyboard.press("Control+End");await pg.keyboard.press("Enter")
        v1=await val(pg);await pg.keyboard.press("Control+z")
        check("undo removes the auto-indented newline",await val(pg)==v1[:v1.rstrip(' ').rfind(chr(10))] or len(await val(pg))<len(v1),(len(v1),len(await val(pg))))
        # Java: braces
        await pg.select_option("#lang","java");await pg.click("#code");await pg.keyboard.press("Control+End")
        await pg.keyboard.press("Enter");await pg.keyboard.press("Shift+Home");await pg.keyboard.press("Backspace")
        await pg.keyboard.type("int f(int n) {");await pg.keyboard.press("Enter");await pg.keyboard.type("return n;");await pg.keyboard.press("Enter");await pg.keyboard.type("}")
        v=await val(pg)
        check("Java: indent after {, closing } dedents",v.endswith("\nint f(int n) {\n  return n;\n}"),repr(v[-40:]))
        hl=await pg.inner_html("#hl")
        check("Java keywords coloured",'<span class="k">int</span>' in hl and '<span class="k">return</span>' in hl)
        check("language choice remembered",await pg.evaluate("localStorage.getItem('mir.lang')")=="java")
        # overlay stays aligned: textarea never scrolls inside, the pad scrolls instead
        for i in range(60):
            await pg.keyboard.press("Enter");await pg.keyboard.type(f"x{i} = {i};")
        m=await pg.evaluate("(()=>{const c=document.getElementById('code'),h=document.getElementById('hl'),p=document.getElementById('pad');return {cs:c.scrollTop,ch:c.clientHeight,sh:c.scrollHeight,hh:h.offsetHeight,ps:p.scrollTop,pc:p.clientHeight,psh:p.scrollHeight}})()")
        check("textarea grows with the text and never scrolls inside",m["cs"]==0 and m["sh"]<=m["ch"]+1 and abs(m["ch"]-m["hh"])<=1,m)
        check("the pad scrolls to follow the caret",m["ps"]>0 and m["ps"]+m["pc"]>=m["psh"]-400,m)
        # visual alignment: make the textarea text red over the coloured layer
        await pg.add_style_tag(content=".pad>#code{-webkit-text-fill-color:rgba(255,0,0,.55)!important}")
        await pg.evaluate("document.getElementById('pad').scrollTop=0")
        await pg.locator("#pad").screenshot(path="pad_align.png")
        await pg.evaluate("document.querySelectorAll('style').forEach(s=>{if(s.textContent.includes('rgba(255,0,0'))s.remove()})")
        await pg.select_option("#lang","python");await pg.evaluate("document.getElementById('pad').scrollTop=0")
        await pg.screenshot(path="pad_room.png")
        await pg.set_viewport_size({"width":390,"height":760});await pg.clock.run_for(100)
        await pg.screenshot(path="pad_phone.png")
        check("no page errors",not errs,errs)

        print("\n== Googlyness: private notes, no code pad chrome ==")
        pg,errs=await newpage(b,"dark")
        await pg.click("label.choice[data-r=beh]");await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        check("notes are not the code pad",not await pg.evaluate("document.getElementById('doc').classList.contains('padded')") and not await pg.is_visible("#dtools"))
        await pg.click("#code");await pg.keyboard.type("if I had to pick, the outage story");await pg.keyboard.press("Enter");await pg.keyboard.type("- for the conflict one")
        hl=await pg.inner_html("#hl")
        check("no keyword colouring in notes, no auto-indent","<span" not in hl and await val(pg)=="if I had to pick, the outage story\n- for the conflict one")
        ink=await pg.evaluate("getComputedStyle(document.getElementById('hl')).color");bg=await pg.evaluate("getComputedStyle(document.getElementById('pad')).backgroundColor")
        check("notes readable in dark mode (light ink on dark panel)",ink!="rgb(32, 33, 36)" and bg!="rgb(255, 255, 255)",(ink,bg))
        check("no page errors",not errs,errs)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
sys.exit(1 if FAIL else 0)
