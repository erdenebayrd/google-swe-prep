import asyncio, json, sys
from testenv import HERE, url, chrome
from playwright.async_api import async_playwright
src=(HERE/"test_harness.py").read_text(encoding="utf-8")
ns={}
exec(src.split("FAIL=[]")[0],ns)   # rebuilds l.html from the current index.html (default voices = the user's natural set + junk)
base=open('l.html').read()
def tts_mock(langs):
    return '''const tts={
  speak:(t,o)=>{if(window.__ttsBlock){window.__ttsBlock=false;return Promise.reject({code:"no_gesture"})}
    if(window.__micState()==="listening")return Promise.reject({code:"busy"});
    window.__tts.push({t,o});return new Promise((res,rej)=>{window.__ttsRej=rej;window.__ttsT=setTimeout(()=>{window.__ttsRej=null;res({playedMs:2000})},2000)})},
  stop:()=>{window.__ttsStops++;clearTimeout(window.__ttsT);if(window.__ttsRej){const r=window.__ttsRej;window.__ttsRej=null;r({code:"stopped",reason:"stopped"})}return Promise.resolve()},
  onState(){},languages:async()=>LANGS,voices:async()=>["buttery","airy","glassy","rounded"]};
window.__tts=[];window.__ttsStops=0;window.__needGesture=true;
const caps={sample,files,dictation,tts};'''.replace("LANGS",json.dumps(langs))
basic='window.__voices=[{name:"Daniel",lang:"en-GB",voiceURI:"com.apple.voice.compact.en-GB.Daniel"},{name:"Samantha",lang:"en-US",voiceURI:"com.apple.voice.compact.en-US.Samantha"},{name:"Albert",lang:"en-US",voiceURI:"com.apple.speech.synthesis.voice.Albert"},{name:"Anna",lang:"de-DE",voiceURI:"com.apple.voice.compact.de-DE.Anna"}];'
CAPS="const caps={sample,files,dictation};"
open('l_claude.html','w').write(base.replace(CAPS,tts_mock(["en","hi","zh","es","de","fr"])).replace("<script>\nwindow.__calls=[]","<script>\n"+basic+"\nwindow.__calls=[]",1))
open('l_mix.html','w').write(base.replace(CAPS,tts_mock(["en","hi","zh","ar","es"])))
open('l_mac.html','w').write(base)
NATURAL={"Ava (Premium)","Daniel (Enhanced)","Karen (Premium)","Lee (Premium)","Tessa (Enhanced)","Isha (Premium)","Rishi (Enhanced)"}
MAC_ACC={"Ava (Premium)":"us","Daniel (Enhanced)":"gb","Karen (Premium)":"au","Lee (Premium)":"au","Tessa (Enhanced)":"za","Isha (Premium)":"in","Rishi (Enhanced)":"in"}
FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)
async def page(b,f):
    pg=await b.new_page(viewport={"width":1100,"height":760});errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.clock.install();await pg.goto(url(f));await pg.clock.run_for(600)
    return pg,errs
async def opts(pg): return await pg.eval_on_selector_all("#accent option","o=>o.map(x=>x.value+':'+x.textContent)")
async def groups(pg): return await pg.eval_on_selector_all("#accent optgroup","g=>g.map(x=>x.label+': '+[...x.children].map(o=>o.textContent).join(' | '))")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**chrome())

        print("== Mac voices only (Claude's voice not offered) ==")
        pg,errs=await page(b,"l_mac.html")
        check("voice setting falls back to Mac voices",await pg.input_value("#engine")=="mac")
        o=await opts(pg)
        check("accents = the 5 English Mac accents with their natural voices; no Irish/Scottish/Chinese/Arabic/German",
              o==["random:Surprise me","us:American · Ava","gb:British · Daniel","au:Australian · Karen, Lee","za:South African · Tessa","in:Indian · Isha, Rishi"],o)
        seen=[]
        for i in range(60):
            await pg.click("#testVoice");await pg.clock.run_for(20)
            seen.append((await pg.evaluate("window.__spoken"))[-1]["v"])
        names=set(seen);accs=[MAC_ACC.get(v,"?") for v in seen]
        check("Surprise me only uses the natural English voices",names<=NATURAL,names-NATURAL)
        check("all 7 natural voices get used, both Australian and both Indian",names==NATURAL,NATURAL-names)
        check("never the same accent twice in a row",all(accs[i]!=accs[i+1] for i in range(len(accs)-1)),accs[:12])
        sp=await pg.evaluate("window.__spoken")
        check("numbers read as English words","ten thousand" in sp[-1]["t"] and "10" not in sp[-1]["t"],sp[-1]["t"][-80:])
        await pg.select_option("#accent","za");await pg.click("#testVoice");await pg.clock.run_for(20)
        sp=await pg.evaluate("window.__spoken");check("South African uses Tessa",sp[-1]["v"]=="Tessa (Enhanced)",sp[-1]["v"])
        cap=await pg.text_content("#caps");check("test line names Tessa, South African accent","Tessa" in cap and "South African accent" in cap,cap)
        print("note:",await pg.text_content("#vnote"))
        check("note says Chinese and Arabic aren't available with Mac voices","Not available with this voice setting: Chinese and Arabic." in await pg.text_content("#vnote"))
        check("no page errors",not errs,errs)

        print("\n== Mac + Claude voices (default when both exist) ==")
        pg,errs=await page(b,"l_mix.html")
        check("default voice setting is Mac + Claude",await pg.input_value("#engine")=="mix")
        g=await groups(pg)
        check("accent menu: 5 Mac accents hands-free, Chinese and Arabic with Claude's voice",
              g==["Mac voices, hands-free: American · Ava | British · Daniel | Australian · Karen, Lee | South African · Tessa | Indian · Isha, Rishi",
                  "Claude voice, press a key to answer: Chinese · Claude voice | Arabic · Claude voice"],g)
        print("note:",await pg.text_content("#vnote"))
        accs=[];mac=set();langs=set();bad=[]
        for i in range(84):
            ns0,nt0=len(await pg.evaluate("window.__spoken")),len(await pg.evaluate("window.__tts"))
            await pg.click("#testVoice");await pg.clock.run_for(20)
            sp,tt=await pg.evaluate("window.__spoken"),await pg.evaluate("window.__tts")
            if len(tt)>nt0:
                l=tt[-1]["o"]["language"];langs.add(l);accs.append(l)
                if l not in ("zh","ar"):bad.append(("claude",l))
            elif len(sp)>ns0:
                v=sp[-1]["v"];mac.add(v);accs.append(MAC_ACC.get(v,"?"))
                if v not in NATURAL:bad.append(("mac",v))
            await pg.clock.run_for(2100)
        check("Surprise me reaches all 7 accents",set(accs)=={"us","gb","au","za","in","zh","ar"},sorted(set(accs)))
        check("Mac voices only for the 5 English accents, Claude only for Chinese and Arabic",not bad,bad[:5])
        check("never the same accent twice in a row",all(accs[i]!=accs[i+1] for i in range(len(accs)-1)))
        from collections import Counter
        print("accent counts over",len(accs),"picks:",dict(Counter(accs)))
        # Chinese interview: Claude's voice with the zh tag, English text, non-native persona; Start uses the tested interviewer
        await pg.select_option("#accent","zh");await pg.select_option("#persona","stern")
        await pg.click("#testVoice");await pg.clock.run_for(20)
        t=(await pg.evaluate("window.__tts"))[-1]
        check("Chinese test line: zh tag, English words",t["o"]["language"]=="zh" and t["t"].startswith("Hi, I'm") and "ten thousand" in t["t"],t)
        tested=(await pg.text_content("#caps")).split(":")[1].split(",")[0].strip()
        await pg.clock.run_for(2500)
        await pg.click("#start");await pg.clock.run_for(400)
        check("Start uses the interviewer you just heard",(await pg.text_content("#iname")).startswith(tested+" ·"),(tested,await pg.text_content("#iname")))
        t=(await pg.evaluate("window.__tts"))[-1]
        check("greeting in Claude's voice with the zh tag",t["o"]["language"]=="zh" and "pasted the problem" in t["t"],t["t"][:60])
        check("mic off while they talk",await pg.evaluate("window.__micState()")=="idle")
        await pg.clock.run_for(2500)
        check("then 'press any key to talk'",await pg.text_content("#live")=="Press any key to talk",await pg.text_content("#live"))
        await pg.keyboard.press("a");await pg.clock.run_for(200)
        await pg.evaluate("window.__say('can I assume the input fits in memory')");await pg.clock.run_for(3000)
        c=await pg.evaluate("window.__calls")
        check("interviewer told: English is your second language (Mandarin Chinese), plain English","English is your second language (your first is Mandarin Chinese)" in c[-1]["first"] and "Write plain standard English" in c[-1]["first"])
        await pg.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))")
        check("no page errors",not errs,errs)
        # a Mac-voiced interview in mix mode stays hands-free
        pg,errs=await page(b,"l_mix.html")
        await pg.select_option("#accent","au");await pg.select_option("#persona","stern")
        await pg.click("#start");await pg.clock.run_for(400)
        sp=await pg.evaluate("window.__spoken")
        check("Australian interview: Karen or Lee, Mac voice, mic on",sp and sp[-1]["v"] in ("Karen (Premium)","Lee (Premium)") and await pg.evaluate("window.__micState()")=="listening",(sp[-1]["v"] if sp else None,await pg.evaluate("window.__micState()")))
        nm=(await pg.text_content("#iname")).split(" ·")[0]
        check("interviewer name matches the voice",nm==sp[-1]["v"].split(" (")[0],nm)
        check("no Claude voice used",await pg.evaluate("window.__tts.length")==0)
        check("no page errors",not errs,errs)

        print("\n== Basic Mac voices only + Claude voice ==")
        pg,errs=await page(b,"l_claude.html")
        check("default voice is Claude when the Mac has only basic voices",await pg.input_value("#engine")=="claude")
        o=await opts(pg)
        check("Claude accents: native plus the user's accents it can speak (no Spanish/French/German)",o==["random:Surprise me","en:Native English","in:Indian","zh:Chinese"],o)
        print("note:",await pg.text_content("#vnote"))
        await pg.select_option("#accent","in");await pg.click("#testVoice");await pg.clock.run_for(50)
        t=(await pg.evaluate("window.__tts"))[-1]
        check("test line: Hindi tag for Indian, a Claude voice, numbers in words",t["o"]["language"]=="hi" and t["o"]["voice"] in ["buttery","airy","glassy","rounded"] and "ten thousand" in t["t"],t)
        print("caps:",await pg.text_content("#caps"))
        await pg.clock.run_for(2500)
        await pg.select_option("#persona","stern");await pg.click("#start");await pg.clock.run_for(400)
        t=(await pg.evaluate("window.__tts"))[-1]
        check("greeting spoken in Claude's voice with the accent",t["o"]["language"]=="hi" and "pasted the problem" in t["t"],t["t"][:80])
        check("mic is off while the interviewer talks",await pg.evaluate("window.__micState()")=="idle" and await pg.text_content("#live")=="Mic off while they talk",await pg.text_content("#live"))
        await pg.click("#code");await pg.keyboard.type("x");await pg.clock.run_for(100)
        check("typing while they talk doesn't cut them off",await pg.evaluate("window.__micState()")=="idle" and await pg.evaluate("window.__ttsStops")==0)
        await pg.clock.run_for(2500)
        check("after they finish: 'press any key to talk'",await pg.text_content("#live")=="Press any key to talk" and await pg.text_content("#state")=="Your turn",(await pg.text_content("#live"),await pg.text_content("#state")))
        await pg.mouse.click(600,40);await pg.clock.run_for(200)
        check("a click turns the mic on",await pg.evaluate("window.__micState()")=="listening" and "Mic live" in await pg.text_content("#live"))
        await pg.evaluate("window.__say('can I assume the input fits in memory')");await pg.clock.run_for(3000)
        c=await pg.evaluate("window.__calls")
        check("interviewer told they're a non-native speaker and to talk naturally","English is your second language (your first is Hindi)" in c[-1]["first"] and "natural filler" in c[-1]["first"])
        n=len(await pg.evaluate("window.__tts"))
        await pg.clock.run_for(300)
        check("reply spoken with Claude's voice, mic stopped first (no 'busy')",len(await pg.evaluate("window.__tts"))>=n and (await pg.evaluate("window.__tts"))[-1]["t"].startswith("Sure"),(await pg.evaluate("window.__tts"))[-1]["t"][:40])
        await pg.clock.run_for(2500)
        check("then 'press any key' again",await pg.text_content("#live")=="Press any key to talk")
        await pg.keyboard.press("a");await pg.clock.run_for(200)
        check("typing a key turns the mic on",await pg.evaluate("window.__micState()")=="listening")
        await pg.evaluate("window.__ttsBlock=true;window.__say('what about duplicates in the input')");await pg.clock.run_for(3500)
        check("blocked voice: 'press any key to hear them'",await pg.text_content("#live")=="Press any key to hear them",await pg.text_content("#live"))
        n=len(await pg.evaluate("window.__tts"))
        await pg.mouse.click(600,40);await pg.clock.run_for(100)
        check("key press replays the line",len(await pg.evaluate("window.__tts"))==n+1)
        await pg.clock.run_for(2500)
        await pg.clock.run_for(85000)
        c=await pg.evaluate("window.__calls")
        check("long silence with mic off: interviewer told",any("Their microphone is off" in x["lu"] for x in c))
        stops=await pg.evaluate("window.__ttsStops")
        await pg.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))")
        check("closing stops Claude's voice",await pg.evaluate("window.__ttsStops")>stops and await pg.is_visible("#home"))
        check("no page errors",not errs,errs)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
sys.exit(1 if FAIL else 0)
