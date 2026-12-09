import asyncio, json, base64, re
from playwright.async_api import async_playwright
src=open('/mnt/project-files/interview-app/test_harness.py').read()
ns={}
exec(src.split("FAIL=[]")[0],ns)   # rebuilds l.html (mock answers SEENIT with [[SWITCH_PROBLEM]])
base=open('l.html').read()
raw=open('/mnt/project-files/problem-bank/problems.json','rb').read()
bank=json.loads(raw)
b64=base64.b64encode(raw).decode()
assert b64 in base
title=lambda p:(p.get("title") or p["prompt"][:60])
dsa=[p for p in bank if p.get("category")=="dsa"]
one=[dsa[0]]+[p for p in bank if p.get("category")!="dsa"]
open('l_one.html','w').write(base.replace(b64,base64.b64encode(json.dumps(one).encode()).decode()))
DSA={title(p):p for p in dsa}
AI={title(p):p for p in bank if p.get("category")=="ai"}
SEP="-"*40
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
def words(t,n=6):
    t=re.sub(r"[`\"*]"," ",t);return " ".join(t.split()[:n])
async def newpage(b,f="l.html"):
    pg=await b.new_page(viewport={"width":1280,"height":820});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.clock.install();await pg.goto("file:///home/user/test/"+f);await pg.clock.run_for(600)
    return pg,errs
async def rules(pg): return [c for c in await pg.evaluate("window.__calls") if c.get("first")][-1]
async def said_since(pg,n0): return " ".join(x["t"] for x in (await pg.evaluate("window.__spoken"))[n0:])
BACKUP=re.compile(r'You have a backup problem ready: "(.*?)"\. Real interviewers')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        print("== DSA, stern: candidate says they've seen it, interviewer switches ==")
        pg,errs=await newpage(b)
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        d0=(await pg.input_value("#code")).rstrip()
        await pg.click("#code");await pg.keyboard.press("Control+End")
        await pg.keyboard.insert_text("\n"+"\n".join(f"# idea {i}" for i in range(30))+"\ndef f(x):\n    return x\n")
        await pg.clock.run_for(5000)
        mine=await pg.input_value("#code")
        n0=len(await pg.evaluate("window.__spoken"))
        await pg.evaluate("window.__say('SEENIT honestly I have seen this problem before')");await pg.clock.run_for(6000)
        r1=(await rules(pg))["first"]
        m=BACKUP.search(r1);backup=m.group(1) if m else ""
        check("rules: a backup problem and a switching section","SWITCHING PROBLEMS" in r1 and bool(backup),backup)
        check("rules: a stern interviewer makes you prove it first","Make them prove it first" in r1 and "a ploy" in r1)
        check("rules: what to do when you finish early","finish it (optimal solution, tested, follow-ups handled) with plenty of time left: push harder follow-ups first" in r1)
        check("rules: never switch because they're stuck","Never switch because they're stuck" in r1)
        check("rules: how to switch",'end that reply with [[SWITCH_PROBLEM]]' in r1 and 'under "PROBLEM 2"' in r1)
        check("backup is another DSA problem",backup in DSA and backup not in d0[:200])
        v=await pg.input_value("#code")
        check("first problem and your text stay as they were",v.startswith(mine.rstrip()))
        check("new problem pasted at the bottom under PROBLEM 2","\n\n\nPROBLEM 2\n\n" in v and v.endswith(SEP+"\n\n"),repr(v[-120:]))
        check("it's the backup's statement",backup in DSA and words(DSA[backup]["prompt"]) in words(v.split("PROBLEM 2")[1],400),words(DSA.get(backup,{"prompt":""})["prompt"]))
        said=await said_since(pg,n0)
        check("spoken: says it's switching, no tag","different one" in said and "[[" not in said and "SWITCH" not in said,said)
        await pg.clock.run_for(300)
        vis=await pg.evaluate("""()=>{const pad=document.getElementById('pad'),hl=document.getElementById('hl'),v=document.getElementById('code').value,off=v.indexOf('PROBLEM 2');
          const w=document.createTreeWalker(hl,NodeFilter.SHOW_TEXT);let n,acc=0;
          while((n=w.nextNode())){const L=n.nodeValue.length;if(acc+L>off){const r=document.createRange();r.setStart(n,off-acc);r.setEnd(n,off-acc+1);
            const a=r.getBoundingClientRect(),p=pad.getBoundingClientRect();return {top:Math.round(a.top-p.top),h:Math.round(p.height),st:pad.scrollTop,max:pad.scrollHeight-pad.clientHeight}}acc+=L}return null}""")
        check("doc scrolls to PROBLEM 2 (near the top, or as far as the doc goes)",vis and vis["st"]>0 and 0<=vis["top"]<vis["h"]*0.6 and (vis["top"]<vis["h"]/3 or vis["st"]>=vis["max"]-2),vis)
        html=await pg.inner_html("#hl")
        i=html.index("PROBLEM 2");j=html.index(SEP,i)
        check("new problem text isn't coloured like code","<span" not in html[i:j])
        check("your code above is still coloured",'<span class="k">def</span>' in html[:i] and '<span class="k">return</span>' in html[:i])
        await pg.click("#code");await pg.keyboard.press("Control+End");await pg.keyboard.type("def g(): pass")
        await pg.clock.run_for(300)
        check("code typed under the new problem is coloured",'<span class="k">def</span> g' in (await pg.inner_html("#hl"))[html.index("PROBLEM 2"):])
        await pg.evaluate("window.__say('okay reading it now')");await pg.clock.run_for(4000)
        c=await rules(pg);r2=c["first"]
        check("notes switch to the new problem","CURRENT PROBLEM: PROBLEM 2 (pasted at the bottom of the shared doc at " in r2 and "INTERVIEWER NOTES (private, for PROBLEM 2)" in r2)
        check("notes keep the first problem as earlier",'EARLIER PROBLEM\n- PROBLEM 1: "' in r2 and "you've moved on from it" in r2)
        check("coding rules point at PROBLEM 2","The current problem is PROBLEM 2 below" in r2)
        m2=BACKUP.search(r2)
        check("a fresh backup is ready for another switch",bool(m2) and m2.group(1)!=backup and 'under "PROBLEM 3"' in r2,m2 and m2.group(1))
        check("the interviewer keeps the whole conversation","SEENIT" in c["all"] and "[[SWITCH_PROBLEM]]" in c["all"])
        check("the interviewer sees the doc with PROBLEM 2","PROBLEM 2" in c["all"].split("The shared doc right now")[-1])
        await pg.click("#endBtn");await pg.click("#endBtn");await pg.clock.run_for(1500)
        tr=await pg.text_content("#sTrans")
        check("transcript notes the switch",f"Note: (interviewer switched to a new problem: {backup})" in tr,[l for l in tr.split("\n") if "switched" in l])
        check("no tag in the transcript","[[" not in tr)
        meta=await pg.text_content("#sMeta")
        check("scorecard header names both problems",f", then {backup} · " in meta,meta)
        sc=[x for x in await pg.evaluate("window.__calls") if x.get("json")][-1]["lu"]
        check("scorer gets both problems and both sets of notes","The interviewer switched problems: PROBLEM 1 \"" in sc and f'PROBLEM 2 "{backup}" from ' in sc and f"PROBLEM 2: {backup}\n" in sc and "PROBLEM 1: " in sc and "being honest about it is fine" in sc)
        check("no page errors",not errs,errs)

        print("\n== AI round (feature build): switch keeps it an AI problem ==")
        pg,errs=await newpage(b)
        await pg.click("#subs .chip[data-s=feature]");await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        await pg.evaluate("window.__say('SEENIT I did this one last week')");await pg.clock.run_for(6000)
        r=(await rules(pg))["first"];m=BACKUP.search(r);bk=m.group(1) if m else ""
        check("AI rules have the switching section",("AI-ASSISTED ROUND" in r) and bool(bk))
        check("backup is an AI problem",bk in AI,bk)
        v=await pg.input_value("#code")
        check("AI backup pasted under PROBLEM 2","\n\n\nPROBLEM 2\n\n" in v and v.endswith(SEP+"\n\n"))
        check("no page errors",not errs,errs)

        print("\n== friendly, before the problem is pasted: a stray tag does nothing ==")
        pg,errs=await newpage(b)
        await pg.select_option("#persona","friendly");await pg.click("#start");await pg.clock.run_for(400)
        await pg.evaluate("window.__say('SEENIT hi there')");await pg.clock.run_for(6000)
        check("nothing pasted before the problem is in the doc",(await pg.input_value("#code"))=="")
        r=(await rules(pg))["first"]
        check("friendly: thanks you and usually switches","thank them for being upfront" in r and "We've got plenty of time" in r)
        check("no page errors",not errs,errs)

        print("\n== the other characters ==")
        for per,want in [("neutral","switch to the backup problem without fuss"),("silent","Okay. Solve it anyway."),("fast","Good. Let's skip it.")]:
            pg,errs=await newpage(b)
            await pg.select_option("#persona",per);await pg.click("#start");await pg.clock.run_for(400)
            await pg.evaluate("window.__say('hello there')");await pg.clock.run_for(4000)
            r=(await rules(pg))["first"]
            check(per+": its own way of handling it",want in r)
            check(per+": no page errors",not errs,errs)

        print("\n== Googlyness: no switching ==")
        pg,errs=await newpage(b)
        await pg.click("label.choice[data-r=beh]");await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        await pg.click("#code");await pg.keyboard.type("story notes");await pg.clock.run_for(3000)
        n0=len(await pg.evaluate("window.__spoken"))
        await pg.evaluate("window.__say('SEENIT I have heard this question before')");await pg.clock.run_for(6000)
        r=(await rules(pg))["first"]
        check("Googlyness: no switching section","SWITCHING PROBLEMS" not in r and "[[SWITCH_PROBLEM]]" not in r)
        check("Googlyness: notes untouched",await pg.input_value("#code")=="story notes")
        said=await said_since(pg,n0)
        check("Googlyness: tag not spoken","[[" not in said and "SWITCH" not in said,said)
        check("no page errors",not errs,errs)

        print("\n== only one DSA problem in the bank: no backup, so keep it ==")
        pg,errs=await newpage(b,"l_one.html")
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        d0=await pg.input_value("#code");await pg.clock.run_for(5000)
        await pg.evaluate("window.__say('SEENIT I solved this exact problem last month')");await pg.clock.run_for(6000)
        r=(await rules(pg))["first"]
        check("rules: no backup, keep this one whatever happens","You have no backup problem in this interview" in r and "[[SWITCH_PROBLEM]]" not in r)
        check("nothing pasted",await pg.input_value("#code")==d0)
        check("no page errors",not errs,errs)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
