import base64, json, asyncio, sys
from playwright.async_api import async_playwright
html=open('/home/user/work/index.html').read()
bank=base64.b64encode(open('/mnt/project-files/problem-bank/problems.json','rb').read()).decode()
mock=r"""<script>
window.__calls=[];window.__spoken=[];window.__dictLog=[];window.__cancels=0;window.__maxQ=0;window.__vis="visible";window.__noRaf=false;
(function(){
Object.defineProperty(Document.prototype,"visibilityState",{get(){return window.__vis},configurable:true});
Object.defineProperty(Document.prototype,"hidden",{get(){return window.__vis==="hidden"},configurable:true});
window.__setVis=v=>{window.__vis=v;document.dispatchEvent(new Event("visibilitychange"))};
const _raf=window.requestAnimationFrame.bind(window);
window.requestAnimationFrame=cb=>window.__noRaf?0:_raf(cb);
const card={verdict:"Lean No Hire",level:"L3",headline:"Good start, ran out of time.",outcome:"x",dimensions:[{name:"Coding",rating:"Lean No Hire",comment:"ok"}],strengths:["a"],improve:["b"],moments:[],next:"c"};
function lastUser(input){return Array.isArray(input)?input[input.length-1].content:String(input)}
async function sample(input,opts){
  const lu=lastUser(input);window.__calls.push({lu,len:Array.isArray(input)?input.length:0,first:Array.isArray(input)?input[0].content:"",all:Array.isArray(input)?input.map(m=>m.content).join("\n#####\n"):""});
  if(typeof input==="string"&&input.includes("single word"))return {text:"ready"};
  if(typeof input==="string")return {text:"Use a dict.\n```py\nseen={}\n```"};
  let t="Sure. Timestamps are integers and never go backwards. What's your approach? [[FOLLOWUP]]";
  if(/hasn't spoken|window was hidden|If you haven't asked|Time to move on/.test(lu))t="[[SILENT]]";
  if(/INTRO_DONE/.test(lu))t="Nice to meet you. Okay, I'm pasting the problem into the doc now, take a minute to read it. [[PASTE_PROBLEM]]";
  if(/PASTEEX/.test(lu))t="Sure, I've put it at the bottom of the doc. [[DOC]]Example 2:\n  input: nums = [3, 1, 2]\n  output: 6[[/DOC]] Have a look.";
  if(/SEENIT/.test(lu))t="Thanks for telling me. Let's do a different one then. I'm putting it at the bottom of the doc. [[SWITCH_PROBLEM]]";
  if(/now pasted at the top/.test(lu))t="I've put the problem in the doc. Have a read.";
  if(/SLOWREPLY/.test(lu)&&!/compare/.test(lu))t="Okay, keep going, I am following along with you here and listening.";
  const delay=/SLOWREPLY/.test(lu)?3000:400;
  return await new Promise((res,rej)=>{
    let i=0;const step=()=>{ if(opts.signal&&opts.signal.aborted){rej({code:"aborted"});return}
      i+=12; if(opts.onText)opts.onText({text:t.slice(0,i),delta:""});
      if(i>=t.length)res({text:t}); else setTimeout(step,delay/8)};
    opts.signal&&opts.signal.addEventListener("abort",()=>rej({code:"aborted"}));
    setTimeout(step,/SLOWREPLY/.test(lu)&&!/compare/.test(lu)?2500:50);
  });
}
sample.json=async(input)=>{window.__calls.push({json:true,lu:input});return card};
const B=Uint8Array.from(atob("BANK"),c=>c.charCodeAt(0));
const files={read:async(p)=>{if(p!=="problem-bank/problems.json")throw {code:"not_found"};return {bytes:B,size:B.length,revision:"1"}},list:async()=>({entries:[]})};
let P=()=>{},F=()=>{},ST=()=>{},state="idle";
window.__inGesture=false;
["keydown","pointerdown"].forEach(t=>window.addEventListener(t,()=>{window.__inGesture=true;setTimeout(()=>{window.__inGesture=false},0)},true));
const dictation={start:async()=>{if(window.__needGesture&&!window.__inGesture){window.__dictLog.push("refused");throw {code:"no_gesture"}}window.__dictLog.push("start");state="listening";ST({state:"listening"})},stop:async()=>{window.__dictLog.push("stop");state="idle";ST({state:"idle",reason:"stopped"})},
  onPartial:cb=>{P=cb},onFinal:cb=>{F=cb},onState:cb=>{ST=cb}};
window.__say=(t)=>{if(state!=="listening")return "not listening";P({text:t.split(" ").slice(0,2).join(" ")});F({text:t});return "ok"};
window.__dictStop=(reason)=>{state="idle";ST({state:"idle",reason})};
window.__micState=()=>state;
const voices=window.__voices||[
 {name:"Samantha",lang:"en-US",voiceURI:"com.apple.voice.compact.en-US.Samantha"},
 {name:"Ava (Premium)",lang:"en-US",voiceURI:"com.apple.voice.premium.en-US.Ava"},
 {name:"Daniel",lang:"en-GB",voiceURI:"com.apple.voice.compact.en-GB.Daniel"},
 {name:"Daniel (Enhanced)",lang:"en-GB",voiceURI:"com.apple.voice.enhanced.en-GB.Daniel"},
 {name:"Karen",lang:"en-AU",voiceURI:"com.apple.voice.compact.en-AU.Karen"},
 {name:"Karen (Premium)",lang:"en-AU",voiceURI:"com.apple.voice.premium.en-AU.Karen"},
 {name:"Lee (Premium)",lang:"en-AU",voiceURI:"com.apple.voice.premium.en-AU.Lee"},
 {name:"Tessa (Enhanced)",lang:"en-ZA",voiceURI:"com.apple.voice.enhanced.en-ZA.Tessa"},
 {name:"Isha (Premium)",lang:"en-IN",voiceURI:"com.apple.voice.premium.en-IN.Isha"},
 {name:"Rishi (Enhanced)",lang:"en-IN",voiceURI:"com.apple.voice.enhanced.en-IN.Rishi"},
 {name:"Rishi",lang:"en-IN",voiceURI:"com.apple.voice.compact.en-IN.Rishi"},
 {name:"Moira",lang:"en-IE",voiceURI:"com.apple.voice.compact.en-IE.Moira"},
 {name:"Eddy (English (UK))",lang:"en-GB",voiceURI:"com.apple.eloquence.en-GB.Eddy"},
 {name:"Albert",lang:"en-US",voiceURI:"com.apple.speech.synthesis.voice.Albert"},
 {name:"Fiona",lang:"en-GB-u-sd-gbsct",voiceURI:"com.apple.voice.compact.en-GB-u-sd-gbsct.Fiona"},
 {name:"Lili (Premium)",lang:"zh-CN",voiceURI:"com.apple.voice.premium.zh-CN.Lili"},
 {name:"Tarik (Enhanced)",lang:"ar-001",voiceURI:"com.apple.voice.enhanced.ar-001.Tarik"},
 {name:"Anna",lang:"de-DE",voiceURI:"com.apple.voice.compact.de-DE.Anna"}];
window.SpeechSynthesisUtterance=function(t){this.text=t};
let q=[];
const ss={getVoices:()=>voices,addEventListener(){},speaking:false,
  speak(u){window.__spoken.push({t:u.text,v:u.voice&&u.voice.name,r:u.rate});q.push(u);window.__maxQ=Math.max(window.__maxQ,q.filter(x=>x.text.trim()).length);if(q.length===1)run()},
  cancel(){window.__cancels++;const old=q;q=[];old.forEach(u=>u.onerror&&u.onerror({}))}};
window.__ssQ=()=>q.length;
function run(){if(!q.length)return;const u=q[0];const ms=60*(u.text.split(" ").length);setTimeout(()=>{if(q[0]!==u)return;q.shift();u.onend&&u.onend({});run()},ms)}
Object.defineProperty(window,"speechSynthesis",{value:ss,configurable:true});
const caps={sample,files,dictation};
window.claude={use:async n=>caps[n]||null};
})();
</script>""".replace("BANK",bank)
html=html.replace("<script>\n{",mock+"\n<script>\n{",1)
open('l.html','w').write(html)

FAIL=[]
def check(name,cond,extra=""):
    print(("PASS " if cond else "FAIL ")+name+(" | "+str(extra) if extra!="" else ""))
    if not cond: FAIL.append(name)

async def newpage(b,w=1280,h=820):
    pg=await b.new_page(viewport={"width":w,"height":h})
    errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.clock.install()
    await pg.goto("file:///home/user/test/l.html")
    await pg.clock.run_for(500)
    return pg,errs
async def calls(pg): return await pg.evaluate("window.__calls")
async def spoken(pg): return await pg.evaluate("window.__spoken")
async def doc(pg): return await pg.input_value("#code")

async def test_stern(b):
    print("\n== stern coding round: pasted at once, live talk, hide and close ==")
    pg,errs=await newpage(b)
    check("voice options are Mac + Claude, Mac only, Claude only; Mac when Claude's voice isn't offered",sorted(await pg.eval_on_selector_all("#engine option","o=>o.map(x=>x.value)"))==["claude","mac","mix"] and await pg.input_value("#engine")=="mac")
    print("accents:",await pg.eval_on_selector_all("#accent option","o=>o.map(x=>x.textContent)"))
    await pg.select_option("#persona","stern");await pg.select_option("#accent","gb")
    await pg.click("#start");await pg.clock.run_for(300)
    d=await doc(pg)
    check("problem pasted at the top of the doc at once",d.startswith("PROBLEM\n\n"),d[:120].replace("\n"," / "))
    check("no chat log, caption or problem panel in the room",await pg.evaluate("!document.getElementById('log')&&!document.getElementById('caption')&&!document.getElementById('probText')"))
    check("interviewer line hidden (voice engine)",not await pg.is_visible("#iline"))
    check("AI panel hidden in coding round",not await pg.is_visible("#assist"))
    sp=await spoken(pg)
    check("only one utterance in the system voice queue",await pg.evaluate("window.__maxQ")<=1,await pg.evaluate("window.__maxQ"))
    n0=len(await calls(pg))
    echo=[x["t"] for x in sp if x["t"].strip()][0]
    await pg.evaluate(f"window.__say({json.dumps(echo)})");await pg.clock.run_for(2500)
    check("echo of the interviewer's own voice ignored",len(await calls(pg))==n0)
    await pg.clock.run_for(30000)
    sp=await spoken(pg)
    check("greeting says the problem is in the doc"," ".join(x["t"] for x in sp).find("pasted the problem")>=0,[x["t"] for x in sp][:4])
    await pg.evaluate("window.__say('can I assume the timestamps are integers')");await pg.clock.run_for(3000)
    c=await calls(pg)
    check("candidate question sent with the doc",len(c)>n0 and "The shared doc right now" in c[-1]["all"] and "PROBLEM" in c[-1]["all"],c[-1]["lu"][:120].replace("\n"," / "))
    check("rules say the problem is already pasted","already pasted at the top of the shared doc" in c[-1]["first"])
    await pg.clock.run_for(20000)
    check("reply spoken without tags",any("approach" in x["t"] for x in await spoken(pg)) and not any("[[" in x["t"] for x in await spoken(pg)))
    await pg.click("#code");await pg.keyboard.press("Control+End");await pg.keyboard.type("def forward(): pass")
    await pg.clock.run_for(152000)
    c=await calls(pg)
    check("quiet-coding check-in after 150 s (stern)","hasn't spoken" in c[-1]["lu"] and "writing in the shared doc" in c[-1]["lu"])
    await pg.evaluate("window.__say('SLOWREPLY so first I store the last time')");await pg.clock.run_for(1700)
    n1=len(await calls(pg))
    await pg.evaluate("window.__say('and then compare with ten seconds')");await pg.clock.run_for(3200);await pg.clock.run_for(4000)
    c=await calls(pg)
    check("reply aborted when candidate keeps talking, both parts re-sent",len(c)-n1==1 and "SLOWREPLY" in c[-1]["lu"] and "compare" in c[-1]["lu"],len(c)-n1)
    await pg.evaluate("window.__dictStop('error')");await pg.clock.run_for(300)
    check("mic restarts by itself after a drop",(await pg.evaluate("window.__dictLog"))[-1]=="start" and "live" in (await pg.text_content("#live")).lower())
    await pg.click("#muteBtn");await pg.clock.run_for(100);m1=await pg.text_content("#live")
    await pg.click("#muteBtn");await pg.clock.run_for(100);m2=await pg.text_content("#live")
    check("mute and unmute",m1=="Muted" and "Mic live" in m2,(m1,m2))
    await pg.clock.run_for(20000)
    await pg.screenshot(path="room_v5.png")
    # hidden briefly: pause everything, then resume
    nc,ns,can=len(await calls(pg)),len(await spoken(pg)),await pg.evaluate("window.__cancels")
    await pg.evaluate("window.__setVis('hidden')");await pg.clock.run_for(300)
    check("hidden: call paused",await pg.text_content("#state")=="Paused")
    check("hidden: mic stopped",await pg.evaluate("window.__micState()")=="idle")
    check("hidden: voice cancelled",await pg.evaluate("window.__cancels")>can)
    await pg.evaluate("window.__say('this should not be heard')")
    await pg.clock.run_for(10000)
    check("hidden: no Claude calls, no speech",len(await calls(pg))==nc and len(await spoken(pg))==ns,(len(await calls(pg))-nc,len(await spoken(pg))-ns))
    await pg.evaluate("window.__setVis('visible')");await pg.clock.run_for(2500)
    check("back within 20 s: call resumes and mic restarts",await pg.text_content("#state")!="Paused" and await pg.evaluate("window.__micState()")=="listening",await pg.text_content("#state"))
    c=await calls(pg)
    check("interviewer told about the pause","window was hidden" in c[-1]["lu"])
    # page no longer drawn (panel closed but page kept alive): frames stop
    await pg.evaluate("window.__noRaf=true");await pg.clock.run_for(3000)
    check("frames stopped: call paused",await pg.text_content("#state")=="Paused" and await pg.evaluate("window.__micState()")=="idle")
    await pg.evaluate("window.__noRaf=false");await pg.clock.run_for(1500)
    check("frames back: call resumes",await pg.text_content("#state")!="Paused")
    # hidden for good: ends after 20 s
    await pg.clock.run_for(5000)
    await pg.evaluate("window.__setVis('hidden')");await pg.clock.run_for(21500)
    nc,ns=len(await calls(pg)),len(await spoken(pg))
    check("hidden 20 s: interview ended, back on the home screen",await pg.is_visible("#home") and not await pg.is_visible("#room") and not await pg.is_visible("#score"))
    check("hidden 20 s: mic off",await pg.evaluate("window.__micState()")=="idle")
    await pg.evaluate("window.__setVis('visible')")
    await pg.clock.run_for(600000)
    check("after it ended: nothing runs for 10 min (no calls, speech or mic)",len(await calls(pg))==nc and len(await spoken(pg))==ns and await pg.evaluate("window.__micState()")=="idle",(len(await calls(pg))-nc,len(await spoken(pg))-ns))
    print("home note:",await pg.text_content("#caps"))
    check("no page errors",not errs,errs)

async def test_friendly(b):
    print("\n== friendly coding round: small talk first, then paste; close mid-reply ==")
    pg,errs=await newpage(b)
    await pg.select_option("#persona","friendly")
    await pg.click("#start");await pg.clock.run_for(300)
    check("doc blank before the paste, like a fresh interview pad",await doc(pg)=="" and await pg.get_attribute("#code","placeholder")=="")
    await pg.clock.run_for(30000)
    sp=" ".join(x["t"] for x in await spoken(pg))
    check("greeting asks for an introduction","about yourself" in sp,sp[:200])
    await pg.click("#code");await pg.keyboard.type("my notes: hello")
    await pg.evaluate("window.__say('hi I am a software engineer working on payments INTRO_DONE')");await pg.clock.run_for(3500)
    d=await doc(pg)
    check("interviewer pasted the problem after the intro",d.startswith("PROBLEM\n\n"),d[:80].replace("\n"," / "))
    check("candidate's own notes kept under the problem",d.rstrip().endswith("my notes: hello"))
    c=await calls(pg)
    check("rules tell a chatty interviewer to paste with the tag","[[PASTE_PROBLEM]]" in c[-1]["first"] and "short introduction" in c[-1]["first"])
    await pg.clock.run_for(1500)
    check("no tags spoken",not any("[[" in x["t"] for x in await spoken(pg)))
    await pg.screenshot(path="friendly_v5.png")
    # close the window while the interviewer is mid-reply
    await pg.clock.run_for(20000)
    await pg.evaluate("window.__say('SLOWREPLY so my plan is a hash map')");await pg.clock.run_for(1700)
    can=await pg.evaluate("window.__cancels")
    await pg.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:false}))")
    nc,ns=len(await calls(pg)),len(await spoken(pg))
    check("close: voice cancelled",await pg.evaluate("window.__cancels")>can)
    check("close: mic off",await pg.evaluate("window.__micState()")=="idle")
    await pg.clock.run_for(600000)
    check("close: nothing runs afterwards (no calls, speech or mic for 10 min)",len(await calls(pg))==nc and len(await spoken(pg))==ns and await pg.evaluate("window.__micState()")=="idle",(len(await calls(pg))-nc,len(await spoken(pg))-ns))
    check("close: interview ended",await pg.is_visible("#home"))
    check("no page errors",not errs,errs)

async def test_neutral(b):
    print("\n== neutral coding round: nudge, then the app pastes if the interviewer doesn't; time runs out ==")
    pg,errs=await newpage(b)
    await pg.select_option("#persona","neutral")
    await pg.click("#start");await pg.clock.run_for(300)
    await pg.clock.run_for(102000)
    c=await calls(pg)
    check("nudge to paste after ~100 s",any("Time to move on from the introductions" in x["lu"] for x in c))
    check("not pasted yet (interviewer stayed quiet)",await doc(pg)=="")
    await pg.clock.run_for(92000)
    d=await doc(pg)
    check("app pastes the problem itself 90 s later",d.startswith("PROBLEM"))
    c=await calls(pg)
    check("interviewer told the problem is pasted",any("now pasted at the top" in x["lu"] for x in c))
    await pg.clock.fast_forward(45*60*1000);await pg.clock.run_for(2000)
    check("45:00 ends the interview and scores it",await pg.is_visible("#score"))
    sc=[x for x in await calls(pg) if x.get("json")]
    check("score prompt: intros aren't a weakness, sees pasted problem",bool(sc) and "introductions" in sc[-1]["lu"] and "PROBLEM" in sc[-1]["lu"])
    print("meta:",await pg.text_content("#sMeta"))
    check("no page errors",not errs,errs)

async def test_ai(b):
    print("\n== AI round: problem and starter code pasted, assistant beside the doc ==")
    pg,errs=await newpage(b)
    await pg.select_option("#persona","silent")
    await pg.click("#btabs button[data-b=ai]")
    item=pg.locator("#blist details",has_text="small repo")
    await item.locator("summary").click();await item.locator("button.primary").click();await pg.clock.run_for(500)
    d=await doc(pg)
    check("problem + starter code pasted",d.startswith("PROBLEM") and d.count("-"*40)==2 and "def " in d,d[:300].replace("\n"," / "))
    check("assistant panel visible beside the doc",await pg.is_visible("#assist") and "ai" in (await pg.get_attribute("#work","class")))
    box1=await pg.locator(".doc").bounding_box();box2=await pg.locator("#assist").bounding_box()
    check("assistant is a right-hand column",box2["x"]>box1["x"]+box1["width"]-2,(box1,box2))
    await pg.fill("#aq","what is wrong with the mask function?");await pg.click("#aSend");await pg.clock.run_for(4000)
    c=await calls(pg)
    check("interviewer sees the prompt and the answer",any("typed this prompt to the AI assistant" in x["lu"] and "The AI assistant answered" in x["lu"] for x in c))
    await pg.screenshot(path="ai_v5.png")
    await pg.set_viewport_size({"width":700,"height":800});await pg.clock.run_for(200)
    box1=await pg.locator(".doc").bounding_box();box2=await pg.locator("#assist").bounding_box()
    check("narrow window: assistant stacks under the doc",box2["y"]>=box1["y"]+box1["height"]-2)
    await pg.screenshot(path="ai_narrow_v5.png")
    check("no page errors",not errs,errs)

async def test_beh(b):
    print("\n== Googlyness, friendly: intro first, no paste, private notes ==")
    pg,errs=await newpage(b)
    await pg.select_option("#persona","friendly")
    await pg.click(".choice[data-r=beh]");await pg.click("#start");await pg.clock.run_for(300)
    check("doc is private notes",await pg.text_content("#docTitle")=="Your notes" and await doc(pg)=="")
    await pg.clock.run_for(182000)
    c=await calls(pg)
    check("nudge to ask the first question after the intro",any("If you haven't asked the first main question" in x["lu"] for x in c))
    check("doc never sent in a spoken round",not any("The shared doc right now" in x.get("all","") for x in c))
    check("nothing pasted",await doc(pg)=="")
    check("no page errors",not errs,errs)

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for t in [test_stern,test_friendly,test_neutral,test_ai,test_beh]:
            try: await t(b)
            except Exception as e:
                FAIL.append(t.__name__+" crashed");print("CRASH",t.__name__,e)
        await b.close()
    print("\nFAILED:",FAIL if FAIL else "none")
asyncio.run(main())
