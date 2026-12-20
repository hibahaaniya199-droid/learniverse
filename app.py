
# LEARNIVERSE - HAANIYA TECH
# LEARNI photo is INSIDE this file. No separate upload.
# Face reading starts BY ITSELF when page opens. No button.
# Render keys: TAVILY_API_KEY + GROQ_API_KEY
from flask import Flask, request, jsonify
import re, os, urllib.request, urllib.parse, json as _json
app=Flask(__name__)
@app.after_request
def _c(r):
    r.headers["Access-Control-Allow-Origin"]="*";r.headers["Access-Control-Allow-Headers"]="Content-Type";r.headers["Access-Control-Allow-Methods"]="GET,POST,OPTIONS";return r
TAVILY_KEY=os.environ.get("TAVILY_API_KEY","");GROQ_KEY=os.environ.get("GROQ_API_KEY","")
MOOD={"happy":"Student HAPPY. Energetic, one challenge.","sad":"Student SAD. Gentle, slow, encourage first, easy words.","tired":"Student TIRED. Very short, one idea only.","confused":"Student CONFUSED. Stop, go back, tiny steps, daily-life example.","angry":"Student ANGRY. Calm, short, give choice.","neutral":"Student NEUTRAL. Warm and clear."}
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
    try:
        req=urllib.request.Request("https://en.wikipedia.org/api/rest_v1/page/summary/"+urllib.parse.quote(q),headers={"User-Agent":"LEARNIVERSE"})
        with urllib.request.urlopen(req,timeout=8) as r:
            d=_json.loads(r.read().decode())
            if d.get("extract"): return d["extract"]
    except Exception: pass
    return "Teach from general knowledge."
def teach(q,grade,lang,mood):
    f=facts(q)
    if not GROQ_KEY: return [f"Topic: {q}",f[:800],"Real life: Isko ghar ki cheez se jodo.","Summary: "+f[:250]]
    p=(f"You are LEARNI, real human teacher, LEARNIVERSE by HAANIYA TECH. Student {grade}, language {lang}, face mood {mood}. {MOOD.get(mood,MOOD['neutral'])} "
       f"Question: {q}. Facts: {f[:1400]}. Teach in exactly 6 short numbered whiteboard lines: 1 real-life hook from home/school/market/kitchen/cricket, "
       f"2 simple meaning, 3 real-life example with daily objects, 4 step-by-step with same example, 5 now you try one small question, 6 one-line summary.")
    try:
        data=_json.dumps({"model":"llama-3.1-8b-instant","messages":[{"role":"user","content":p}],"temperature":0.7,"max_tokens":1000})
        req=urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",data=data.encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+GROQ_KEY})
        with urllib.request.urlopen(req,timeout=20) as r:
            a=_json.loads(r.read().decode())["choices"][0]["message"]["content"]
            return [s.strip() for s in a.split("\n") if s.strip()][:8]
    except Exception as e:
        print(e);return [f"Topic: {q}",f[:800],"Real life: Isko apne ghar se jodo.","Summary: "+f[:250]]
def maths(q):
    m=re.fullmatch(r"(\d+(?:\.\d+)?)([+\-*/x])(\d+(?:\.\d+)?)",q.lower().replace(" ","").replace("?",""))
    if not m: return None
    a,op,b=float(m.group(1)),m.group(2),float(m.group(3))
    ans=a+b if op=="+" else a-b if op=="-" else a*b if op in("*","x") else (a/b if b else 0)
    t=str(int(ans)) if ans==int(ans) else str(round(ans,2))
    return [f"{m.group(1)} {op} {m.group(3)} = {t}","Real life: cheezein gin ke milao.",f"Final answer = {t}"]
@app.route("/api/ask_real",methods=["POST","OPTIONS"])
def ask():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d=request.json or {};q=(d.get("question") or "").strip()
    if not q: return jsonify({"text":"Ask me anything."}),400
    mood=(d.get("mood") or "neutral").lower()
    steps=maths(q) or teach(q,d.get("grade","Grade 10"),d.get("language","English"),mood)
    return jsonify({"steps":steps,"text":" ".join(steps),"mood":mood})
@app.route("/health")
def health(): return jsonify({"ok":True,"tavily":bool(TAVILY_KEY),"groq":bool(GROQ_KEY)})
@app.route("/")
def home(): return HTML
HTML=r"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#0e0e1e;color:#fff}
header{height:58px;display:flex;align-items:center;justify-content:space-between;padding:0 18px;border-bottom:1px solid #ffffff20}
main{display:grid;grid-template-columns:42% 58%;height:calc(100vh - 58px)}@media(max-width:850px){main{grid-template-columns:1fr;height:auto}}
.stage{position:relative;overflow:hidden;background:linear-gradient(#23235a,#12122a);min-height:560px}
.floor{position:absolute;left:0;right:0;bottom:0;height:82px;background:#1a1a38;border-top:3px solid #7c5cff}
#wrap{position:absolute;bottom:40px;left:10%;width:min(340px,74%);transition:left 2.4s ease-in-out;z-index:3}
#avatar3d{width:100%;height:520px;display:block}#loading{position:absolute;inset:auto 0 45% 0;text-align:center;font-weight:800;color:#c4b5fd}

@keyframes wb{from{transform:translateY(0) rotate(-1.3deg)}to{transform:translateY(-14px) rotate(1.3deg)}}
@keyframes tb{from{transform:translateY(0)}to{transform:translateY(-6px) scale(1.012)}}
#speech{position:absolute;top:16px;left:16px;right:16px;background:#fff;color:#111;border-radius:18px;padding:14px;line-height:1.55;z-index:4;min-height:62px}
#cam{position:absolute;right:14px;bottom:96px;width:118px;border-radius:14px;border:2px solid #22c55e;background:#000;z-index:5}
.controls{position:absolute;left:14px;bottom:14px;z-index:6;display:flex;gap:7px}
button{border:0;border-radius:999px;padding:11px 16px;font-weight:800;cursor:pointer}.primary{background:#7c5cff;color:#fff}.ghost{background:#2a2a4d;color:#fff}
.right{display:flex;flex-direction:column;padding:14px;gap:12px;overflow:auto}
.card{background:#fff;color:#111;border-radius:20px;padding:14px}.ask{background:#1c1c36;color:#fff}
#board{width:100%;height:380px;display:block;touch-action:none;cursor:crosshair}
.tools{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin-bottom:8px}.tools button{background:#eee}
.row{display:flex;gap:8px}input,select{padding:12px;border-radius:12px;border:1px solid #ffffff25;background:#0e0e1e;color:#fff}#q{flex:1}
#chat{max-height:180px;overflow:auto;margin-top:10px}.msg{padding:11px;border-radius:14px;margin:8px 0;line-height:1.55}.user{background:#7c5cff;margin-left:34px}.ai{background:#29294d}
#mood{color:#fda4af;font-weight:800}</style></head><body>
<header><b>LEARNIVERSE - HAANIYA TECH</b><span id="mood">Face: reading...</span></header>
<main>
<section class="stage" id="stage">
<div id="speech">Hello! I am LEARNI. I am reading your face by myself...</div>
<div id="wrap"><canvas id="avatar3d"></canvas><div id="loading">LEARNI is coming...</div></div>
<video id="cam" autoplay muted playsinline></video><div class="floor"></div>
<div class="controls"><button class="ghost" onclick="walkTo('left')">Walk to You</button><button class="ghost" onclick="walkTo('board')">Walk to Board</button></div>
</section>
<section class="right">
<div class="card"><div class="tools"><b>Whiteboard</b>
<input type="color" id="pen" value="#111111" style="width:48px;padding:2px;background:#fff">
<button onclick="tool='pen'">Pen</button><button onclick="tool='eraser'">Eraser</button>
<button onclick="bg()">Clear</button><button onclick="readBoard()" style="background:#22c55e;color:#fff">Read My Board</button></div>
<canvas id="board" width="1000" height="560"></canvas></div>
<div class="card ask"><div class="row">
<select id="grade"><option>Grade 10</option><option>Grade 5</option><option>Grade 8</option><option>Grade 9</option><option>Grade 11</option><option>Grade 12</option><option>College</option><option>PHD</option></select>
<select id="lang"><option>English</option><option>Hindi</option><option>Telugu</option><option>Tamil</option><option>Korean</option><option>Japanese</option><option>Chinese</option><option>Spanish</option><option>French</option><option>Arabic</option></select></div>
<div class="row" style="margin-top:9px"><button class="ghost" onclick="mic()">Mic</button>
<input id="q" placeholder="Ask anything..." onkeydown="if(event.key==='Enter')sendMsg()">
<button class="primary" onclick="sendMsg()">Teach Me</button></div><div id="chat"></div></div>
</section></main>
<script src="https://cdn.jsdelivr.net/npm/face-api.js@0.22.2/dist/face-api.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let mood="neutral",lastMood="",tool="pen",greeted=false;
const REACT={happy:"You look happy! Today we will learn in challenge mode.",sad:"You look sad. It is okay, I will teach very slowly and easily.",tired:"You look tired. Today we will do only a short and light lesson.",confused:"You look confused. Wait, I will explain again with a real-life example.",angry:"You look upset. Stay calm, we will take one small step at a time.",neutral:"I can see you. Ask me anything, I will teach according to your mood."};
function setSpeech(t){document.getElementById("speech").textContent=t}
let femaleVoice=null;
function pickVoice(){let vs=speechSynthesis.getVoices().filter(v=>v.lang&&v.lang.toLowerCase().startsWith("en"));let names=["aria","jenny","zira","samantha","google us english","microsoft ana","female","sara","catherine","emma","joanna"];femaleVoice=vs.find(v=>names.some(n=>v.name.toLowerCase().includes(n)))||vs.find(v=>v.lang==="en-US")||vs[0]||null}
if("speechSynthesis" in window){pickVoice();speechSynthesis.onvoiceschanged=pickVoice}
function speak(t){setSpeech(t);try{speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(t);pickVoice();if(femaleVoice)u.voice=femaleVoice;u.lang="en-US";u.pitch=1.15;u.rate=(mood==="sad"||mood==="tired")?0.88:0.98;u.onstart=()=>{window.avatarTalking=true};u.onend=()=>{window.avatarTalking=false};speechSynthesis.speak(u)}catch(e){}}
async function autoFace(){
 try{
  const url="https://cdn.jsdelivr.net/gh/justadudewhohacks/face-api.js@master/weights";
  await faceapi.nets.tinyFaceDetector.loadFromUri(url);
  await faceapi.nets.faceExpressionNet.loadFromUri(url);
  let stream=await navigator.mediaDevices.getUserMedia({video:true,audio:false});
  document.getElementById("cam").srcObject=stream;
  setInterval(readFace,1500); readFace();
 }catch(e){document.getElementById("mood").textContent="Face: camera blocked";setSpeech("Please allow the camera, then I will read your mood and teach you myself.")}
}
async function readFace(){
 let v=document.getElementById("cam"); if(!v||v.readyState<2)return;
 try{
  let r=await faceapi.detectSingleFace(v,new faceapi.TinyFaceDetectorOptions()).withFaceExpressions();
  if(!r)return; let ex=r.expressions;
  let map={happy:"happy",sad:"sad",angry:"angry",fearful:"confused",disgusted:"confused"};
  let best="neutral",score=0.42;
  for(let k in map){if(ex[k]>score){score=ex[k];best=map[k]}}
  mood=ex.neutral>0.78?"neutral":best;
  document.getElementById("mood").textContent="Face: "+mood;
  if(mood!==lastMood){lastMood=mood;if(!greeted){greeted=true;speak(REACT[mood])}else if(mood==="sad"||mood==="confused"||mood==="tired"){speak(REACT[mood])}}
 }catch(e){}
}
window.addEventListener("load",autoFace);
let board=document.getElementById("board"),ctx=board.getContext("2d"),drawing=false;
function bg(){ctx.fillStyle="#fff";ctx.fillRect(0,0,board.width,board.height);ctx.strokeStyle="#e7e7ef";for(let y=64;y<board.height;y+=64){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(board.width,y);ctx.stroke()}}
bg();
function pos(e){let r=board.getBoundingClientRect();let x=e.touches?e.touches[0].clientX:e.clientX;let y=e.touches?e.touches[0].clientY:e.clientY;return{x:(x-r.left)*board.width/r.width,y:(y-r.top)*board.height/r.height}}
board.addEventListener("mousedown",e=>{drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)});
board.addEventListener("mousemove",e=>{if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineTo(p.x,p.y);ctx.stroke()});
window.addEventListener("mouseup",()=>drawing=false);
board.addEventListener("touchstart",e=>{e.preventDefault();drawing=true;let p=pos(e);ctx.beginPath();ctx.moveTo(p.x,p.y)},{passive:false});
board.addEventListener("touchmove",e=>{e.preventDefault();if(!drawing)return;let p=pos(e);ctx.strokeStyle=tool==="eraser"?"#fff":document.getElementById("pen").value;ctx.lineWidth=tool==="eraser"?36:6;ctx.lineCap="round";ctx.lineTo(p.x,p.y);ctx.stroke()},{passive:false});
board.addEventListener("touchend",()=>drawing=false);
async function readBoard(){setSpeech("I am reading your board...");try{let r=await Tesseract.recognize(board.toDataURL(),"eng");let t=(r.data.text||"").trim();if(t)sendDirect(t);else setSpeech("Please write big and clear on the board.")}catch(e){setSpeech("I could not read the board.")}}
async function writeSteps(steps){walkTo("board");await new Promise(r=>setTimeout(r,2500));bg();ctx.fillStyle="#111";ctx.font="bold 32px Arial";ctx.fillText("LEARNI - "+mood.toUpperCase()+" MODE",34,50);ctx.font="27px Arial";let y=112;
 for(let step of steps.slice(0,6)){let words=step.split(" "),line="";for(let w of words){if((line+w).length>54){ctx.fillText(line,34,y);y+=40;line="";await new Promise(r=>setTimeout(r,240))}line+=w+" "}if(line){ctx.fillText(line,34,y);y+=54}speak(step);await new Promise(r=>setTimeout(r,1500))}walkTo("left")}
function addMsg(who,t){let d=document.createElement("div");d.className="msg "+(who==="You"?"user":"ai");d.textContent=(who==="You"?"You: ":"LEARNI: ")+t;document.getElementById("chat").appendChild(d)}
async function sendDirect(q){addMsg("You",q);setSpeech("Your mood is "+mood+". I will teach you in that style...");
 try{let r=await fetch("/api/ask_real",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q,grade:document.getElementById("grade").value,language:"English",mood:mood})});let j=await r.json();addMsg("LEARNI",j.text);writeSteps(j.steps||[])}catch(e){setSpeech("Connection error.")}}
function sendMsg(){let i=document.getElementById("q");let q=i.value.trim();if(!q)return;i.value="";sendDirect(q)}
function mic(){let SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){alert("Mic needs Chrome");return}let r=new SR();r.onresult=e=>sendDirect(e.results[0][0].transcript);r.start()}
</script>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const canvas=document.getElementById('avatar3d');
const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(32,0.72,0.1,100);camera.position.set(0,1.45,4.4);camera.lookAt(0,0.95,0);
scene.add(new THREE.HemisphereLight(0xffffff,0x333366,2.4));
const key=new THREE.DirectionalLight(0xffffff,2.2);key.position.set(2,4,4);scene.add(key);
const floor=new THREE.Mesh(new THREE.CircleGeometry(1.5,40),new THREE.MeshStandardMaterial({color:0x2a2a55}));floor.rotation.x=-Math.PI/2;scene.add(floor);
let model=null,bones={},rest={},walking=false,walkTarget=0,clock=new THREE.Clock();
function bone(n){let b=null;model.traverse(o=>{if(o.isBone&&(o.name===n||o.name.endsWith(n)))b=o});return b}
new GLTFLoader().load('https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/Michelle.glb',g=>{
 model=g.scene;scene.add(model);
 ['Hips','Spine','Neck','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftFoot','RightFoot'].forEach(n=>{bones[n]=bone(n);if(bones[n])rest[n]=bones[n].rotation.clone()});
 document.getElementById('loading').style.display='none';
},undefined,e=>{document.getElementById('loading').textContent='LEARNI could not load. Check internet and refresh.'});
window.walkTo=function(where){
 const wrap=document.getElementById('wrap');
 wrap.style.left=where==='board'?'52%':'10%';
 walking=true;
 if(model)model.rotation.y=where==='board'?Math.PI/2:-Math.PI/2;
 setTimeout(()=>{walking=false;if(model)model.rotation.y=0},2450);
};
function resize(){const w=canvas.clientWidth||340,h=520;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()}
addEventListener('resize',resize);resize();
renderer.setAnimationLoop(()=>{
 const t=clock.getElapsedTime();
 if(model){
  const sw=walking?Math.sin(t*7):0;
  if(bones.LeftUpLeg)bones.LeftUpLeg.rotation.x=rest.LeftUpLeg.x+sw*0.62;
  if(bones.RightUpLeg)bones.RightUpLeg.rotation.x=rest.RightUpLeg.x-sw*0.62;
  if(bones.LeftLeg)bones.LeftLeg.rotation.x=rest.LeftLeg.x+Math.max(0,-sw)*0.85;
  if(bones.RightLeg)bones.RightLeg.rotation.x=rest.RightLeg.x+Math.max(0,sw)*0.85;
  if(bones.LeftArm)bones.LeftArm.rotation.x=rest.LeftArm.x-sw*0.5;
  if(bones.RightArm)bones.RightArm.rotation.x=rest.RightArm.x+sw*0.5+(window.avatarTalking?Math.sin(t*5)*0.22-0.35:0);
  if(bones.RightForeArm)bones.RightForeArm.rotation.x=rest.RightForeArm.x+(window.avatarTalking?-0.55+Math.sin(t*6)*0.18:0);
  if(bones.Head)bones.Head.rotation.y=Math.sin(t*0.7)*0.08;
  if(bones.Spine)bones.Spine.rotation.x=rest.Spine.x+Math.sin(t*1.6)*0.025;
  model.position.y=walking?Math.abs(Math.sin(t*7))*0.045:Math.sin(t*1.6)*0.012;
 }
 renderer.render(scene,camera);
});
</script>
</body></html>"""
if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
