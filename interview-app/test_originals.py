import asyncio, json, base64
from playwright.async_api import async_playwright
src=open('/home/user/test/live.py').read()
ns={}
exec(src.split("FAIL=[]")[0],ns)          # builds l.html with the real bank
base=open('l.html').read()
bank=json.load(open('/mnt/project-files/problem-bank/problems.json'))
real_b64=base64.b64encode(open('/mnt/project-files/problem-bank/problems.json','rb').read()).decode()
extra=[
 {"id":"dsa-orig-meeting-rooms-twist","category":"dsa","company":"Google","source":"claude-original","sourceUrl":"","sourcePostId":"","reported":False,"addedAt":"2026-12-09T15:00:00Z","title":"Meeting rooms with priorities","prompt":"You're given a list of meetings...","clarifications":[],"followUps":["What if rooms have sizes?"],"hints":["h1"],"solution":None,"testCases":[],"docUrl":""},
 {"id":"ai-orig-flaky-cache","category":"ai","company":"Google","source":"claude-original","sourceUrl":"","sourcePostId":"","reported":False,"addedAt":"2026-12-09T15:00:00Z","title":"Fix the flaky LRU cache","prompt":"This cache sometimes returns stale values...","clarifications":[],"followUps":[],"hints":[],"solution":"x","testCases":[],"docUrl":"","aiType":["bug"],"starterCode":"class LRU: pass"},
 {"id":"beh-orig-disagree-design","category":"behavioral","company":"Google","source":"claude-original","sourceUrl":"","sourcePostId":"","reported":False,"addedAt":"2026-12-09T15:00:00Z","title":"Disagreeing on a design","prompt":"Tell me about a time you disagreed with a teammate's design.","clarifications":[],"followUps":["What did you do next?"],"hints":[],"solution":"x","testCases":[],"docUrl":"","theme":"Collaboration","lookingFor":"x"}]
new_b64=base64.b64encode(json.dumps(bank+extra).encode()).decode()
assert real_b64 in base
open('l_orig.html','w').write(base.replace(real_b64,new_b64))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await b.new_page(viewport={"width":1100,"height":900});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.clock.install();await pg.goto("file:///home/user/test/l_orig.html");await pg.clock.run_for(800)
        ok=True
        for tab,title in [("dsa","Meeting rooms with priorities"),("ai","Fix the flaky LRU cache"),("beh","Disagreeing on a design")]:
            await pg.click(f"#btabs button[data-b={tab}]")
            rows=await pg.eval_on_selector_all("#blist summary","s=>s.map(x=>x.textContent)")
            hit=[r for r in rows if r.startswith(title)]
            print(tab,"| first row:",rows[0][:110]," | count line:",await pg.text_content("#bcount"))
            good=bool(hit) and "Claude original" in hit[0] and "reconstructed" not in hit[0] and "claude-original" not in hit[0]
            print(("PASS" if good else "FAIL"),"original shows, labelled 'Claude original'",hit[:1]); ok&=good
        # a scraped one keeps its old label
        await pg.click("#btabs button[data-b=dsa]")
        rows=await pg.eval_on_selector_all("#blist summary","s=>s.map(x=>x.textContent)")
        print("scraped example:",[r for r in rows if "reported" in r][:1])
        # random pool counts the originals
        print("pool:",await pg.text_content("#pool"))
        print("errors:",errs)
        await b.close()
asyncio.run(main())
