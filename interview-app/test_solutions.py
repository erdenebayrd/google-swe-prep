"""Past interviews link to their problem pages; DSA pages fold an optimal solution and follow-up solutions."""
import asyncio, json, base64, sys
from testenv import HERE, BANK, url, chrome
from playwright.async_api import async_playwright
src=(HERE/"test_harness.py").read_text(encoding="utf-8")
ns={}
exec(src.split("FAIL=[]")[0],ns)          # builds l.html with the real bank
base=open('l.html',encoding='utf-8').read()
bank=json.loads(BANK.read_bytes())
dsas=[p for p in bank if p.get("category")=="dsa" and len(p.get("followUps") or [])>=2]
d,d2=dsas[0],dsas[1]
# A known solution on one DSA entry, whatever the real bank holds.
d=dict(d,solution="SOLTEXT Use a hash map from message to last sent time.\n```python\nlast[msg]=t\n```\nTime O(1) per log, space O(distinct messages).",
       followUpSolutions=["FUSOL1 Evict old entries with a queue."]+["FUSOL%d other"%(i+2) for i in range(len(d["followUps"])-1)])
bank2=[d if p["id"]==d["id"] else p for p in bank]
B=base64.b64encode(json.dumps(bank2).encode()).decode()
old=base64.b64encode(BANK.read_bytes()).decode()
assert old in base
hist=[{"id":"1","at":1765400000000,"round":"dsa","roundLabel":"Coding (DSA)","pid":d["id"],"title":d["title"],"verdict":"Lean Hire"},
      {"id":"2","at":1765300000000,"round":"dsa","roundLabel":"Coding (DSA)","pid":d["id"]+","+d2["id"],"title":"switched","verdict":""},
      {"id":"3","at":1765200000000,"round":"dsa","roundLabel":"Coding (DSA)","pid":"gone-id","title":"Old deleted problem","verdict":""}]
dbmock=('const H='+json.dumps(hist)+';const db={collection:()=>({get:async()=>({docs:H.map(h=>({id:h.id,data:()=>h}))}),doc:()=>({set:async()=>{}})})};'
        'const user={id:async()=>"u1"};const caps={sample,files,dictation,db,user};')
needle='const caps={sample,files,dictation};'
assert needle in base
open('l_sol.html','w',encoding='utf-8').write(base.replace(old,B).replace(needle,dbmock,1))
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**chrome())
        pg=await b.new_page(viewport={"width":1100,"height":900});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.clock.install();await pg.goto(url("l_sol.html"));await pg.clock.run_for(1500)
        rows=pg.locator("#histT tbody tr")
        check("history rows shown",await rows.count()==3,await rows.count())
        check("problem name is a link",await rows.nth(0).locator("button.plink",has_text=d["title"]).count()==1)
        check("switched interview links both problems",await rows.nth(1).locator("button.plink").count()==2)
        check("unknown problem stays plain text",await rows.nth(2).locator("button.plink").count()==0 and "Old deleted problem" in await rows.nth(2).inner_text())
        await rows.nth(0).locator("button.plink").click()
        check("link opens the problem page",await pg.is_visible("#vProb") and d["title"] in await pg.text_content("#vProb .ptitle"))
        txt=await pg.inner_text("#vProb")
        check("back button says Past interviews","Past interviews" in txt)
        check("solutions are folded",("Optimal solution" in txt) and ("Follow-up solutions ("+str(len(d["followUps"]))+")" in txt) and "SOLTEXT" not in txt and "FUSOL1" not in txt)
        await pg.click("#vProb summary:text('Optimal solution')")
        t2=await pg.inner_text("#vProb")
        check("optimal solution opens with its code lines","SOLTEXT" in t2 and await pg.locator("#vProb .sol pre",has_text="last[msg]=t").count()==1)
        await pg.click("#vProb summary:text('Follow-up solutions')")
        t3=await pg.inner_text("#vProb")
        check("each follow-up is its own fold","FUSOL1" not in t3 and await pg.locator("#vProb .sol details").count()==len(d["followUps"]))
        await pg.locator("#vProb .sol details summary").first.click()
        check("a follow-up solution opens","FUSOL1" in await pg.inner_text("#vProb"))
        check("private notes still hidden",not (d.get("interviewerNotes") and d["interviewerNotes"][:40] in await pg.inner_text("#vProb")))
        await pg.click("#vProb .pback")
        check("back returns to the Interview view",await pg.is_visible("#start") and await pg.is_visible("#histT"))
        check("no page errors",not errs,errs)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
sys.exit(1 if FAIL else 0)
