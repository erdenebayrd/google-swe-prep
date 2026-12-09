import asyncio, json, sys
from testenv import HERE, url, chrome
from playwright.async_api import async_playwright
src=(HERE/"test_harness.py").read_text(encoding="utf-8")
ns={}
exec(src.split("FAIL=[]")[0],ns)   # rebuilds l.html (mock answers PASTEEX with a [[DOC]] block)
base=open('l.html').read()
TTS='''const tts={speak:(t,o)=>{if(window.__micState()==="listening")return Promise.reject({code:"busy"});window.__tts.push({t,o});return new Promise(res=>setTimeout(()=>res({playedMs:2000}),2000))},
  stop:()=>Promise.resolve(),onState(){},languages:async()=>["en"],voices:async()=>["buttery","airy","glassy","rounded"]};
window.__tts=[];const caps={sample,files,dictation,tts};'''
basic='window.__voices=[{name:"Samantha",lang:"en-US",voiceURI:"com.apple.voice.compact.en-US.Samantha"}];'
open('l_docclaude.html','w').write(base.replace("const caps={sample,files,dictation};",TTS).replace("<script>\nwindow.__calls=[]","<script>\n"+basic+"\nwindow.__calls=[]",1))
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
BLOCK="Example 2:\n  input: nums = [3, 1, 2]\n  output: 6\n"
async def newpage(b,f="l.html"):
    pg=await b.new_page(viewport={"width":1280,"height":820});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.clock.install();await pg.goto(url(f));await pg.clock.run_for(600)
    return pg,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**chrome())
        print("== coding round, Mac voice: candidate asks the interviewer to paste an example ==")
        pg,errs=await newpage(b)
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        await pg.click("#code");await pg.keyboard.press("Control+End");await pg.keyboard.type("my idea: use a heap")
        before=await pg.input_value("#code");caret=len(before)
        await pg.clock.run_for(5000)
        n0=len(await pg.evaluate("window.__spoken"))
        await pg.evaluate("window.__say('can you paste the example you explained into the doc PASTEEX')");await pg.clock.run_for(6000)
        first=[c for c in await pg.evaluate("window.__calls") if c.get("first")][-1]["first"]
        check("rules: interviewer can type in the doc with [[DOC]] ... [[/DOC]]","[[DOC]] and [[/DOC]]" in first and "bottom of the doc" in first)
        check("rules: a stern interviewer often refuses requests","When the candidate asks you for something" in first and "often refuse" in first and "writing something in the doc" in first)
        check("rules: never writes solution code or unearned hints","Never write solution code" in first)
        v=await pg.input_value("#code")
        check("example added at the bottom of the doc",v==before+"\n\n"+BLOCK,repr(v[-90:]))
        check("candidate's text untouched",v.startswith(before))
        check("candidate's caret stays where it was",await pg.evaluate("document.getElementById('code').selectionStart")==caret)
        check("highlight layer shows the new text","Example 2" in await pg.inner_html("#hl"))
        sp=[x["t"] for x in (await pg.evaluate("window.__spoken"))[n0:] if x["t"].strip()]
        said=" ".join(sp)
        check("spoken: says where it is",("bottom of the doc" in said) and ("Have a look" in said),sp)
        check("the doc text is never read aloud",not any(w in said for w in ["Example 2","input","nums","output","[[","DOC"]),said)
        await pg.evaluate("window.__say('okay thanks I will trace it')");await pg.clock.run_for(4000)
        c=[x for x in await pg.evaluate("window.__calls") if x.get("first")]
        check("next turn shows the interviewer the updated doc","Example 2:" in c[-1]["all"].split("The shared doc right now")[-1])
        check("the interviewer remembers what it wrote (kept in its history)","[[DOC]]Example 2" in c[-1]["all"])
        await pg.click("#endBtn");await pg.click("#endBtn");await pg.clock.run_for(1500)
        tr=await pg.text_content("#sTrans")
        check("transcript notes what the interviewer wrote","Note: (interviewer wrote in the doc: Example 2: input: nums = [3, 1, 2] output: 6)" in tr,[l for l in tr.split("\n") if "wrote" in l])
        check("transcript's interviewer line has no doc text",not any(("Interviewer:" in l and ("Example 2" in l or "[[" in l)) for l in tr.split("\n")))
        sc=[x for x in await pg.evaluate("window.__calls") if x.get("json")]
        check("scorer is told the interviewer's text isn't the candidate's work",sc and "it is not the candidate's work" in sc[-1]["lu"] and "Example 2:" in sc[-1]["lu"])
        check("no page errors",not errs,errs)

        print("\n== Claude voice: the block isn't spoken either ==")
        pg,errs=await newpage(b,"l_docclaude.html")
        check("engine is Claude voice here",await pg.input_value("#engine")=="claude")
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(2600)
        await pg.mouse.click(600,40);await pg.clock.run_for(200)
        n0=len(await pg.evaluate("window.__tts"))
        await pg.evaluate("window.__say('please paste the example PASTEEX')");await pg.clock.run_for(4000)
        tt=[x["t"] for x in (await pg.evaluate("window.__tts"))[n0:]]
        check("Claude voice speaks only the spoken part",tt and "bottom of the doc" in tt[-1] and "Example" not in tt[-1] and "[[" not in tt[-1],tt)
        check("doc got the example",(await pg.input_value("#code")).endswith(BLOCK))
        check("no page errors",not errs,errs)

        print("\n== Googlyness: no shared doc, so nothing is written into private notes ==")
        pg,errs=await newpage(b)
        await pg.click("label.choice[data-r=beh]");await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        first=(await pg.evaluate("window.__calls"))[-1]["first"] if await pg.evaluate("window.__calls.length") else ""
        await pg.click("#code");await pg.keyboard.type("story: the outage");await pg.clock.run_for(3000)
        n0=len(await pg.evaluate("window.__spoken"))
        await pg.evaluate("window.__say('could you paste the question PASTEEX')");await pg.clock.run_for(6000)
        first=[c for c in await pg.evaluate("window.__calls") if c.get("first")][-1]["first"]
        check("rules: no [[DOC]] in a spoken round, requests line without the doc","[[DOC]]" not in first and "When the candidate asks you for something" in first and "writing something in the doc" not in first)
        check("private notes untouched",await pg.input_value("#code")=="story: the outage")
        said=" ".join(x["t"] for x in (await pg.evaluate("window.__spoken"))[n0:])
        check("block not spoken",("Example" not in said) and ("[[" not in said),said)
        check("no page errors",not errs,errs)

        print("\n== Surprise me leans towards nice interviewers ==")
        pg,errs=await newpage(b)
        await pg.select_option("#persona","random")
        N=2000
        dist=await pg.evaluate("""N=>{const L={"friendly and helpful":"friendly","professional and neutral":"neutral","stern and impatient":"stern","quiet note-taker":"silent","fast-paced senior":"fast"};
          const c={};for(let i=0;i<N;i++){document.getElementById('testVoice').click();const t=document.getElementById('caps').textContent;
          const k=Object.keys(L).find(l=>t.includes(", "+l+", "));c[k?L[k]:"?"]=(c[k?L[k]:"?"]||0)+1}return c}""",N)
        nice=(dist.get("friendly",0)+dist.get("neutral",0)+dist.get("fast",0))/N
        print("persona counts:",dist)
        check("about 3 in 4 are friendly, neutral or fast; all 5 still appear",0.68<nice<0.79 and len(dist)==5 and "?" not in dist,round(nice,3))
        check("no page errors",not errs,errs)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
sys.exit(1 if FAIL else 0)
