"""The interviewer sees what the candidate highlights in the shared doc while talking (like Google's live pad)."""
import asyncio, sys
from testenv import HERE, url, chrome
from playwright.async_api import async_playwright
src=(HERE/"test_harness.py").read_text(encoding="utf-8")
ns={}
exec(src.split("FAIL=[]")[0],ns)   # rebuilds l.html with the mocked capabilities
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
CODE="def solve(nums):\n    best = 0\n    for i in range(len(nums)):\n        for j in range(i, len(nums)):\n            best = max(best, sum(nums[i:j+1]))\n    return best\n"
SETDOC="""(t)=>{const c=document.getElementById('code');c.focus();c.value=c.value.replace(/\\s+$/,'')+'\\n\\n'+t;c.dispatchEvent(new Event('input',{bubbles:true}));return c.value}"""
SELECT="""([s,e])=>{const c=document.getElementById('code');c.focus();const a=c.value.indexOf(s),b=c.value.indexOf(e)+e.length;c.setSelectionRange(a,b);return [a,b]}"""
def lineof(v,i): return v[:i].count("\n")+1
async def newpage(b):
    pg=await b.new_page(viewport={"width":1280,"height":820});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.clock.install();await pg.goto(url("l.html"));await pg.clock.run_for(600)
    return pg,errs
def calls(cs): return [c for c in cs if c.get("first")]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**chrome())
        print("== coding round: candidate highlights the nested loop and asks about it ==")
        pg,errs=await newpage(b)
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        v=await pg.evaluate(SETDOC,CODE);await pg.clock.run_for(5000)
        a,e=await pg.evaluate(SELECT,["    for j in range","sum(nums[i:j+1]))"])
        l1,l2=lineof(v,a),lineof(v,e);total=len(v.rstrip("\n").split("\n"))
        await pg.clock.run_for(300)
        await pg.evaluate("window.__say('so this part here is the slow bit right')");await pg.clock.run_for(4000)
        c=calls(await pg.evaluate("window.__calls"))
        first=c[-1]["first"];lu=c[-1]["lu"]
        check("rules: interviewer knows it sees the selection live","see the candidate's text selection live" in first and "not by line number" in first)
        check("turn carries the highlighted text and its lines",f"highlighted (lines {l1} to {l2} of {total})" in lu,lu[-400:])
        check("highlighted snippet is exact","<<<\n    for j in range(i, len(nums)):\n            best = max(best, sum(nums[i:j+1]))\n>>>" in lu)
        check("note comes right after the candidate's words",lu.index("this part here")<lu.index("highlighted ("))
        print("\n== selection cleared long before talking: no note ==")
        await pg.evaluate("()=>{const c=document.getElementById('code');c.setSelectionRange(5,5)}");await pg.clock.run_for(12000)
        n0=len(calls(await pg.evaluate("window.__calls")))
        await pg.evaluate("window.__say('okay let me think about a prefix sum')");await pg.clock.run_for(4000)
        c=calls(await pg.evaluate("window.__calls"))
        check("next turn has no highlight note",len(c)>n0 and "highlighted (" not in c[-1]["lu"],c[-1]["lu"][-200:])
        print("\n== selected a moment before speaking, then clicked away in the doc: still counts ==")
        a,e=await pg.evaluate(SELECT,["    return best","return best"]);await pg.clock.run_for(1500)
        await pg.evaluate("()=>{const c=document.getElementById('code');c.setSelectionRange(0,0)}");await pg.clock.run_for(1500)
        await pg.evaluate("window.__say('and what about this return')");await pg.clock.run_for(4000)
        lu=calls(await pg.evaluate("window.__calls"))[-1]["lu"]
        check("recent selection (within 8 s) is included",f"(line {lineof(v,a)} of {total})" in lu and "<<<\n    return best\n>>>" in lu,lu[-200:])
        print("\n== single-line selection on the problem statement ==")
        a,e=await pg.evaluate(SELECT,["PROBLEM","PROBLEM"]);await pg.clock.run_for(300)
        await pg.evaluate("window.__say('quick question about this')");await pg.clock.run_for(4000)
        lu=calls(await pg.evaluate("window.__calls"))[-1]["lu"]
        check("selection in the pasted problem is sent too","(line 1 of" in lu and "<<<\nPROBLEM\n>>>" in lu,lu[-200:])
        await pg.click("#endBtn");await pg.click("#endBtn");await pg.clock.run_for(1500)
        tr=await pg.text_content("#sTrans")
        check("transcript notes the highlight for the scorecard",f"(candidate highlighted lines {l1} to {l2} of the doc:" in tr,[x for x in tr.split("\n") if "highlighted" in x][:2])
        check("no page errors",not errs,errs)

        print("\n== Googlyness round: private notes, never sent ==")
        pg,errs=await newpage(b)
        await pg.click("label.choice[data-r=beh]");await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        await pg.evaluate("()=>{const c=document.getElementById('code');try{c.focus();c.value='my private STAR notes';c.setSelectionRange(0,10)}catch(e){}}")
        await pg.evaluate("window.__say('so in this project I led the migration')");await pg.clock.run_for(4000)
        c=calls(await pg.evaluate("window.__calls"))
        check("spoken round: no selection rule",c and "selection live" not in c[-1]["first"])
        check("spoken round: no highlight note",c and all("highlighted (" not in x["lu"] for x in c))
        check("no page errors",not errs,errs)
        await b.close()
asyncio.run(main())
print("\n"+("ALL PASS" if not FAIL else f"{len(FAIL)} FAILED: {FAIL}"))
sys.exit(1 if FAIL else 0)
