
# LEARNIVERSE LIVE - HAANIYA TECH
# Talk -> LEARNI talks back -> walks -> writes on board -> 3D real-life example appears
# Render keys: TAVILY_API_KEY + GROQ_API_KEY
from flask import Flask, request, jsonify
import os, re, urllib.request, urllib.parse, json as _json
app=Flask(__name__)
@app.after_request
def _c(r):
    r.headers["Access-Control-Allow-Origin"]="*";r.headers["Access-Control-Allow-Headers"]="Content-Type";r.headers["Access-Control-Allow-Methods"]="GET,POST,OPTIONS";return r
TAVILY_KEY=os.environ.get("TAVILY_API_KEY","");GROQ_KEY=os.environ.get("GROQ_API_KEY","")
MOOD={"happy":"Learner HAPPY: energetic, one challenge.","sad":"Learner SAD: gentle, slow, encourage first.","tired":"Learner TIRED: very short, one idea.","confused":"Learner CONFUSED: tiny steps, daily example.","angry":"Learner ANGRY: calm, short.","neutral":"Learner NEUTRAL: warm and clear."}
EXAMPLES="plant pizza balls earth rocket water heart money clock house car book none"
def facts(q):
    if TAVILY_KEY:
        try:
            data=_json.dumps({"api_key":TAVILY_KEY,"query":q,"search_depth":"advanced","max_results":3,"include_answer":True})
            req=urllib.request.Request("https://api.tavily.com/search",data=data.encode(),headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=12) as r:
                d=_json.loads(r.read().decode());t=(d.get("answer") or "")+" "
                for i in d.get("results",[])[:2]: t+=(i.get("content") or "")[:500]+" "
                if len(t.strip())>50: return t.strip()
        except Exception as e: print(e)
    return "Teach from general knowledge."
def teach(q,level,mood):
    f=facts(q)
    if not GROQ_KEY:
        return {"steps":[q,f[:700],"Real life example: connect it to your home.","Summary: "+f[:220]],"example":"balls"}
    p=(f"You are LEARNI, a live human teacher in LEARNIVERSE by HAANIYA TECH. Teach LITERALLY ANYTHING to ANYONE. NCERT RULE: if topic is school syllabus, teach exactly NCERT textbook way: correct NCERT chapter concepts, definitions as in NCERT, in-text and exercise question style, board-exam important points, and say which class and chapter it belongs to. For Class 9-10 Science, Maths, Social Science, English, Hindi follow NCERT + CBSE board pattern. "
       f"Level: {level}. {MOOD.get(mood,MOOD['neutral'])} "
       f"LANGUAGE: reply in the SAME language and script as the question. Hinglish question = Hinglish reply. "
       f"Question: {q}. Facts: {f[:1500]}. "
       f"Reply ONLY as JSON, no markdown: {{\"steps\":[\"line1\",\"line2\",\"line3\",\"line4\",\"line5\",\"line6\"],\"example\":\"one word\"}} "
       f"6 short lines: 1 real-life hook, 2 simple meaning, 3 real-life example, 4 step by step, 5 now you try, 6 summary. "
       f"example must be ONE of: {EXAMPLES}. Choose the closest real-life 3D object for this topic.")
    try:
        data=_json.dumps({"model":"llama-3.3-70b-versatile","messages":[{"role":"user","content":p}],"temperature":0.7,"max_tokens":1100})
        req=urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",data=data.encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+GROQ_KEY})
        with urllib.request.urlopen(req,timeout=25) as r:
            a=_json.loads(r.read().decode())["choices"][0]["message"]["content"]
            m=re.search(r"\{.*\}",a,re.S);d=_json.loads(m.group(0))
            steps=[str(x) for x in d.get("steps",[]) if str(x).strip()][:6]
            ex=str(d.get("example","balls")).lower().strip()
            if ex not in EXAMPLES.split(): ex="balls"
            if steps: return {"steps":steps,"example":ex}
    except Exception as e: print(e)
    return {"steps":[q,f[:700],"Real life example: connect it to your home.","Summary: "+f[:220]],"example":"balls"}
@app.route("/api/ask",methods=["POST","OPTIONS"])
def ask():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d=request.json or {};q=(d.get("question") or "").strip()
    if not q: return jsonify({"steps":["Ask me anything."],"example":"balls"}),400
    out=teach(q,d.get("level","Anyone"),(d.get("mood") or "neutral").lower())
    out["text"]=" ".join(out["steps"]);return jsonify(out)
@app.route("/health")
def health(): return jsonify({"ok":True,"tavily":bool(TAVILY_KEY),"groq":bool(GROQ_KEY)})
@app.route("/")
def home(): return HTML
HTML=r"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE LIVE</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial;background:radial-gradient(1000px 620px at 12% 0%,#432b8f,#0c0c22 62%);color:#fff}
header{height:60px;display:flex;align-items:center;justify-content:space-between;padding:0 20px;background:#ffffff12;backdrop-filter:blur(12px);border-bottom:1px solid #ffffff24}
main{display:grid;grid-template-columns:44% 56%;height:calc(100vh - 60px)}@media(max-width:900px){main{grid-template-columns:1fr;height:auto}}
.stage{position:relative;overflow:hidden;background:linear-gradient(180deg,#2e2e6b,#191940 72%,#12122e);min-height:600px}
.stage:before{content:"";position:absolute;inset:0;background:radial-gradient(460px 320px at 50% 36%,#a855f755,transparent 70%)}
#wrap{position:absolute;bottom:26px;left:6%;width:min(390px,82%);transition:left 2.3s ease-in-out;z-index:3}
#avatar3d{width:100%;height:545px;display:block;filter:drop-shadow(0 24px 30px #000a)}
#loading{position:absolute;inset:auto 0 46% 0;text-align:center;font-weight:800;color:#e9d5ff}
#speech{position:absolute;top:16px;left:16px;right:16px;background:#fffffff4;color:#1e1b4b;border-radius:20px;padding:15px 17px;line-height:1.55;z-index:4;min-height:62px;box-shadow:0 14px 34px #0007;font-size:16px}
#cam{position:absolute;right:14px;bottom:104px;width:116px;border-radius:16px;border:2px solid #34d399;background:#000;z-index:5}
.controls{position:absolute;left:14px;bottom:14px;z-index:6;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button{border:0;border-radius:999px;padding:12px 18px;font-weight:800;cursor:pointer}
.talk{background:linear-gradient(135deg,#22c55e,#14b8a6);color:#fff;font-size:16px;box-shadow:0 10px 26px #22c55e55}
.talk.on{background:linear-gradient(135deg,#ef4444,#f97316)}
.primary{background:linear-gradient(135deg,#8b5cf6,#ec4899);color:#fff}
.ghost{background:#ffffff1c;color:#fff;border:1px solid #ffffff2c}
#state{color:#6ee7b7;font-weight:800}
.right{display:flex;flex-direction:column;padding:16px;gap:14px;overflow:auto}
.card{background:#fff;border-radius:24px;padding:16px;color:#111;box-shadow:0 18px 42px #0007}
.ask{background:#1d1d3df0;color:#fff;border:1px solid #ffffff22}
.boardWrap{position:relative}
#board{width:100%;height:400px;display:block;touch-action:none;cursor:crosshair;border-radius:14px;background:#fff}
#penCursor{position:absolute;width:26px;height:26px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fda4af,#e11d48);box-shadow:0 6px 14px #0006;display:none;z-index:3;pointer-events:none;transform:translate(-50%,-50%)}
.tools{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin-bottom:10px}.tools button{background:#ede9fe;color:#4c1d95;padding:9px 14px}
.row{display:flex;gap:8px}input,select{padding:13px;border-radius:14px;border:1px solid #ffffff2c;background:#12122b;color:#fff}#q{flex:1}
#chat{max-height:165px;overflow:auto;margin-top:10px}.msg{padding:11px 14px;border-radius:16px;margin:8px 0;line-height:1.55}.user{background:linear-gradient(135deg,#8b5cf6,#7c3aed);margin-left:34px}.ai{background:#2b2b55}
#mood{color:#fda4af;font-weight:800;background:#ffffff14;padding:7px 13px;border-radius:999px}
</style></head><body>
<header><b>🌍 LEARNIVERSE LIVE • HAANIYA TECH</b><span id="mood">Face: reading...</span></header>
<main>
<section class="stage" id="stage">
<div id="speech">Hello! I am LEARNI. Press Talk to LEARNI and speak to me.</div>
<div id="wrap"><canvas id="avatar3d"></canvas><div id="loading">LEARNI is coming...</div></div>
<video id="cam" autoplay muted playsinline></video>
<div class="controls">
<button class="talk" id="talkBtn" onclick="toggleTalk()">🎤 Talk to LEARNI</button>
<span id="state"></span>
</div>
</section>
<section class="right">
<div class="card">
<div class="tools"><b>🖊 Live Whiteboard</b>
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
</div><div id="chat"></div></div>
</section></main>

<script src="https://cdn.jsdelivr.net/npm/face-api.js@0.22.2/dist/face-api.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let mood="neutral",lastMood="",tool="pen",greeted=false,talkMode=false,rec=null,lastHeard="",busy=false;
const REACT={happy:"You look happy! Challenge mode today.",sad:"You look sad. It is okay, I will teach slowly and easily.",tired:"You look tired. Only a short light lesson today.",confused:"You look confused. I will explain again with a real-life example.",angry:"You look upset. We will go calmly, one step at a time.",neutral:"I can see you. Talk to me, I will teach according to your mood."};
function setSpeech(t){document.getElementById("speech").textContent=t}
function setState(t){document.getElementById("state").textContent=t}
/* FEMALE VOICE, language matched to text */
let voices=[];
function loadVoices(){voices=speechSynthesis.getVoices()}
if("speechSynthesis" in window){loadVoices();speechSynthesis.onvoiceschanged=loadVoices}
function pickVoice(text){
 let lang=/[\u0C00-\u0C7F]/.test(text)?"te":/[\u0900-\u097F]/.test(text)?"hi":/[\u0B80-\u0BFF]/.test(text)?"ta":/[\uAC00-\uD7A3]/.test(text)?"ko":/[\u3040-\u30FF]/.test(text)?"ja":/[\u4E00-\u9FFF]/.test(text)?"zh":"en";
 let pool=voices.filter(v=>v.lang&&v.lang.toLowerCase().startsWith(lang));
 let female=["aria","jenny","zira","samantha","google us english","ana","female","sara","emma","joanna","priya","heera","kalpana","swara"];
 return {voice:pool.find(v=>female.some(n=>v.name.toLowerCase().includes(n)))||pool[0]||null,lang:lang==="en"?"en-US":lang};
}
function speak(text){
 return new Promise(done=>{
  setSpeech(text);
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
/* LIVE TALK LOOP: you speak -> she answers -> she listens again */
function toggleTalk(){
 talkMode=!talkMode;let b=document.getElementById("talkBtn");
 if(talkMode){b.textContent="⏹ Stop Talking";b.classList.add("on");speak("I am listening. Talk to me.").then(listenNow)}
 else{b.textContent="🎤 Talk to LEARNI";b.classList.remove("on");setState("");try{rec&&rec.stop()}catch(e){}speechSynthesis.cancel();window.avatarTalking=false}
}
function listenNow(){
 if(!talkMode||busy)return;
 let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){setSpeech("Voice talk needs Chrome. Please open in Chrome.");return}
 try{rec&&rec.stop()}catch(e){}
 rec=new SR();rec.lang="en-IN";rec.interimResults=true;rec.continuous=false;
 setState("● Listening...");window.avatarListening=true;
 rec.onresult=e=>{
  let txt="";for(let r of e.results)txt+=r[0].transcript;
  setSpeech("You: "+txt);
  if(e.results[e.results.length-1].isFinal&&txt.trim()&&txt.trim()!==lastHeard){
   lastHeard=txt.trim();window.avatarListening=false;setState("● Thinking...");
   try{rec.stop()}catch(err){}
   sendDirect(lastHeard);
  }
 };
 rec.onerror=()=>{if(talkMode&&!busy)setTimeout(listenNow,900)};
 rec.onend=()=>{if(talkMode&&!busy&&!window.avatarTalking)setTimeout(listenNow,650)};
 try{rec.start()}catch(e){}
}
/* AUTO FACE */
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
/* BOARD: you write */
let board=document.getElementById("board"),ctx=board.getContext("2d"),drawing=false;
function bg(){ctx.fillStyle="#fff";ctx.fillRect(0,0,board.width,board.height);ctx.strokeStyle="#e7e7ef";ctx.lineWidth=1;for(let y=66;y<board.height;y+=66){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(board.width,y);ctx.stroke()}}
bg();
function pos(e){let r=board.getBoundingClientRect();let x=e.touches?e.touches[0].clientX:e.clientX;let y=e.touches?e.touches[0].clientY:e.clientY;return{x:(x-r.left)*board.width/r.width,y:(y-r.top)*board.height/r.height}}
board.addEventListener("mousedown",e=>{drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)});
board.addEventListener("mousemove",e=>{if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineJoin="round";ctx.lineTo(p.x,p.y);ctx.stroke()});
window.addEventListener("mouseup",()=>drawing=false);
board.addEventListener("touchstart",e=>{e.preventDefault();drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)},{passive:false});
board.addEventListener("touchmove",e=>{e.preventDefault();if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineTo(p.x,p.y);ctx.stroke()},{passive:false});
board.addEventListener("touchend",()=>drawing=false);
async function readBoard(){setSpeech("I am reading your board...");try{let r=await Tesseract.recognize(board.toDataURL(),"eng");let t=(r.data.text||"").trim();if(t)sendDirect(t);else setSpeech("Write big and clear on the board.")}catch(e){setSpeech("I could not read the board.")}}
/* BOARD: LEARNI writes letter by letter with a moving pen */
function wrapLines(text,max){let words=text.split(" "),lines=[],line="";for(let w of words){if((line+w).length>max){lines.push(line);line=""}line+=w+" "}if(line)lines.push(line);return lines}
async function writeLine(text,y){
 ctx.font="600 29px 'Comic Sans MS','Segoe Print',cursive";ctx.fillStyle="#172554";
 let pen=document.getElementById("penCursor"),r=board.getBoundingClientRect();
 pen.style.display="block";
 let x=36;
 for(let ch of text){
  ctx.fillText(ch,x,y);
  pen.style.left=((x+14)/board.width*r.width)+"px";
  pen.style.top=((y-10)/board.height*r.height)+"px";
  x+=ctx.measureText(ch).width;
  window.avatarWriting=true;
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
 bg();
 ctx.font="800 31px Arial";ctx.fillStyle="#6d28d9";
 ctx.fillText("LEARNI • "+mood.toUpperCase()+" MODE",34,48);
 let y=108;
 for(let step of steps.slice(0,6)){
  for(let line of wrapLines(step,52)){
   if(y>540){bg();y=108}
   let speaking=speak(step);
   await writeLine(line,y);y+=44;
   await speaking;
   break;
  }
  await new Promise(r=>setTimeout(r,260));
 }
 if(window.walkTo)window.walkTo("left");
}
/* TEACH */
function addMsg(who,t){let d=document.createElement("div");d.className="msg "+(who==="You"?"user":"ai");d.textContent=(who==="You"?"You: ":"LEARNI: ")+t;let c=document.getElementById("chat");c.appendChild(d);c.scrollTop=c.scrollHeight}

let lastSteps=[],lastExample="balls",lastQuestion="";
async function voiceCommand(q){
 let t=q.toLowerCase();
 if(/clear (the )?board|board saaf/.test(t)){bg();await speak("Board cleared.");return true}
 if(/walk to (the )?board|board ke paas/.test(t)){if(window.walkTo)window.walkTo("board");await speak("Coming to the board.");return true}
 if(/come here|come to me|yahan aao|mere paas/.test(t)){if(window.walkTo)window.walkTo("left");await speak("I am here.");return true}
 if(/^(stop|ruk jao|bas)$/.test(t.trim())){speechSynthesis.cancel();await speak("Okay, stopped.");return true}
 if(/repeat|again|dobara/.test(t)&&lastSteps.length){await teachLive(lastSteps,lastExample);return true}
 if(/give (me )?(an )?example|example do/.test(t)&&lastQuestion){await sendDirect(lastQuestion+" give only a real life example");return true}
 if(/quiz me|test me|question pucho/.test(t)){await sendDirect("Quiz me one question at a time on "+(lastQuestion||"NCERT Class 10 Science")+" and wait for my answer");return true}
 if(/ncert/.test(t)&&!/teach|explain|chapter|class/.test(t)){await speak("NCERT mode on. Tell me class, subject and chapter, like Class 10 Science Light chapter.");return true}
 return false;
}
async function sendDirect(q){
 if(busy)return;busy=true;addMsg("You",q);if(await voiceCommand(q)){busy=false;if(talkMode)setTimeout(listenNow,500);return}lastQuestion=q;setState("● Thinking...");
 setSpeech("Your mood is "+mood+". Let me show you with a real-life example...");
 try{
  let r=await fetch("/api/ask",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q,level:document.getElementById("level").value,mood:mood})});
  let j=await r.json();addMsg("LEARNI",j.text);lastSteps=j.steps||[];lastExample=j.example||"balls";
  await teachLive(j.steps||[],j.example||"balls");
 }catch(e){await speak("Connection problem. Please try again.")}
 busy=false;setState(talkMode?"● Listening...":"");
 if(talkMode)setTimeout(listenNow,500);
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
const camera=new THREE.PerspectiveCamera(33,0.72,0.1,100);camera.position.set(0,1.42,4.55);camera.lookAt(0,0.95,0);
scene.add(new THREE.HemisphereLight(0xffffff,0x334,2.5));
const key=new THREE.DirectionalLight(0xffffff,2.4);key.position.set(2,4,4);scene.add(key);
const floor=new THREE.Mesh(new THREE.CircleGeometry(1.65,44),new THREE.MeshStandardMaterial({color:0x2c2c60}));
floor.rotation.x=-Math.PI/2;scene.add(floor);
let model=null,bones={},rest={},walking=false,clock=new THREE.Clock();
let exampleGroup=new THREE.Group();exampleGroup.position.set(0.92,0,0.25);scene.add(exampleGroup);
function mat(c){return new THREE.MeshStandardMaterial({color:c,roughness:0.45})}
function add(mesh,x,y,z){mesh.position.set(x,y,z);exampleGroup.add(mesh);return mesh}
function clearExample(){while(exampleGroup.children.length)exampleGroup.remove(exampleGroup.children[0])}
window.showExample=function(type){
 clearExample();
 if(type==='plant'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.12,0.24,20),mat(0xb45309)),0,0.12,0);
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.025,0.035,0.55,10),mat(0x16a34a)),0,0.5,0);
  for(let i=0;i<6;i++){let leaf=add(new THREE.Mesh(new THREE.SphereGeometry(0.14,16,12),mat(0x22c55e)),Math.cos(i)*0.17,0.72+Math.sin(i*2)*0.1,Math.sin(i)*0.17);leaf.scale.set(1.4,0.35,0.7);leaf.rotation.y=-i}
  add(new THREE.Mesh(new THREE.SphereGeometry(0.17,24,18),new THREE.MeshBasicMaterial({color:0xfacc15})),0.42,1.25,-0.15);
 }else if(type==='pizza'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.42,0.42,0.05,36),mat(0xf59e0b)),0,0.55,0).rotation.x=0.5;
  for(let i=0;i<8;i++)add(new THREE.Mesh(new THREE.CylinderGeometry(0.07,0.07,0.065,16),mat(0xdc2626)),Math.cos(i*0.8)*0.25,0.58+Math.sin(i)*0.03,Math.sin(i*0.8)*0.18);
 }else if(type==='earth'){
  add(new THREE.Mesh(new THREE.SphereGeometry(0.42,36,26),mat(0x2563eb)),0,0.75,0);
  for(let i=0;i<7;i++){let land=add(new THREE.Mesh(new THREE.SphereGeometry(0.13,14,10),mat(0x22c55e)),Math.cos(i*1.7)*0.36,0.75+Math.sin(i*2.3)*0.22,Math.sin(i*1.7)*0.36);land.scale.set(1,0.55,0.35)}
 }else if(type==='rocket'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.2,0.72,24),mat(0xe5e7eb)),0,0.72,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.17,0.34,24),mat(0xdc2626)),0,1.25,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.13,0.42,20),new THREE.MeshBasicMaterial({color:0xf97316})),0,0.18,0).rotation.x=Math.PI;
  for(let i=0;i<3;i++){let fin=add(new THREE.Mesh(new THREE.BoxGeometry(0.04,0.3,0.2),mat(0xdc2626)),Math.cos(i*2.1)*0.2,0.42,Math.sin(i*2.1)*0.2);fin.rotation.y=-i*2.1}
 }else if(type==='water'){
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.3,0.24,0.62,28),new THREE.MeshStandardMaterial({color:0x93c5fd,transparent:true,opacity:0.45})),0,0.45,0);
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.27,0.22,0.42,28),mat(0x0284c7)),0,0.35,0);
  for(let i=0;i<8;i++)add(new THREE.Mesh(new THREE.SphereGeometry(0.035,10,8),mat(0xe0f2fe)),Math.sin(i*2)*0.16,0.25+i*0.06,Math.cos(i*2)*0.16);
 }else if(type==='heart'){
  let h=add(new THREE.Mesh(new THREE.SphereGeometry(0.34,28,22),mat(0xe11d48)),0,0.78,0);h.scale.set(1,1.12,0.82);h.name='pulse';
  add(new THREE.Mesh(new THREE.CylinderGeometry(0.07,0.09,0.34,14),mat(0xbe123c)),0.08,1.18,0).rotation.z=-0.35;
 }else if(type==='money'){
  for(let i=0;i<5;i++){let coin=add(new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.045,28),mat(0xfacc15)),Math.sin(i)*0.13,0.25+i*0.13,Math.cos(i)*0.08);coin.rotation.z=0.25}
 }else if(type==='clock'){
  let face=add(new THREE.Mesh(new THREE.CylinderGeometry(0.42,0.42,0.06,40),mat(0xffffff)),0,0.78,0);face.rotation.x=Math.PI/2;
  let h1=add(new THREE.Mesh(new THREE.BoxGeometry(0.035,0.27,0.02),mat(0x111827)),0,0.9,0.05);
  let h2=add(new THREE.Mesh(new THREE.BoxGeometry(0.035,0.36,0.02),mat(0xdc2626)),0.11,0.78,0.06);h2.rotation.z=-1.2;h2.name='hand';
 }else if(type==='house'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.62,0.5,0.52),mat(0xfde68a)),0,0.42,0);
  add(new THREE.Mesh(new THREE.ConeGeometry(0.52,0.36,4),mat(0xb45309)),0,0.85,0).rotation.y=Math.PI/4;
  add(new THREE.Mesh(new THREE.BoxGeometry(0.16,0.3,0.03),mat(0x92400e)),0,0.32,0.28);
 }else if(type==='car'){
  add(new THREE.Mesh(new THREE.BoxGeometry(0.82,0.24,0.4),mat(0xdc2626)),0,0.38,0);
  add(new THREE.Mesh(new THREE.BoxGeometry(0.44,0.24,0.36),mat(0x991b1b)),-0.03,0.6,0);
  [[-0.27,0.21],[0.27,0.21],[-0.27,-0.21],[0.27,-0.21]].forEach(p=>{let w=add(new THREE.Mesh(new THREE.CylinderGeometry(0.11,0.11,0.07,20),mat(0x111827)),p[0],0.18,p[1]);w.rotation.x=Math.PI/2});
 }else if(type==='book'){
  let b=add(new THREE.Mesh(new THREE.BoxGeometry(0.56,0.72,0.09),mat(0x7c3aed)),0,0.68,0);b.rotation.z=-0.12;
  add(new THREE.Mesh(new THREE.BoxGeometry(0.48,0.64,0.1),mat(0xffffff)),0.02,0.68,0.01).rotation.z=-0.12;
 }else{
  [0xef4444,0x22c55e,0x3b82f6,0xfacc15,0xec4899].forEach((c,i)=>add(new THREE.Mesh(new THREE.SphereGeometry(0.16,24,18),mat(c)),Math.cos(i*1.26)*0.3,0.35+Math.abs(Math.sin(i))*0.35,Math.sin(i*1.26)*0.22));
 }
 exampleGroup.scale.set(0.01,0.01,0.01);
};
function bone(n){let b=null;model.traverse(o=>{if(o.isBone&&(o.name===n||o.name.endsWith(n)))b=o});return b}
new GLTFLoader().load('https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/Michelle.glb',g=>{
 model=g.scene;model.position.x=-0.42;scene.add(model);
 model.traverse(o=>{if(o.isMesh&&/glass|spec|sunglass|eyewear/i.test(o.name))o.visible=false});
 ['Hips','Spine','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg'].forEach(n=>bones[n]=bone(n));
 if(bones.LeftArm)bones.LeftArm.rotation.z+=1.18;
 if(bones.RightArm)bones.RightArm.rotation.z-=1.18;
 Object.keys(bones).forEach(n=>{if(bones[n])rest[n]=bones[n].rotation.clone()});
 document.getElementById('loading').style.display='none';
},undefined,()=>{document.getElementById('loading').textContent='LEARNI could not load. Refresh.'});
window.walkTo=function(where){
 document.getElementById('wrap').style.left=where==='board'?'34%':'6%';
 walking=true;
 if(model)model.rotation.y=where==='board'?Math.PI/2:-Math.PI/2;
 setTimeout(()=>{walking=false;if(model)model.rotation.y=where==='board'?0.35:0},2350);
};
function resize(){let w=canvas.clientWidth||390;renderer.setSize(w,545,false);camera.aspect=w/545;camera.updateProjectionMatrix()}
addEventListener('resize',resize);resize();
renderer.setAnimationLoop(()=>{
 let t=clock.getElapsedTime();
 if(exampleGroup.scale.x<1){let s=Math.min(1,exampleGroup.scale.x+0.035);exampleGroup.scale.set(s,s,s)}
 exampleGroup.rotation.y=Math.sin(t*0.8)*0.28;
 exampleGroup.position.y=Math.sin(t*1.7)*0.035;
 exampleGroup.children.forEach(c=>{if(c.name==='pulse'){let s=1+Math.sin(t*5)*0.06;c.scale.set(s,s*1.12,s*0.82)}if(c.name==='hand')c.rotation.z=-1.2-t*0.5});
 if(model){
  let sw=walking?Math.sin(t*7.2):0;
  if(bones.LeftUpLeg)bones.LeftUpLeg.rotation.x=rest.LeftUpLeg.x+sw*0.62;
  if(bones.RightUpLeg)bones.RightUpLeg.rotation.x=rest.RightUpLeg.x-sw*0.62;
  if(bones.LeftLeg)bones.LeftLeg.rotation.x=rest.LeftLeg.x+Math.max(0,-sw)*0.88;
  if(bones.RightLeg)bones.RightLeg.rotation.x=rest.RightLeg.x+Math.max(0,sw)*0.88;
  if(bones.LeftArm)bones.LeftArm.rotation.x=rest.LeftArm.x-sw*0.5;
  if(bones.RightArm){
   let gesture=window.avatarWriting?-0.38+Math.sin(t*9)*0.07:window.avatarTalking?-0.14+Math.sin(t*5)*0.09:sw*0.45;
   bones.RightArm.rotation.x=rest.RightArm.x+gesture;
  }
  if(bones.RightForeArm)bones.RightForeArm.rotation.x=rest.RightForeArm.x+(window.avatarWriting?-0.28+Math.sin(t*11)*0.08:window.avatarTalking?-0.18+Math.sin(t*6)*0.07:0);
  if(bones.Head){bones.Head.rotation.y=(window.lookingAtExample?0.42:Math.sin(t*0.7)*0.09);bones.Head.rotation.x=window.avatarListening?Math.sin(t*2.2)*0.05:0}
  if(bones.Spine)bones.Spine.rotation.x=rest.Spine.x+Math.sin(t*1.6)*0.025;
  model.position.y=walking?Math.abs(Math.sin(t*7.2))*0.045:Math.sin(t*1.6)*0.012;model.rotation.z=walking?0:Math.sin(t*0.55)*0.012;
 }
 renderer.render(scene,camera);
});
</script>
</body></html>"""
if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
