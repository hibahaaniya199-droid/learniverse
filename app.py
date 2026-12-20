
# LEARNIVERSE LIVE - HAANIYA TECH - FINAL
# Cute 3D woman teacher. Talk continuously, she listens, answers, writes, shows 3D examples.
# Render Environment: TAVILY_API_KEY + GROQ_API_KEY
from flask import Flask, request, jsonify
import os, re, urllib.request, json as _json
app = Flask(__name__)

@app.after_request
def cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return r

TAVILY_KEY = os.environ.get("TAVILY_API_KEY", "")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
EXAMPLES = "plant pizza earth rocket water heart money clock house car book carbon triangle atom magnet bulb cell volcano cloud none"
MOOD = {"happy":"Learner HAPPY: energetic, one challenge.","sad":"Learner SAD: gentle, slow, encourage first.",
"tired":"Learner TIRED: very short, one idea.","confused":"Learner CONFUSED: tiny steps, daily example.",
"angry":"Learner ANGRY: calm, short.","neutral":"Learner NEUTRAL: warm and clear."}

def facts(q):
    if TAVILY_KEY:
        try:
            data = _json.dumps({"api_key":TAVILY_KEY,"query":q,"search_depth":"advanced","max_results":3,"include_answer":True})
            req = urllib.request.Request("https://api.tavily.com/search", data=data.encode(), headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req, timeout=12) as r:
                d = _json.loads(r.read().decode())
                t = (d.get("answer") or "") + " "
                for i in d.get("results", [])[:2]:
                    t += (i.get("content") or "")[:500] + " "
                if len(t.strip()) > 50:
                    return t.strip()
        except Exception as e:
            print(e)
    return "Teach from general knowledge."

def clean(t):
    t = re.sub(r"\$+", "", str(t))
    t = t.replace("\\", " ").replace("*", "").replace("#", "").replace("`", "")
    t = re.sub(r"\^2\b", " squared", t)
    t = re.sub(r"\^3\b", " cubed", t)
    t = t.replace("^", " power ")
    return re.sub(r"\s+", " ", t).strip()

KEYMAP = [
 ("carbon coke coal charcoal diamond graphite allotrope", "carbon"),
 ("photosynthesis plant leaf chlorophyll", "plant"),
 ("fraction pizza half quarter", "pizza"),
 ("earth planet globe geography continent", "earth"),
 ("rocket space satellite moon mars", "rocket"),
 ("water rain evaporation condensation", "cloud"),
 ("heart blood circulation", "heart"),
 ("money profit loss interest percent", "money"),
 ("time clock hour minute", "clock"),
 ("house home building", "house"),
 ("car motion speed velocity friction", "car"),
 ("book literature poem story", "book"),
 ("triangle pythagoras trigonometry hypotenuse", "triangle"),
 ("atom electron proton neutron nucleus", "atom"),
 ("magnet magnetic field", "magnet"),
 ("light bulb electricity circuit current voltage", "bulb"),
 ("cell mitochondria biology organism", "cell"),
 ("volcano earthquake lava", "volcano"),
]
def pick_example(text, ai_ex):
    t = " " + text.lower() + " "
    for keys, ex in KEYMAP:
        if any(k in t for k in keys.split()):
            return ex
    return ai_ex if ai_ex in EXAMPLES.split() else "none"

def teach(q, level, mood, history=""):
    f = facts(q)
    if not GROQ_KEY:
        return {"steps":[q, f[:700], "Real life example: connect it to your home.", "Summary: "+f[:220]], "example":"none"}
    p = (f"You are LEARNI, a live cute human teacher in LEARNIVERSE by HAANIYA TECH. Teach LITERALLY ANYTHING to ANYONE. "
         f"NCERT RULE: school topics in exact NCERT textbook way, class and chapter name, board exam points. "
         f"Level: {level}. {MOOD.get(mood, MOOD['neutral'])} "
         f"LANGUAGE: reply in SAME language and script as question. Hinglish = Hinglish. "
         f"Conversation so far: {history}. Question: {q}. Facts: {f[:1500]}. "
         f"If casual talk, steps = natural friendly reply 1-2 lines, example none. "
         f"If follow-up, continue same topic. "
         f"Reply ONLY JSON: {{\"steps\":[\"l1\",\"l2\",\"l3\",\"l4\",\"l5\",\"l6\"],\"example\":\"one word\"}} "
         f"6 short lines: real-life hook, simple meaning, real-life example, step by step, now you try, summary. "
         f"example ONE of: {EXAMPLES}. NEVER use dollar signs, LaTeX, backslashes, asterisks or markdown. "
         f"Write maths in plain words: x squared, square root of 2, 3 upon 4, theta. Board lines must be speakable plain text.")
    try:
        data = _json.dumps({"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":p}],"temperature":0.7,"max_tokens":1100})
        req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=data.encode(),
              headers={"Content-Type":"application/json","Authorization":"Bearer "+GROQ_KEY})
        with urllib.request.urlopen(req, timeout=25) as r:
            a = _json.loads(r.read().decode())["choices"][0]["message"]["content"]
            d = _json.loads(re.search(r"\{.*\}", a, re.S).group(0))
            steps = [clean(x) for x in d.get("steps", []) if clean(x)][:6]
            ex = str(d.get("example", "balls")).lower().strip()
            if ex not in EXAMPLES.split():
                ex = "none"
            if steps:
                return {"steps":steps, "example":pick_example(q+" "+" ".join(steps), ex)}
    except Exception as e:
        print(e)
    return {"steps":[q, f[:700], "Real life example: connect it to your home.", "Summary: "+f[:220]], "example":"none"}

@app.route("/api/ask", methods=["POST","OPTIONS"])
def ask():
    if request.method == "OPTIONS":
        return jsonify({"ok":True})
    d = request.json or {}
    q = (d.get("question") or "").strip()
    if not q:
        return jsonify({"steps":["Ask me anything."],"example":"none","text":"Ask me anything."}), 400
    out = teach(q, d.get("level","Anyone"), (d.get("mood") or "neutral").lower(), str(d.get("history",""))[:1200])
    out["text"] = " ".join(out["steps"])
    return jsonify(out)

@app.route("/health")
def health():
    return jsonify({"ok":True,"tavily":bool(TAVILY_KEY),"groq":bool(GROQ_KEY)})

@app.route("/")
def home():
    return HTML

HTML = r"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE LIVE</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial;background:radial-gradient(1000px 620px at 12% 0%,#432b8f,#0c0c22 62%);color:#fff}
header{height:60px;display:flex;align-items:center;justify-content:space-between;padding:0 20px;background:#ffffff12;border-bottom:1px solid #ffffff24}
main{display:grid;grid-template-columns:44% 56%;height:calc(100vh - 60px)}@media(max-width:900px){main{grid-template-columns:1fr;height:auto}}
.stage{position:relative;overflow:hidden;background:linear-gradient(180deg,#2e2e6b,#191940 72%,#12122e);min-height:600px}
#wrap{position:absolute;bottom:26px;left:6%;width:min(390px,82%);transition:left 2.3s ease-in-out;z-index:3}
#avatar3d{width:100%;height:545px;display:block}
#loading{position:absolute;inset:auto 0 46% 0;text-align:center;font-weight:800;color:#e9d5ff}
#speech{position:absolute;top:16px;left:16px;right:16px;background:#fffffff4;color:#1e1b4b;border-radius:20px;padding:15px 17px;line-height:1.55;z-index:4;min-height:62px;box-shadow:0 14px 34px #0007}
#cam{position:absolute;right:14px;bottom:104px;width:116px;border-radius:16px;border:2px solid #34d399;background:#000;z-index:5}
.controls{position:absolute;left:14px;bottom:14px;z-index:6;display:flex;gap:8px;align-items:center}
button{border:0;border-radius:999px;padding:12px 18px;font-weight:800;cursor:pointer}
.talk{background:linear-gradient(135deg,#22c55e,#14b8a6);color:#fff;font-size:16px}
.talk.on{background:linear-gradient(135deg,#ef4444,#f97316)}
.primary{background:linear-gradient(135deg,#8b5cf6,#ec4899);color:#fff}
.ghost{background:#ffffff1c;color:#fff;border:1px solid #ffffff2c}
#state{color:#6ee7b7;font-weight:800}
.right{display:flex;flex-direction:column;padding:16px;gap:14px;overflow:auto}
.card{background:#fff;border-radius:24px;padding:16px;color:#111;box-shadow:0 18px 42px #0007}
.ask{background:#1d1d3df0;color:#fff;border:1px solid #ffffff22}
.boardWrap{position:relative}
#board{width:100%;height:400px;display:block;touch-action:none;cursor:crosshair;border-radius:14px;background:#fff}
#penCursor{position:absolute;width:26px;height:26px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fda4af,#e11d48);display:none;z-index:3;pointer-events:none;transform:translate(-50%,-50%)}
.tools{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin-bottom:10px}.tools button{background:#ede9fe;color:#4c1d95;padding:9px 14px}
.row{display:flex;gap:8px}input,select{padding:13px;border-radius:14px;border:1px solid #ffffff2c;background:#12122b;color:#fff}#q{flex:1}
#chat{max-height:150px;overflow:auto;margin-top:10px}.msg{padding:11px 14px;border-radius:16px;margin:8px 0;line-height:1.55}.user{background:#7c3aed;margin-left:34px}.ai{background:#2b2b55}
#mood{color:#fda4af;font-weight:800;background:#ffffff14;padding:7px 13px;border-radius:999px}
</style></head><body>
<header><b>LEARNIVERSE LIVE - HAANIYA TECH</b><span id="mood">Face: reading...</span></header>
<main>
<section class="stage">
<div id="speech">Hello! I am LEARNI. Press Talk to LEARNI and speak to me.</div>
<div id="wrap"><canvas id="avatar3d"></canvas><div id="loading">LEARNI is coming...</div></div>
<video id="cam" autoplay muted playsinline></video>
<div class="controls"><button class="talk" id="talkBtn" onclick="toggleTalk()">Talk to LEARNI</button><span id="state"></span></div>
</section>
<section class="right">
<div class="card">
<div class="tools"><b>Live Whiteboard</b>
<input type="color" id="pen" value="#111111" style="width:48px;padding:2px;background:#fff">
<button onclick="tool='pen'">Pen</button><button onclick="tool='eraser'">Eraser</button>
<button onclick="bg()">Clear</button>
<button onclick="readBoard()" style="background:#22c55e;color:#fff">Read My Board</button></div>
<div class="boardWrap"><canvas id="board" width="1000" height="580"></canvas><div id="penCursor"></div></div>
</div>
<div class="card ask">
<div class="row"><select id="level"><option>Anyone - Auto Level</option><option>Small Child</option><option>Grade 5</option><option>Grade 8</option><option>Grade 10</option><option>Grade 12</option><option>College</option><option>Adult</option><option>Expert / PHD</option></select></div>
<div class="row" style="margin-top:9px"><input id="q" placeholder="Or type anything, in any language..." onkeydown="if(event.key==='Enter')sendMsg()">
<button class="primary" onclick="sendMsg()">Teach Me</button></div>
<div style="display:flex;gap:7px;flex-wrap:wrap;margin-top:10px">
<button class="ghost" onclick="sendDirect('NCERT Class 10 Science Light Reflection and Refraction')">NCERT 10 Science</button>
<button class="ghost" onclick="sendDirect('NCERT Class 10 Maths Trigonometry')">NCERT 10 Maths</button>
<button class="ghost" onclick="sendDirect('NCERT Class 10 Social Science Nationalism in India')">NCERT 10 SST</button>
<button class="ghost" onclick="sendDirect('NCERT Class 9 Science Motion')">NCERT 9 Science</button>
</div>
<div id="chat"></div></div>
</section></main>
<script src="https://cdn.jsdelivr.net/npm/face-api.js@0.22.2/dist/face-api.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let mood="neutral",lastMood="",tool="pen",greeted=false,talkMode=false,rec=null,lastHeard="",busy=false,lastSpoken="";
let lastSteps=[],lastExample="none",lastQuestion="",history=[];
const REACT={happy:"You look happy! Challenge mode today.",sad:"You look sad. It is okay, I will teach slowly and easily.",tired:"You look tired. Only a short light lesson today.",confused:"You look confused. I will explain again with a real-life example.",angry:"You look upset. We will go calmly, one step at a time.",neutral:"I can see you. Talk to me, I will teach according to your mood."};
function setSpeech(t){document.getElementById("speech").textContent=t}
function setState(t){document.getElementById("state").textContent=t}
let voices=[];function loadVoices(){voices=speechSynthesis.getVoices()}
if("speechSynthesis" in window){loadVoices();speechSynthesis.onvoiceschanged=loadVoices}
function pickVoice(text){
 let lang=/[\u0C00-\u0C7F]/.test(text)?"te":/[\u0900-\u097F]/.test(text)?"hi":/[\u0B80-\u0BFF]/.test(text)?"ta":/[\uAC00-\uD7A3]/.test(text)?"ko":"en";
 let pool=voices.filter(v=>v.lang&&v.lang.toLowerCase().startsWith(lang));
 let female=["aria","jenny","zira","samantha","google us english","ana","female","sara","emma","joanna","priya","heera","swara"];
 return {voice:pool.find(v=>female.some(n=>v.name.toLowerCase().includes(n)))||pool[0]||null,lang:lang==="en"?"en-US":lang};
}
function speak(text){
 return new Promise(done=>{
  text=text.replace(/\$+/g,"").replace(/\\/g," ").replace(/[*#`]/g,"").replace(/\^2\b/g," squared").replace(/\^/g," power ");lastSpoken=text.toLowerCase();setSpeech(text);
  try{
   speechSynthesis.cancel();
   let u=new SpeechSynthesisUtterance(text),p=pickVoice(text);
   if(p.voice)u.voice=p.voice;u.lang=p.lang;u.pitch=1.15;u.rate=(mood==="sad"||mood==="tired")?0.88:0.98;
   window.avatarTalking=true;
   u.onend=()=>{window.avatarTalking=false;done()};
   u.onerror=()=>{window.avatarTalking=false;done()};
   speechSynthesis.speak(u);
   setTimeout(()=>{if(window.avatarTalking){window.avatarTalking=false;done()}},Math.max(4000,text.length*110));
  }catch(e){done()}
 });
}
function toggleTalk(){
 talkMode=!talkMode;let b=document.getElementById("talkBtn");
 if(talkMode){b.textContent="Stop Talking";b.classList.add("on");speak("I am listening. Talk to me.").then(listenNow)}
 else{b.textContent="Talk to LEARNI";b.classList.remove("on");setState("");try{rec&&rec.stop()}catch(e){}speechSynthesis.cancel();window.avatarTalking=false}
}
function listenNow(){
 if(!talkMode)return;
 let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){setSpeech("Voice talk needs Chrome.");return}
 if(rec&&rec._on)return;
 rec=new SR();rec.lang="en-IN";rec.interimResults=true;rec.continuous=true;
 setState("Listening...");window.avatarListening=true;
 rec.onstart=()=>{rec._on=true};
 rec.onresult=e=>{
  let interim="",finalTxt="";
  for(let i=e.resultIndex;i<e.results.length;i++){
   if(e.results[i].isFinal)finalTxt+=e.results[i][0].transcript;else interim+=e.results[i][0].transcript;
  }
  let heard=(finalTxt||interim).trim();if(!heard)return;
  let low=heard.toLowerCase();
  if(lastSpoken&&low.length>8&&lastSpoken.includes(low.slice(0,Math.min(24,low.length))))return;
  if(window.avatarTalking){
   if(/\b(stop|wait|learni|ruk|suno|question|doubt)\b/.test(low)){
    speechSynthesis.cancel();window.avatarTalking=false;busy=false;setSpeech("Yes? I am listening.");
    if(finalTxt&&finalTxt.trim().length>6){lastHeard=finalTxt.trim();sendDirect(lastHeard)}
   }
   return;
  }
  setSpeech("You: "+heard);
  if(finalTxt&&finalTxt.trim()&&finalTxt.trim()!==lastHeard&&!busy){
   lastHeard=finalTxt.trim();setState("Thinking...");sendDirect(lastHeard);
  }
 };
 rec.onerror=()=>{rec._on=false;if(talkMode)setTimeout(listenNow,800)};
 rec.onend=()=>{rec._on=false;if(talkMode)setTimeout(listenNow,350)};
 try{rec.start()}catch(e){rec._on=false;setTimeout(listenNow,800)}
}
async function autoFace(){
 try{
  const url="https://cdn.jsdelivr.net/gh/justadudewhohacks/face-api.js@master/weights";
  await faceapi.nets.tinyFaceDetector.loadFromUri(url);
  await faceapi.nets.faceExpressionNet.loadFromUri(url);
  let stream=await navigator.mediaDevices.getUserMedia({video:true,audio:false});
  document.getElementById("cam").srcObject=stream;
  setInterval(readFace,1500);
 }catch(e){document.getElementById("mood").textContent="Face: camera blocked"}
}
async function readFace(){
 let v=document.getElementById("cam");if(!v||v.readyState<2)return;
 try{
  let r=await faceapi.detectSingleFace(v,new faceapi.TinyFaceDetectorOptions()).withFaceExpressions();
  if(!r)return;let ex=r.expressions,map={happy:"happy",sad:"sad",angry:"angry",fearful:"confused",disgusted:"confused"};
  let best="neutral",score=0.42;
  for(let k in map)if(ex[k]>score){score=ex[k];best=map[k]}
  mood=ex.neutral>0.78?"neutral":best;
  document.getElementById("mood").textContent="Face: "+mood;
  if(mood!==lastMood){lastMood=mood;if(!greeted){greeted=true;if(!talkMode)speak(REACT[mood])}}
 }catch(e){}
}
window.addEventListener("load",autoFace);
let board=document.getElementById("board"),ctx=board.getContext("2d"),drawing=false;
function bg(){ctx.fillStyle="#fff";ctx.fillRect(0,0,board.width,board.height);ctx.strokeStyle="#e7e7ef";for(let y=66;y<board.height;y+=66){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(board.width,y);ctx.stroke()}}
bg();
function pos(e){let r=board.getBoundingClientRect();let x=e.touches?e.touches[0].clientX:e.clientX;let y=e.touches?e.touches[0].clientY:e.clientY;return{x:(x-r.left)*board.width/r.width,y:(y-r.top)*board.height/r.height}}
board.addEventListener("mousedown",e=>{drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)});
board.addEventListener("mousemove",e=>{if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineTo(p.x,p.y);ctx.stroke()});
window.addEventListener("mouseup",()=>drawing=false);
board.addEventListener("touchstart",e=>{e.preventDefault();drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)},{passive:false});
board.addEventListener("touchmove",e=>{e.preventDefault();if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineTo(p.x,p.y);ctx.stroke()},{passive:false});
board.addEventListener("touchend",()=>drawing=false);
async function readBoard(){setSpeech("I am reading your board...");try{let r=await Tesseract.recognize(board.toDataURL(),"eng");let t=(r.data.text||"").trim();if(t)sendDirect(t);else setSpeech("Write big and clear on the board.")}catch(e){setSpeech("I could not read the board.")}}
function wrapLines(text,max){let words=text.split(" "),lines=[],line="";for(let w of words){if((line+w).length>max){lines.push(line);line=""}line+=w+" "}if(line)lines.push(line);return lines}
async function writeLine(text,y){
 ctx.font="600 29px 'Comic Sans MS',cursive";ctx.fillStyle="#172554";
 let pen=document.getElementById("penCursor"),r=board.getBoundingClientRect();
 pen.style.display="block";let x=36;
 for(let ch of text){
  ctx.fillText(ch,x,y);
  pen.style.left=((x+14)/board.width*r.width)+"px";
  pen.style.top=((y-10)/board.height*r.height)+"px";
  x+=ctx.measureText(ch).width;window.avatarWriting=true;
  await new Promise(res=>setTimeout(res,26));
 }
 pen.style.display="none";window.avatarWriting=false;
}
async function teachLive(steps,example){
 if(window.showExample&&example!=="none"){window.showExample(example);window.lookingAtExample=true;
  await speak("Look here first. See this real-life example. Now I will teach you from this.");}
 if(window.walkTo)window.walkTo("board");
 await new Promise(r=>setTimeout(r,2350));
 window.lookingAtExample=false;
 bg();ctx.font="800 31px Arial";ctx.fillStyle="#6d28d9";
 ctx.fillText("LEARNI - "+mood.toUpperCase()+" MODE",34,48);
 let y=108;
 for(let step of steps.slice(0,6)){
  let speaking=speak(step);
  for(let line of wrapLines(step,52)){
   if(y>540){bg();y=108}
   await writeLine(line,y);y+=44;
  }
  await speaking;
  await new Promise(r=>setTimeout(r,240));
 }
 if(window.walkTo)window.walkTo("left");
}
function addMsg(who,t){let d=document.createElement("div");d.className="msg "+(who==="You"?"user":"ai");d.textContent=(who==="You"?"You: ":"LEARNI: ")+t;let c=document.getElementById("chat");c.appendChild(d);c.scrollTop=c.scrollHeight}
async function voiceCommand(q){
 let t=q.toLowerCase();
 if(/clear (the )?board/.test(t)){bg();await speak("Board cleared.");return true}
 if(/walk to (the )?board/.test(t)){if(window.walkTo)window.walkTo("board");await speak("Coming to the board.");return true}
 if(/come here|come to me/.test(t)){if(window.walkTo)window.walkTo("left");await speak("I am here.");return true}
 if(/repeat|again/.test(t)&&lastSteps.length){await teachLive(lastSteps,lastExample);return true}
 if(/quiz me|test me/.test(t)){await sendDirect("Quiz me one question at a time on "+(lastQuestion||"NCERT Class 10 Science"));return true}
 return false;
}
async function sendDirect(q){
 if(busy)return;busy=true;addMsg("You",q);
 if(await voiceCommand(q)){busy=false;if(talkMode)listenNow();return}
 lastQuestion=q;setState("Thinking...");
 setSpeech("Your mood is "+mood+". Let me show you with a real-life example...");
 try{
  let r=await fetch("/api/ask",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({question:q,level:document.getElementById("level").value,mood:mood,history:history.slice(-6).join(" | ")})});
  let j=await r.json();addMsg("LEARNI",j.text);
  history.push("Student: "+q);history.push("LEARNI: "+j.text);
  lastSteps=j.steps||[];lastExample=j.example||"none";
  if(talkMode)listenNow();
  await teachLive(lastSteps,lastExample);
 }catch(e){await speak("Connection problem. Please try again.")}
 busy=false;setState(talkMode?"Listening...":"");
 if(talkMode)listenNow();
}
function sendMsg(){let i=document.getElementById("q");let q=i.value.trim();if(!q)return;i.value="";sendDirect(q)}
</script>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const canvas=document.getElementById('avatar3d');
const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(33,0.72,0.1,100);camera.position.set(0,1.35,5.2);camera.lookAt(0,0.88,0);
scene.add(new THREE.HemisphereLight(0xffffff,0x334466,2.5));
const key=new THREE.DirectionalLight(0xffffff,2.4);key.position.set(2,4,4);scene.add(key);
const floor=new THREE.Mesh(new THREE.CircleGeometry(1.65,44),new THREE.MeshStandardMaterial({color:0x2c2c60}));
floor.rotation.x=-Math.PI/2;scene.add(floor);
let model=null,walking=false,clock=new THREE.Clock(),mixer=null,actions={},current=null,idleName=null;
let exampleGroup=new THREE.Group();exampleGroup.position.set(0.78,0.05,0.3);scene.add(exampleGroup);
function mat(c){return new THREE.MeshStandardMaterial({color:c,roughness:0.45})}
function add(mesh,x,y,z){mesh.position.set(x,y,z);exampleGroup.add(mesh);return mesh}
window.showExample=function(type){
 while(exampleGroup.children.length)exampleGroup.remove(exampleGroup.children[0]);
 if(type==='plant'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.12,0.24,20),mat(0xb45309)),0,0.12,0);
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.025,0.035,0.55,10),mat(0x16a34a)),0,0.5,0);
  for(let i=0;i<6;i++){let leaf=add(new THREE.Mesh(new THREE.SphereGeometry(0.14,16,12),mat(0x22c55e)),Math.cos(i)*0.17,0.72+Math.sin(i*2)*0.1,Math.sin(i)*0.17);leaf.scale.set(1.4,0.35,0.7);leaf.rotation.y=-i}
  add(new THREE.Mesh(new THREE.SphereGeometry(0.17,24,18),new THREE.MeshBasicMaterial({color:0xfacc15})),0.42,1.25,-0.15);
 }else if(type==='pizza'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.42,0.42,0.05,36),mat(0xf59e0b)),0,0.55,0).rotation.x=0.5;
  for(let i=0;i<8;i++)add(new THREE.Mesh(new THREE.CylinderGeometry(0.07,0.07,0.065,16),mat(0xdc2626)),Math.cos(i*0.8)*0.25,0.58,Math.sin(i*0.8)*0.18);
 }else if(type==='earth'){
  add(new THREE.Mesh(new THREE.SphereGeometry(0.42,36,26),mat(0x2563eb)),0,0.75,0);
  for(let i=0;i<7;i++){let land=add(new THREE.Mesh(new THREE.SphereGeometry(0.13,14,10),mat(0x22c55e)),Math.cos(i*1.7)*0.36,0.75+Math.sin(i*2.3)*0.22,Math.sin(i*1.7)*0.36);land.scale.set(1,0.55,0.35)}
 }else if(type==='rocket'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.2,0.72,24),mat(0xe5e7eb)),0,0.72,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.17,0.34,24),mat(0xdc2626)),0,1.25,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.13,0.42,20),new THREE.MeshBasicMaterial({color:0xf97316})),0,0.18,0).rotation.x=Math.PI;
 }else if(type==='water'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.3,0.24,0.62,28),new THREE.MeshStandardMaterial({color:0x93c5fd,transparent:true,opacity:0.45})),0,0.45,0);
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.27,0.22,0.42,28),mat(0x0284c7)),0,0.35,0);
 }else if(type==='heart'){
  let h=add(new THREE.Mesh(new THREE.SphereGeometry(0.34,28,22),mat(0xe11d48)),0,0.78,0);h.scale.set(1,1.12,0.82);h.name='pulse';
 }else if(type==='money'){
  for(let i=0;i<5;i++){let coin=add(new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.045,28),mat(0xfacc15)),Math.sin(i)*0.13,0.25+i*0.13,Math.cos(i)*0.08);coin.rotation.z=0.25}
 }else if(type==='clock'){
  let face=add(new THREE.Mesh(new THREE.CylinderGeometry(0.42,0.42,0.06,40),mat(0xffffff)),0,0.78,0);face.rotation.x=Math.PI/2;
  add(new THREE.Mesh(new THREE.BoxGeometry(0.035,0.27,0.02),mat(0x111827)),0,0.9,0.05);
  let h2=add(new THREE.Mesh(new THREE.BoxGeometry(0.035,0.36,0.02),mat(0xdc2626)),0.11,0.78,0.06);h2.rotation.z=-1.2;h2.name='hand';
 }else if(type==='house'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.62,0.5,0.52),mat(0xfde68a)),0,0.42,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.52,0.36,4),mat(0xb45309)),0,0.85,0).rotation.y=Math.PI/4;
 }else if(type==='car'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.82,0.24,0.4),mat(0xdc2626)),0,0.38,0);
  add(new THREE.Mesh(new THREE.BoxGeometry(0.44,0.24,0.36),mat(0x991b1b)),-0.03,0.6,0);
  [[-0.27,0.21],[0.27,0.21],[-0.27,-0.21],[0.27,-0.21]].forEach(p=>{let w=add(new THREE.Mesh(new THREE.CylinderGeometry(0.11,0.11,0.07,20),mat(0x111827)),p[0],0.18,p[1]);w.rotation.x=Math.PI/2});
 }else if(type==='book'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.56,0.72,0.09),mat(0x7c3aed)),0,0.68,0).rotation.z=-0.12;
  add(new THREE.Mesh(new THREE.BoxGeometry(0.48,0.64,0.1),mat(0xffffff)),0.02,0.68,0.01).rotation.z=-0.12;
 }else if(type==='carbon'){
  [[-0.25,0.35,0,0.24],[0.02,0.28,0.12,0.19],[0.28,0.38,-0.05,0.22]].forEach(p=>{let r=add(new THREE.Mesh(new THREE.DodecahedronGeometry(p[3],0),mat(0x1f2937)),p[0],p[1],p[2]);r.rotation.set(p[0]*3,p[1]*4,1)});
  let dia=add(new THREE.Mesh(new THREE.OctahedronGeometry(0.24,0),new THREE.MeshStandardMaterial({color:0xa5f3fc,roughness:0.1,metalness:0.4})),0.05,1.05,0);dia.name='pulse';
 }else if(type==='triangle'){
  let shape=new THREE.Shape();shape.moveTo(-0.4,0);shape.lineTo(0.4,0);shape.lineTo(-0.4,0.75);shape.closePath();
  add(new THREE.Mesh(new THREE.ExtrudeGeometry(shape,{depth:0.08,bevelEnabled:false}),mat(0x8b5cf6)),0,0.35,0);
 }else if(type==='atom'){
  add(new THREE.Mesh(new THREE.SphereGeometry(0.18,24,18),mat(0xef4444)),0,0.75,0);
  for(let i=0;i<3;i++){let ring=add(new THREE.Mesh(new THREE.TorusGeometry(0.42,0.018,10,48),mat(0x38bdf8)),0,0.75,0);ring.rotation.set(i*1.05,i*0.7,0);
   add(new THREE.Mesh(new THREE.SphereGeometry(0.06,14,10),mat(0xfacc15)),Math.cos(i*2.1)*0.42,0.75+Math.sin(i*2.1)*0.2,Math.sin(i*2.1)*0.3)}
 }else if(type==='magnet'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.18,0.62,0.16),mat(0xdc2626)),-0.18,0.62,0);
  add(new THREE.Mesh(new THREE.BoxGeometry(0.18,0.62,0.16),mat(0xe5e7eb)),0.18,0.62,0);
  add(new THREE.Mesh(new THREE.BoxGeometry(0.54,0.18,0.16),mat(0xdc2626)),0,0.98,0);
 }else if(type==='bulb'){
  add(new THREE.Mesh(new THREE.SphereGeometry(0.3,28,22),new THREE.MeshBasicMaterial({color:0xfde047})),0,0.85,0).name='pulse';
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.15,0.22,18),mat(0x6b7280)),0,0.45,0);
 }else if(type==='cell'){
  let c=add(new THREE.Mesh(new THREE.SphereGeometry(0.44,30,24),new THREE.MeshStandardMaterial({color:0x86efac,transparent:true,opacity:0.75})),0,0.75,0);c.name='pulse';
  add(new THREE.Mesh(new THREE.SphereGeometry(0.17,22,16),mat(0x7c3aed)),0,0.75,0.18);
 }else if(type==='volcano'){
  add(new THREE.Mesh(new THREE.ConeGeometry(0.5,0.8,26),mat(0x78716c)),0,0.55,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.2,0.34,20),new THREE.MeshBasicMaterial({color:0xf97316})),0,1.08,0).name='pulse';
 }else if(type==='cloud'){
  [[-0.25,0.95,0.26],[0.05,1.05,0.34],[0.32,0.95,0.24]].forEach(p=>add(new THREE.Mesh(new THREE.SphereGeometry(p[2],22,16),mat(0xe0f2fe)),p[0],p[1],0));
  for(let i=0;i<6;i++)add(new THREE.Mesh(new THREE.CylinderGeometry(0.014,0.014,0.26,8),mat(0x0284c7)),-0.3+i*0.13,0.55,0.05);
 }else{
  return;
 }
 exampleGroup.scale.set(0.01,0.01,0.01);
};
function play(name){
 if(!name||!actions[name]||current===name)return;
 let next=actions[name];next.reset().fadeIn(0.35).play();
 if(current&&actions[current])actions[current].fadeOut(0.35);
 current=name;
}
new GLTFLoader().load('https://polyfork.dev/cdn/office-worker-base.glb',g=>{
 model=g.scene;
 let box=new THREE.Box3().setFromObject(model),size=new THREE.Vector3();box.getSize(size);
 let sc=1.5/(size.y||1.5);model.scale.set(sc,sc,sc);
 box=new THREE.Box3().setFromObject(model);model.position.y=-box.min.y;model.position.x=-0.38;model.rotation.y=0;
 scene.add(model);
 mixer=new THREE.AnimationMixer(model);
 g.animations.forEach(clip=>{actions[clip.name]=mixer.clipAction(clip)});
 idleName=Object.keys(actions).find(n=>/idle|stand/i.test(n))||Object.keys(actions)[0];
 play(idleName);
 document.getElementById('loading').style.display='none';
},undefined,()=>{document.getElementById('loading').textContent='LEARNI could not load. Refresh.'});
window.walkTo=function(where){
 document.getElementById('wrap').style.left=where==='board'?'34%':'6%';
 walking=true;
 play(Object.keys(actions).find(n=>/walk/i.test(n))||idleName);
 if(model)model.rotation.y=where==='board'?Math.PI/2:-Math.PI/2;
 setTimeout(()=>{walking=false;if(model)model.rotation.y=where==='board'?0.35:0;play(idleName)},2350);
};
function resize(){let w=canvas.clientWidth||390;renderer.setSize(w,545,false);camera.aspect=w/545;camera.updateProjectionMatrix()}
addEventListener('resize',resize);resize();
renderer.setAnimationLoop(()=>{
 let t=clock.getElapsedTime(),dt=Math.min(clock.getDelta(),0.05);
 if(mixer)mixer.update(dt);
 if(exampleGroup.scale.x<1){let sc=Math.min(1,exampleGroup.scale.x+0.035);exampleGroup.scale.set(sc,sc,sc)}
 exampleGroup.rotation.y=Math.sin(t*0.8)*0.28;
 exampleGroup.position.y=Math.sin(t*1.7)*0.035;
 exampleGroup.children.forEach(c=>{if(c.name==='pulse'){let sc=1+Math.sin(t*5)*0.06;c.scale.set(sc,sc*1.12,sc*0.82)}if(c.name==='hand')c.rotation.z=-1.2-t*0.5});
 if(model&&!walking)model.rotation.y=(window.lookingAtExample?0.55:0.12)+Math.sin(t*0.6)*0.05;
 renderer.render(scene,camera);
});
</script>
</body></html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

# LEARNIVERSE LIVE - HAANIYA TECH - FINAL
# Cute 3D woman teacher. Talk continuously, she listens, answers, writes, shows 3D examples.
# Render Environment: TAVILY_API_KEY + GROQ_API_KEY
from flask import Flask, request, jsonify
import os, re, urllib.request, json as _json
app = Flask(__name__)

@app.after_request
def cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return r

TAVILY_KEY = os.environ.get("TAVILY_API_KEY", "")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
EXAMPLES = "plant pizza earth rocket water heart money clock house car book carbon triangle atom magnet bulb cell volcano cloud none"
MOOD = {"happy":"Learner HAPPY: energetic, one challenge.","sad":"Learner SAD: gentle, slow, encourage first.",
"tired":"Learner TIRED: very short, one idea.","confused":"Learner CONFUSED: tiny steps, daily example.",
"angry":"Learner ANGRY: calm, short.","neutral":"Learner NEUTRAL: warm and clear."}

def facts(q):
    if TAVILY_KEY:
        try:
            data = _json.dumps({"api_key":TAVILY_KEY,"query":q,"search_depth":"advanced","max_results":3,"include_answer":True})
            req = urllib.request.Request("https://api.tavily.com/search", data=data.encode(), headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req, timeout=12) as r:
                d = _json.loads(r.read().decode())
                t = (d.get("answer") or "") + " "
                for i in d.get("results", [])[:2]:
                    t += (i.get("content") or "")[:500] + " "
                if len(t.strip()) > 50:
                    return t.strip()
        except Exception as e:
            print(e)
    return "Teach from general knowledge."

def clean(t):
    t = re.sub(r"\$+", "", str(t))
    t = t.replace("\\", " ").replace("*", "").replace("#", "").replace("`", "")
    t = re.sub(r"\^2\b", " squared", t)
    t = re.sub(r"\^3\b", " cubed", t)
    t = t.replace("^", " power ")
    return re.sub(r"\s+", " ", t).strip()

KEYMAP = [
 ("carbon coke coal charcoal diamond graphite allotrope", "carbon"),
 ("photosynthesis plant leaf chlorophyll", "plant"),
 ("fraction pizza half quarter", "pizza"),
 ("earth planet globe geography continent", "earth"),
 ("rocket space satellite moon mars", "rocket"),
 ("water rain evaporation condensation", "cloud"),
 ("heart blood circulation", "heart"),
 ("money profit loss interest percent", "money"),
 ("time clock hour minute", "clock"),
 ("house home building", "house"),
 ("car motion speed velocity friction", "car"),
 ("book literature poem story", "book"),
 ("triangle pythagoras trigonometry hypotenuse", "triangle"),
 ("atom electron proton neutron nucleus", "atom"),
 ("magnet magnetic field", "magnet"),
 ("light bulb electricity circuit current voltage", "bulb"),
 ("cell mitochondria biology organism", "cell"),
 ("volcano earthquake lava", "volcano"),
]
def pick_example(text, ai_ex):
    t = " " + text.lower() + " "
    for keys, ex in KEYMAP:
        if any(k in t for k in keys.split()):
            return ex
    return ai_ex if ai_ex in EXAMPLES.split() else "none"

def teach(q, level, mood, history=""):
    f = facts(q)
    if not GROQ_KEY:
        return {"steps":[q, f[:700], "Real life example: connect it to your home.", "Summary: "+f[:220]], "example":"none"}
    p = (f"You are LEARNI, a live cute human teacher in LEARNIVERSE by HAANIYA TECH. Teach LITERALLY ANYTHING to ANYONE. "
         f"NCERT RULE: school topics in exact NCERT textbook way, class and chapter name, board exam points. "
         f"Level: {level}. {MOOD.get(mood, MOOD['neutral'])} "
         f"LANGUAGE: reply in SAME language and script as question. Hinglish = Hinglish. "
         f"Conversation so far: {history}. Question: {q}. Facts: {f[:1500]}. "
         f"If casual talk, steps = natural friendly reply 1-2 lines, example none. "
         f"If follow-up, continue same topic. "
         f"Reply ONLY JSON: {{\"steps\":[\"l1\",\"l2\",\"l3\",\"l4\",\"l5\",\"l6\"],\"example\":\"one word\"}} "
         f"6 short lines: real-life hook, simple meaning, real-life example, step by step, now you try, summary. "
         f"example ONE of: {EXAMPLES}. NEVER use dollar signs, LaTeX, backslashes, asterisks or markdown. "
         f"Write maths in plain words: x squared, square root of 2, 3 upon 4, theta. Board lines must be speakable plain text.")
    try:
        data = _json.dumps({"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":p}],"temperature":0.7,"max_tokens":1100})
        req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=data.encode(),
              headers={"Content-Type":"application/json","Authorization":"Bearer "+GROQ_KEY})
        with urllib.request.urlopen(req, timeout=25) as r:
            a = _json.loads(r.read().decode())["choices"][0]["message"]["content"]
            d = _json.loads(re.search(r"\{.*\}", a, re.S).group(0))
            steps = [clean(x) for x in d.get("steps", []) if clean(x)][:6]
            ex = str(d.get("example", "balls")).lower().strip()
            if ex not in EXAMPLES.split():
                ex = "none"
            if steps:
                return {"steps":steps, "example":pick_example(q+" "+" ".join(steps), ex)}
    except Exception as e:
        print(e)
    return {"steps":[q, f[:700], "Real life example: connect it to your home.", "Summary: "+f[:220]], "example":"none"}

@app.route("/api/ask", methods=["POST","OPTIONS"])
def ask():
    if request.method == "OPTIONS":
        return jsonify({"ok":True})
    d = request.json or {}
    q = (d.get("question") or "").strip()
    if not q:
        return jsonify({"steps":["Ask me anything."],"example":"none","text":"Ask me anything."}), 400
    out = teach(q, d.get("level","Anyone"), (d.get("mood") or "neutral").lower(), str(d.get("history",""))[:1200])
    out["text"] = " ".join(out["steps"])
    return jsonify(out)

@app.route("/health")
def health():
    return jsonify({"ok":True,"tavily":bool(TAVILY_KEY),"groq":bool(GROQ_KEY)})

@app.route("/")
def home():
    return HTML

HTML = r"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE LIVE</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial;background:radial-gradient(1000px 620px at 12% 0%,#432b8f,#0c0c22 62%);color:#fff}
header{height:60px;display:flex;align-items:center;justify-content:space-between;padding:0 20px;background:#ffffff12;border-bottom:1px solid #ffffff24}
main{display:grid;grid-template-columns:44% 56%;height:calc(100vh - 60px)}@media(max-width:900px){main{grid-template-columns:1fr;height:auto}}
.stage{position:relative;overflow:hidden;background:linear-gradient(180deg,#2e2e6b,#191940 72%,#12122e);min-height:600px}
#wrap{position:absolute;bottom:26px;left:6%;width:min(390px,82%);transition:left 2.3s ease-in-out;z-index:3}
#avatar3d{width:100%;height:545px;display:block}
#loading{position:absolute;inset:auto 0 46% 0;text-align:center;font-weight:800;color:#e9d5ff}
#speech{position:absolute;top:16px;left:16px;right:16px;background:#fffffff4;color:#1e1b4b;border-radius:20px;padding:15px 17px;line-height:1.55;z-index:4;min-height:62px;box-shadow:0 14px 34px #0007}
#cam{position:absolute;right:14px;bottom:104px;width:116px;border-radius:16px;border:2px solid #34d399;background:#000;z-index:5}
.controls{position:absolute;left:14px;bottom:14px;z-index:6;display:flex;gap:8px;align-items:center}
button{border:0;border-radius:999px;padding:12px 18px;font-weight:800;cursor:pointer}
.talk{background:linear-gradient(135deg,#22c55e,#14b8a6);color:#fff;font-size:16px}
.talk.on{background:linear-gradient(135deg,#ef4444,#f97316)}
.primary{background:linear-gradient(135deg,#8b5cf6,#ec4899);color:#fff}
.ghost{background:#ffffff1c;color:#fff;border:1px solid #ffffff2c}
#state{color:#6ee7b7;font-weight:800}
.right{display:flex;flex-direction:column;padding:16px;gap:14px;overflow:auto}
.card{background:#fff;border-radius:24px;padding:16px;color:#111;box-shadow:0 18px 42px #0007}
.ask{background:#1d1d3df0;color:#fff;border:1px solid #ffffff22}
.boardWrap{position:relative}
#board{width:100%;height:400px;display:block;touch-action:none;cursor:crosshair;border-radius:14px;background:#fff}
#penCursor{position:absolute;width:26px;height:26px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fda4af,#e11d48);display:none;z-index:3;pointer-events:none;transform:translate(-50%,-50%)}
.tools{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin-bottom:10px}.tools button{background:#ede9fe;color:#4c1d95;padding:9px 14px}
.row{display:flex;gap:8px}input,select{padding:13px;border-radius:14px;border:1px solid #ffffff2c;background:#12122b;color:#fff}#q{flex:1}
#chat{max-height:150px;overflow:auto;margin-top:10px}.msg{padding:11px 14px;border-radius:16px;margin:8px 0;line-height:1.55}.user{background:#7c3aed;margin-left:34px}.ai{background:#2b2b55}
#mood{color:#fda4af;font-weight:800;background:#ffffff14;padding:7px 13px;border-radius:999px}
</style></head><body>
<header><b>LEARNIVERSE LIVE - HAANIYA TECH</b><span id="mood">Face: reading...</span></header>
<main>
<section class="stage">
<div id="speech">Hello! I am LEARNI. Press Talk to LEARNI and speak to me.</div>
<div id="wrap"><canvas id="avatar3d"></canvas><div id="loading">LEARNI is coming...</div></div>
<video id="cam" autoplay muted playsinline></video>
<div class="controls"><button class="talk" id="talkBtn" onclick="toggleTalk()">Talk to LEARNI</button><span id="state"></span></div>
</section>
<section class="right">
<div class="card">
<div class="tools"><b>Live Whiteboard</b>
<input type="color" id="pen" value="#111111" style="width:48px;padding:2px;background:#fff">
<button onclick="tool='pen'">Pen</button><button onclick="tool='eraser'">Eraser</button>
<button onclick="bg()">Clear</button>
<button onclick="readBoard()" style="background:#22c55e;color:#fff">Read My Board</button></div>
<div class="boardWrap"><canvas id="board" width="1000" height="580"></canvas><div id="penCursor"></div></div>
</div>
<div class="card ask">
<div class="row"><select id="level"><option>Anyone - Auto Level</option><option>Small Child</option><option>Grade 5</option><option>Grade 8</option><option>Grade 10</option><option>Grade 12</option><option>College</option><option>Adult</option><option>Expert / PHD</option></select></div>
<div class="row" style="margin-top:9px"><input id="q" placeholder="Or type anything, in any language..." onkeydown="if(event.key==='Enter')sendMsg()">
<button class="primary" onclick="sendMsg()">Teach Me</button></div>
<div style="display:flex;gap:7px;flex-wrap:wrap;margin-top:10px">
<button class="ghost" onclick="sendDirect('NCERT Class 10 Science Light Reflection and Refraction')">NCERT 10 Science</button>
<button class="ghost" onclick="sendDirect('NCERT Class 10 Maths Trigonometry')">NCERT 10 Maths</button>
<button class="ghost" onclick="sendDirect('NCERT Class 10 Social Science Nationalism in India')">NCERT 10 SST</button>
<button class="ghost" onclick="sendDirect('NCERT Class 9 Science Motion')">NCERT 9 Science</button>
</div>
<div id="chat"></div></div>
</section></main>
<script src="https://cdn.jsdelivr.net/npm/face-api.js@0.22.2/dist/face-api.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let mood="neutral",lastMood="",tool="pen",greeted=false,talkMode=false,rec=null,lastHeard="",busy=false,lastSpoken="";
let lastSteps=[],lastExample="none",lastQuestion="",history=[];
const REACT={happy:"You look happy! Challenge mode today.",sad:"You look sad. It is okay, I will teach slowly and easily.",tired:"You look tired. Only a short light lesson today.",confused:"You look confused. I will explain again with a real-life example.",angry:"You look upset. We will go calmly, one step at a time.",neutral:"I can see you. Talk to me, I will teach according to your mood."};
function setSpeech(t){document.getElementById("speech").textContent=t}
function setState(t){document.getElementById("state").textContent=t}
let voices=[];function loadVoices(){voices=speechSynthesis.getVoices()}
if("speechSynthesis" in window){loadVoices();speechSynthesis.onvoiceschanged=loadVoices}
function pickVoice(text){
 let lang=/[\u0C00-\u0C7F]/.test(text)?"te":/[\u0900-\u097F]/.test(text)?"hi":/[\u0B80-\u0BFF]/.test(text)?"ta":/[\uAC00-\uD7A3]/.test(text)?"ko":"en";
 let pool=voices.filter(v=>v.lang&&v.lang.toLowerCase().startsWith(lang));
 let female=["aria","jenny","zira","samantha","google us english","ana","female","sara","emma","joanna","priya","heera","swara"];
 return {voice:pool.find(v=>female.some(n=>v.name.toLowerCase().includes(n)))||pool[0]||null,lang:lang==="en"?"en-US":lang};
}
function speak(text){
 return new Promise(done=>{
  text=text.replace(/\$+/g,"").replace(/\\/g," ").replace(/[*#`]/g,"").replace(/\^2\b/g," squared").replace(/\^/g," power ");lastSpoken=text.toLowerCase();setSpeech(text);
  try{
   speechSynthesis.cancel();
   let u=new SpeechSynthesisUtterance(text),p=pickVoice(text);
   if(p.voice)u.voice=p.voice;u.lang=p.lang;u.pitch=1.15;u.rate=(mood==="sad"||mood==="tired")?0.88:0.98;
   window.avatarTalking=true;
   u.onend=()=>{window.avatarTalking=false;done()};
   u.onerror=()=>{window.avatarTalking=false;done()};
   speechSynthesis.speak(u);
   setTimeout(()=>{if(window.avatarTalking){window.avatarTalking=false;done()}},Math.max(4000,text.length*110));
  }catch(e){done()}
 });
}
function toggleTalk(){
 talkMode=!talkMode;let b=document.getElementById("talkBtn");
 if(talkMode){b.textContent="Stop Talking";b.classList.add("on");speak("I am listening. Talk to me.").then(listenNow)}
 else{b.textContent="Talk to LEARNI";b.classList.remove("on");setState("");try{rec&&rec.stop()}catch(e){}speechSynthesis.cancel();window.avatarTalking=false}
}
function listenNow(){
 if(!talkMode)return;
 let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){setSpeech("Voice talk needs Chrome.");return}
 if(rec&&rec._on)return;
 rec=new SR();rec.lang="en-IN";rec.interimResults=true;rec.continuous=true;
 setState("Listening...");window.avatarListening=true;
 rec.onstart=()=>{rec._on=true};
 rec.onresult=e=>{
  let interim="",finalTxt="";
  for(let i=e.resultIndex;i<e.results.length;i++){
   if(e.results[i].isFinal)finalTxt+=e.results[i][0].transcript;else interim+=e.results[i][0].transcript;
  }
  let heard=(finalTxt||interim).trim();if(!heard)return;
  let low=heard.toLowerCase();
  if(lastSpoken&&low.length>8&&lastSpoken.includes(low.slice(0,Math.min(24,low.length))))return;
  if(window.avatarTalking){
   if(/\b(stop|wait|learni|ruk|suno|question|doubt)\b/.test(low)){
    speechSynthesis.cancel();window.avatarTalking=false;busy=false;setSpeech("Yes? I am listening.");
    if(finalTxt&&finalTxt.trim().length>6){lastHeard=finalTxt.trim();sendDirect(lastHeard)}
   }
   return;
  }
  setSpeech("You: "+heard);
  if(finalTxt&&finalTxt.trim()&&finalTxt.trim()!==lastHeard&&!busy){
   lastHeard=finalTxt.trim();setState("Thinking...");sendDirect(lastHeard);
  }
 };
 rec.onerror=()=>{rec._on=false;if(talkMode)setTimeout(listenNow,800)};
 rec.onend=()=>{rec._on=false;if(talkMode)setTimeout(listenNow,350)};
 try{rec.start()}catch(e){rec._on=false;setTimeout(listenNow,800)}
}
async function autoFace(){
 try{
  const url="https://cdn.jsdelivr.net/gh/justadudewhohacks/face-api.js@master/weights";
  await faceapi.nets.tinyFaceDetector.loadFromUri(url);
  await faceapi.nets.faceExpressionNet.loadFromUri(url);
  let stream=await navigator.mediaDevices.getUserMedia({video:true,audio:false});
  document.getElementById("cam").srcObject=stream;
  setInterval(readFace,1500);
 }catch(e){document.getElementById("mood").textContent="Face: camera blocked"}
}
async function readFace(){
 let v=document.getElementById("cam");if(!v||v.readyState<2)return;
 try{
  let r=await faceapi.detectSingleFace(v,new faceapi.TinyFaceDetectorOptions()).withFaceExpressions();
  if(!r)return;let ex=r.expressions,map={happy:"happy",sad:"sad",angry:"angry",fearful:"confused",disgusted:"confused"};
  let best="neutral",score=0.42;
  for(let k in map)if(ex[k]>score){score=ex[k];best=map[k]}
  mood=ex.neutral>0.78?"neutral":best;
  document.getElementById("mood").textContent="Face: "+mood;
  if(mood!==lastMood){lastMood=mood;if(!greeted){greeted=true;if(!talkMode)speak(REACT[mood])}}
 }catch(e){}
}
window.addEventListener("load",autoFace);
let board=document.getElementById("board"),ctx=board.getContext("2d"),drawing=false;
function bg(){ctx.fillStyle="#fff";ctx.fillRect(0,0,board.width,board.height);ctx.strokeStyle="#e7e7ef";for(let y=66;y<board.height;y+=66){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(board.width,y);ctx.stroke()}}
bg();
function pos(e){let r=board.getBoundingClientRect();let x=e.touches?e.touches[0].clientX:e.clientX;let y=e.touches?e.touches[0].clientY:e.clientY;return{x:(x-r.left)*board.width/r.width,y:(y-r.top)*board.height/r.height}}
board.addEventListener("mousedown",e=>{drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)});
board.addEventListener("mousemove",e=>{if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineTo(p.x,p.y);ctx.stroke()});
window.addEventListener("mouseup",()=>drawing=false);
board.addEventListener("touchstart",e=>{e.preventDefault();drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)},{passive:false});
board.addEventListener("touchmove",e=>{e.preventDefault();if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineTo(p.x,p.y);ctx.stroke()},{passive:false});
board.addEventListener("touchend",()=>drawing=false);
async function readBoard(){setSpeech("I am reading your board...");try{let r=await Tesseract.recognize(board.toDataURL(),"eng");let t=(r.data.text||"").trim();if(t)sendDirect(t);else setSpeech("Write big and clear on the board.")}catch(e){setSpeech("I could not read the board.")}}
function wrapLines(text,max){let words=text.split(" "),lines=[],line="";for(let w of words){if((line+w).length>max){lines.push(line);line=""}line+=w+" "}if(line)lines.push(line);return lines}
async function writeLine(text,y){
 ctx.font="600 29px 'Comic Sans MS',cursive";ctx.fillStyle="#172554";
 let pen=document.getElementById("penCursor"),r=board.getBoundingClientRect();
 pen.style.display="block";let x=36;
 for(let ch of text){
  ctx.fillText(ch,x,y);
  pen.style.left=((x+14)/board.width*r.width)+"px";
  pen.style.top=((y-10)/board.height*r.height)+"px";
  x+=ctx.measureText(ch).width;window.avatarWriting=true;
  await new Promise(res=>setTimeout(res,26));
 }
 pen.style.display="none";window.avatarWriting=false;
}
async function teachLive(steps,example){
 if(window.showExample&&example!=="none"){window.showExample(example);window.lookingAtExample=true;
  await speak("Look here first. See this real-life example. Now I will teach you from this.");}
 if(window.walkTo)window.walkTo("board");
 await new Promise(r=>setTimeout(r,2350));
 window.lookingAtExample=false;
 bg();ctx.font="800 31px Arial";ctx.fillStyle="#6d28d9";
 ctx.fillText("LEARNI - "+mood.toUpperCase()+" MODE",34,48);
 let y=108;
 for(let step of steps.slice(0,6)){
  let speaking=speak(step);
  for(let line of wrapLines(step,52)){
   if(y>540){bg();y=108}
   await writeLine(line,y);y+=44;
  }
  await speaking;
  await new Promise(r=>setTimeout(r,240));
 }
 if(window.walkTo)window.walkTo("left");
}
function addMsg(who,t){let d=document.createElement("div");d.className="msg "+(who==="You"?"user":"ai");d.textContent=(who==="You"?"You: ":"LEARNI: ")+t;let c=document.getElementById("chat");c.appendChild(d);c.scrollTop=c.scrollHeight}
async function voiceCommand(q){
 let t=q.toLowerCase();
 if(/clear (the )?board/.test(t)){bg();await speak("Board cleared.");return true}
 if(/walk to (the )?board/.test(t)){if(window.walkTo)window.walkTo("board");await speak("Coming to the board.");return true}
 if(/come here|come to me/.test(t)){if(window.walkTo)window.walkTo("left");await speak("I am here.");return true}
 if(/repeat|again/.test(t)&&lastSteps.length){await teachLive(lastSteps,lastExample);return true}
 if(/quiz me|test me/.test(t)){await sendDirect("Quiz me one question at a time on "+(lastQuestion||"NCERT Class 10 Science"));return true}
 return false;
}
async function sendDirect(q){
 if(busy)return;busy=true;addMsg("You",q);
 if(await voiceCommand(q)){busy=false;if(talkMode)listenNow();return}
 lastQuestion=q;setState("Thinking...");
 setSpeech("Your mood is "+mood+". Let me show you with a real-life example...");
 try{
  let r=await fetch("/api/ask",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({question:q,level:document.getElementById("level").value,mood:mood,history:history.slice(-6).join(" | ")})});
  let j=await r.json();addMsg("LEARNI",j.text);
  history.push("Student: "+q);history.push("LEARNI: "+j.text);
  lastSteps=j.steps||[];lastExample=j.example||"none";
  if(talkMode)listenNow();
  await teachLive(lastSteps,lastExample);
 }catch(e){await speak("Connection problem. Please try again.")}
 busy=false;setState(talkMode?"Listening...":"");
 if(talkMode)listenNow();
}
function sendMsg(){let i=document.getElementById("q");let q=i.value.trim();if(!q)return;i.value="";sendDirect(q)}
</script>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const canvas=document.getElementById('avatar3d');
const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(33,0.72,0.1,100);camera.position.set(0,1.35,5.2);camera.lookAt(0,0.88,0);
scene.add(new THREE.HemisphereLight(0xffffff,0x334466,2.5));
const key=new THREE.DirectionalLight(0xffffff,2.4);key.position.set(2,4,4);scene.add(key);
const floor=new THREE.Mesh(new THREE.CircleGeometry(1.65,44),new THREE.MeshStandardMaterial({color:0x2c2c60}));
floor.rotation.x=-Math.PI/2;scene.add(floor);
let model=null,walking=false,clock=new THREE.Clock(),mixer=null,actions={},current=null,idleName=null;
let exampleGroup=new THREE.Group();exampleGroup.position.set(0.78,0.05,0.3);scene.add(exampleGroup);
function mat(c){return new THREE.MeshStandardMaterial({color:c,roughness:0.45})}
function add(mesh,x,y,z){mesh.position.set(x,y,z);exampleGroup.add(mesh);return mesh}
window.showExample=function(type){
 while(exampleGroup.children.length)exampleGroup.remove(exampleGroup.children[0]);
 if(type==='plant'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.12,0.24,20),mat(0xb45309)),0,0.12,0);
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.025,0.035,0.55,10),mat(0x16a34a)),0,0.5,0);
  for(let i=0;i<6;i++){let leaf=add(new THREE.Mesh(new THREE.SphereGeometry(0.14,16,12),mat(0x22c55e)),Math.cos(i)*0.17,0.72+Math.sin(i*2)*0.1,Math.sin(i)*0.17);leaf.scale.set(1.4,0.35,0.7);leaf.rotation.y=-i}
  add(new THREE.Mesh(new THREE.SphereGeometry(0.17,24,18),new THREE.MeshBasicMaterial({color:0xfacc15})),0.42,1.25,-0.15);
 }else if(type==='pizza'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.42,0.42,0.05,36),mat(0xf59e0b)),0,0.55,0).rotation.x=0.5;
  for(let i=0;i<8;i++)add(new THREE.Mesh(new THREE.CylinderGeometry(0.07,0.07,0.065,16),mat(0xdc2626)),Math.cos(i*0.8)*0.25,0.58,Math.sin(i*0.8)*0.18);
 }else if(type==='earth'){
  add(new THREE.Mesh(new THREE.SphereGeometry(0.42,36,26),mat(0x2563eb)),0,0.75,0);
  for(let i=0;i<7;i++){let land=add(new THREE.Mesh(new THREE.SphereGeometry(0.13,14,10),mat(0x22c55e)),Math.cos(i*1.7)*0.36,0.75+Math.sin(i*2.3)*0.22,Math.sin(i*1.7)*0.36);land.scale.set(1,0.55,0.35)}
 }else if(type==='rocket'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.2,0.72,24),mat(0xe5e7eb)),0,0.72,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.17,0.34,24),mat(0xdc2626)),0,1.25,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.13,0.42,20),new THREE.MeshBasicMaterial({color:0xf97316})),0,0.18,0).rotation.x=Math.PI;
 }else if(type==='water'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.3,0.24,0.62,28),new THREE.MeshStandardMaterial({color:0x93c5fd,transparent:true,opacity:0.45})),0,0.45,0);
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.27,0.22,0.42,28),mat(0x0284c7)),0,0.35,0);
 }else if(type==='heart'){
  let h=add(new THREE.Mesh(new THREE.SphereGeometry(0.34,28,22),mat(0xe11d48)),0,0.78,0);h.scale.set(1,1.12,0.82);h.name='pulse';
 }else if(type==='money'){
  for(let i=0;i<5;i++){let coin=add(new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.045,28),mat(0xfacc15)),Math.sin(i)*0.13,0.25+i*0.13,Math.cos(i)*0.08);coin.rotation.z=0.25}
 }else if(type==='clock'){
  let face=add(new THREE.Mesh(new THREE.CylinderGeometry(0.42,0.42,0.06,40),mat(0xffffff)),0,0.78,0);face.rotation.x=Math.PI/2;
  add(new THREE.Mesh(new THREE.BoxGeometry(0.035,0.27,0.02),mat(0x111827)),0,0.9,0.05);
  let h2=add(new THREE.Mesh(new THREE.BoxGeometry(0.035,0.36,0.02),mat(0xdc2626)),0.11,0.78,0.06);h2.rotation.z=-1.2;h2.name='hand';
 }else if(type==='house'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.62,0.5,0.52),mat(0xfde68a)),0,0.42,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.52,0.36,4),mat(0xb45309)),0,0.85,0).rotation.y=Math.PI/4;
 }else if(type==='car'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.82,0.24,0.4),mat(0xdc2626)),0,0.38,0);
  add(new THREE.Mesh(new THREE.BoxGeometry(0.44,0.24,0.36),mat(0x991b1b)),-0.03,0.6,0);
  [[-0.27,0.21],[0.27,0.21],[-0.27,-0.21],[0.27,-0.21]].forEach(p=>{let w=add(new THREE.Mesh(new THREE.CylinderGeometry(0.11,0.11,0.07,20),mat(0x111827)),p[0],0.18,p[1]);w.rotation.x=Math.PI/2});
 }else if(type==='book'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.56,0.72,0.09),mat(0x7c3aed)),0,0.68,0).rotation.z=-0.12;
  add(new THREE.Mesh(new THREE.BoxGeometry(0.48,0.64,0.1),mat(0xffffff)),0.02,0.68,0.01).rotation.z=-0.12;
 }else if(type==='carbon'){
  [[-0.25,0.35,0,0.24],[0.02,0.28,0.12,0.19],[0.28,0.38,-0.05,0.22]].forEach(p=>{let r=add(new THREE.Mesh(new THREE.DodecahedronGeometry(p[3],0),mat(0x1f2937)),p[0],p[1],p[2]);r.rotation.set(p[0]*3,p[1]*4,1)});
  let dia=add(new THREE.Mesh(new THREE.OctahedronGeometry(0.24,0),new THREE.MeshStandardMaterial({color:0xa5f3fc,roughness:0.1,metalness:0.4})),0.05,1.05,0);dia.name='pulse';
 }else if(type==='triangle'){
  let shape=new THREE.Shape();shape.moveTo(-0.4,0);shape.lineTo(0.4,0);shape.lineTo(-0.4,0.75);shape.closePath();
  add(new THREE.Mesh(new THREE.ExtrudeGeometry(shape,{depth:0.08,bevelEnabled:false}),mat(0x8b5cf6)),0,0.35,0);
 }else if(type==='atom'){
  add(new THREE.Mesh(new THREE.SphereGeometry(0.18,24,18),mat(0xef4444)),0,0.75,0);
  for(let i=0;i<3;i++){let ring=add(new THREE.Mesh(new THREE.TorusGeometry(0.42,0.018,10,48),mat(0x38bdf8)),0,0.75,0);ring.rotation.set(i*1.05,i*0.7,0);
   add(new THREE.Mesh(new THREE.SphereGeometry(0.06,14,10),mat(0xfacc15)),Math.cos(i*2.1)*0.42,0.75+Math.sin(i*2.1)*0.2,Math.sin(i*2.1)*0.3)}
 }else if(type==='magnet'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.18,0.62,0.16),mat(0xdc2626)),-0.18,0.62,0);
  add(new THREE.Mesh(new THREE.BoxGeometry(0.18,0.62,0.16),mat(0xe5e7eb)),0.18,0.62,0);
  add(new THREE.Mesh(new THREE.BoxGeometry(0.54,0.18,0.16),mat(0xdc2626)),0,0.98,0);
 }else if(type==='bulb'){
  add(new THREE.Mesh(new THREE.SphereGeometry(0.3,28,22),new THREE.MeshBasicMaterial({color:0xfde047})),0,0.85,0).name='pulse';
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.15,0.22,18),mat(0x6b7280)),0,0.45,0);
 }else if(type==='cell'){
  let c=add(new THREE.Mesh(new THREE.SphereGeometry(0.44,30,24),new THREE.MeshStandardMaterial({color:0x86efac,transparent:true,opacity:0.75})),0,0.75,0);c.name='pulse';
  add(new THREE.Mesh(new THREE.SphereGeometry(0.17,22,16),mat(0x7c3aed)),0,0.75,0.18);
 }else if(type==='volcano'){
  add(new THREE.Mesh(new THREE.ConeGeometry(0.5,0.8,26),mat(0x78716c)),0,0.55,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.2,0.34,20),new THREE.MeshBasicMaterial({color:0xf97316})),0,1.08,0).name='pulse';
 }else if(type==='cloud'){
  [[-0.25,0.95,0.26],[0.05,1.05,0.34],[0.32,0.95,0.24]].forEach(p=>add(new THREE.Mesh(new THREE.SphereGeometry(p[2],22,16),mat(0xe0f2fe)),p[0],p[1],0));
  for(let i=0;i<6;i++)add(new THREE.Mesh(new THREE.CylinderGeometry(0.014,0.014,0.26,8),mat(0x0284c7)),-0.3+i*0.13,0.55,0.05);
 }else{
  return;
 }
 exampleGroup.scale.set(0.01,0.01,0.01);
};
function play(name){
 if(!name||!actions[name]||current===name)return;
 let next=actions[name];next.reset().fadeIn(0.35).play();
 if(current&&actions[current])actions[current].fadeOut(0.35);
 current=name;
}
new GLTFLoader().load('https://polyfork.dev/cdn/office-worker-base.glb',g=>{
 model=g.scene;
 let box=new THREE.Box3().setFromObject(model),size=new THREE.Vector3();box.getSize(size);
 let sc=1.5/(size.y||1.5);model.scale.set(sc,sc,sc);
 box=new THREE.Box3().setFromObject(model);model.position.y=-box.min.y;model.position.x=-0.38;model.rotation.y=0;
 scene.add(model);
 mixer=new THREE.AnimationMixer(model);
 g.animations.forEach(clip=>{actions[clip.name]=mixer.clipAction(clip)});
 idleName=Object.keys(actions).find(n=>/idle|stand/i.test(n))||Object.keys(actions)[0];
 play(idleName);
 document.getElementById('loading').style.display='none';
},undefined,()=>{document.getElementById('loading').textContent='LEARNI could not load. Refresh.'});
window.walkTo=function(where){
 document.getElementById('wrap').style.left=where==='board'?'34%':'6%';
 walking=true;
 play(Object.keys(actions).find(n=>/walk/i.test(n))||idleName);
 if(model)model.rotation.y=where==='board'?Math.PI/2:-Math.PI/2;
 setTimeout(()=>{walking=false;if(model)model.rotation.y=where==='board'?0.35:0;play(idleName)},2350);
};
function resize(){let w=canvas.clientWidth||390;renderer.setSize(w,545,false);camera.aspect=w/545;camera.updateProjectionMatrix()}
addEventListener('resize',resize);resize();
renderer.setAnimationLoop(()=>{
 let t=clock.getElapsedTime(),dt=Math.min(clock.getDelta(),0.05);
 if(mixer)mixer.update(dt);
 if(exampleGroup.scale.x<1){let sc=Math.min(1,exampleGroup.scale.x+0.035);exampleGroup.scale.set(sc,sc,sc)}
 exampleGroup.rotation.y=Math.sin(t*0.8)*0.28;
 exampleGroup.position.y=Math.sin(t*1.7)*0.035;
 exampleGroup.children.forEach(c=>{if(c.name==='pulse'){let sc=1+Math.sin(t*5)*0.06;c.scale.set(sc,sc*1.12,sc*0.82)}if(c.name==='hand')c.rotation.z=-1.2-t*0.5});
 if(model&&!walking)model.rotation.y=(window.lookingAtExample?0.55:0.12)+Math.sin(t*0.6)*0.05;
 renderer.render(scene,camera);
});
</script>
</body></html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
v
