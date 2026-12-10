"""Problems view, a problem's own page, and the Scrape status view (reads scrape/state.json)."""
import asyncio, json, base64, sys
from testenv import HERE, BANK, url, chrome
from playwright.async_api import async_playwright
src=(HERE/"test_harness.py").read_text(encoding="utf-8")
ns={}
exec(src.split("FAIL=[]")[0],ns)          # builds l.html with the real bank
base=open('l.html',encoding='utf-8').read()
bank=json.loads(BANK.read_bytes())
dsa=[p for p in bank if p.get("category")=="dsa" and p.get("hints")][0]
ai=[p for p in bank if p.get("category")=="ai" and p.get("solution")][0]
beh=[p for p in bank if p.get("category")=="behavioral"][0]
state={"status":"running","runStartedAt":"2026-12-10T13:37:00Z","lastRunAt":"2026-12-10T18:05:00Z","nightStart":max(0,len(bank)-5),
 "batches":[
  {"at":"2026-12-09T14:00:00Z","trigger":"nightly","source":"compilation","added":[dsa["id"]],"originals":0,"scraped":1},
  {"at":"2026-12-10T14:00:00Z","trigger":"hourly-idle","source":"originals","added":[ai["id"],beh["id"],"missing-id"],
   "skipped":[{"id":"8522716","reason":"duplicate"}],"deferred":[{"id":"8000001","reason":"blocked"}],"failed":[{"id":"8000002","reason":"no statement"}]}],
 "skipped":{"8522716":"duplicate","8473279":"no statement given"},"deferred":["8000001"],"candidateQueue":{"leetcode":["1","2","3"]},
 "userCompilation":{"lines":4352,"processedUpToLine":1441},"macSync":{"syncedCount":len(bank),"at":"2026-12-10T20:00:00Z"}}
sb64=base64.b64encode(json.dumps(state).encode()).decode()
needle='const files={read:async(p)=>{'
assert needle in base
open('l_dash.html','w',encoding='utf-8').write(base.replace(needle,needle+'if(p==="scrape/state.json"){const S=Uint8Array.from(atob("'+sb64+'"),c=>c.charCodeAt(0));return {bytes:S,size:S.length,revision:"1"}}',1))
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**chrome())
        pg=await b.new_page(viewport={"width":1100,"height":900});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.clock.install();await pg.goto(url("l_dash.html"));await pg.clock.run_for(800)
        check("Interview view is the default",await pg.is_visible("#start") and not await pg.is_visible("#blist"))
        # problems list + search
        await pg.click("#htabs button[data-v=bank]")
        n=await pg.locator("#blist .prow").count()
        check("Problems view lists the coding problems",n==sum(1 for x in bank if x.get("category")=="dsa"),n)
        await pg.fill("#bq",dsa["title"][:25]);await pg.clock.run_for(100)
        m=await pg.locator("#blist .prow").count()
        check("search narrows the list",0<m<n,(m,n))
        await pg.locator("#blist .prow",has_text=dsa["title"]).first.click()
        txt=await pg.text_content("#vProb")
        check("DSA page shows the title and statement",dsa["title"] in txt and await pg.is_visible("#vProb .pcard"))
        check("DSA page shows no model answer and no private notes","Model answer" not in txt and not (dsa.get("interviewerNotes") and dsa["interviewerNotes"][:40] in txt))
        h=dsa["hints"]
        check("hints are hidden until asked",h[0][:30].strip('"') not in await pg.inner_text("#vProb"))
        await pg.click("#vProb .psec button.chip")
        vis=await pg.inner_text("#vProb")
        check("one hint at a time",h[0][:20].strip('"') in vis and (len(h)<2 or h[1][:20].strip('"') not in vis))
        check("start button on the page",await pg.is_visible("#vProb .pact button.primary"))
        await pg.click("#vProb .pback")
        check("back returns to the list",await pg.is_visible("#blist"))
        await pg.fill("#bq","");await pg.click("#btabs button[data-b=ai]")
        await pg.locator("#blist .prow",has_text=ai["title"]).first.click()
        check("AI page folds a model answer","Model answer" in await pg.text_content("#vProb") and not await pg.is_visible("#vProb details:has(summary:text('Model answer')) > div"))
        # scrape status
        await pg.click("#htabs button[data-v=scrape]");await pg.clock.run_for(300)
        s=await pg.inner_text("#vScrape")
        print(s[:700].replace("\n"," / "))
        check("status pill says running","Running now" in s)
        check("bank total tile",str(len(bank))+"\nproblems in the bank" in s)
        check("since-nightly tile","+5" in s)
        check("compilation progress","1441 of 4352" in s)
        check("skipped / deferred / failed counts","2\nposts skipped" in s and "1\nposts deferred" in s and "1\nfailed items" in s)
        rows=await pg.locator(".runs tr.rh").count()
        check("one row per batch",rows==2,rows)
        check("old batch shows – for unrecorded counts",await pg.locator(".runs tr.rh").nth(1).locator("td.dash").count()==3)
        check("chart drawn",await pg.locator(".chart svg path").count()>=2)
        await pg.locator(".runs tr.rh").first.click()
        chip=pg.locator(".runs .added button",has_text=beh["title"][:30]).first
        check("expanded batch lists its problems",await chip.is_visible())
        await chip.click()
        check("clicking a problem in a batch opens its page",await pg.is_visible("#vProb") and beh["title"][:30] in await pg.text_content("#vProb .ptitle"))
        await pg.click("#vProb .pback")
        check("back returns to scrape status",await pg.is_visible("#vScrape"))
        await pg.screenshot(path="dash.png",full_page=True)
        check("no page errors",not errs,errs)
        # no state file: a clear message, no crash
        pg2=await b.new_page();e2=[];pg2.on("pageerror",lambda e:e2.append(str(e)))
        await pg2.clock.install();await pg2.goto(url("l.html"));await pg2.clock.run_for(800)
        await pg2.click("#htabs button[data-v=scrape]");await pg2.clock.run_for(300)
        check("missing state.json: message shown","No scrape has saved" in await pg2.inner_text("#vScrape") and not e2,e2)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
sys.exit(1 if FAIL else 0)
