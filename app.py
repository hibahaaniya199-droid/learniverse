# LEARNIVERSE CLEAN - HAANIYA TECH
# LEARNI walks, talks, writes, teaches with real-life examples
# Render keys: TAVILY_API_KEY + GROQ_API_KEY
# 【entity-GitHub¦canonical_name=GitHub】 repo me ye files: app.py, requirements.txt, learni.webp

from flask import Flask, request, jsonify, send_file
import re, os, urllib.request, urllib.parse, json as _json

app = Flask(__name__)

@app.after_request
def _cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return r

TAVILY_KEY = os.environ.get("TAVILY_API_KEY", "")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")

MOOD_RULES = {
    "happy": "Student is HAPPY. Teach energetic, give one challenge.",
    "sad": "Student is SAD. Gentle, easy, slow, encourage first.",
    "tired": "Student is TIRED. Very short, one idea only.",
    "confused": "Student is CONFUSED. Go back, real-life example, tiny steps.",
    "angry": "Student is ANGRY. Calm, short, give choice.",
    "neutral": "Student is NEUTRAL. Warm and clear."
}

def search_facts(q):
    if TAVILY_KEY:
        try:
            data = _json.dumps({"api_key": TAVILY_KEY, "query": q,
                                "search_depth": "advanced", "max_results": 3,
                                "include_answer": True})
            req = urllib.request.Request(
                "https://api.tavily.com/search", data=data.encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=12) as r:
                d = _json.loads(r.read().decode())
                txt = (d.get("answer") or "") + " "
                for item in d.get("results", [])[:2]:
                    txt += (item.get("content") or "")[:500] + " "
                if len(txt.strip()) > 50:
                    return txt.strip()
        except Exception as e:
            print("Tavily failed:", e)
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={"User-Agent": "LEARNIVERSE/3.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            d = _json.loads(r.read().decode())
            if d.get("extract"):
                return d["extract"]
    except Exception:
        pass
    return "Teach from general knowledge."

def teach(question, grade, language, mood):
    facts = search_facts(question)
    if not GROQ_KEY:
        return [f"Topic: {question}", facts[:900],
                "Real-life example: Socho ye tumhare ghar me ho raha hai.",
                "Summary: " + facts[:300]]
    prompt = (
        f"You are LEARNI, a real human teacher in LEARNIVERSE by HAANIYA TECH. "
        f"Student: {grade}. Language: {language}. Mood: {mood}. "
        f"{MOOD_RULES.get(mood, MOOD_RULES['neutral'])} "
        f"Question: {question}. Facts: {facts[:1400]}. "
        f"Teach in exactly 6 short numbered lines for a whiteboard: "
        f"1 Hook with a real-life scene from home, school, market, kitchen or cricket. "
        f"2 Simple meaning in {language}. "
        f"3 Real-life example with names and objects student sees daily. "
        f"4 Step by step using that same example. "
        f"5 Now you try, one small question. "
        f"6 One-line summary. "
        f"Every line must connect to real life. No boring textbook language."
    )
    try:
        data = _json.dumps({
            "model": "llama-3.1-8b-instant",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7, "max_tokens": 1000})
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=data.encode(),
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + GROQ_KEY})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = _json.loads(r.read().decode())
            answer = d["choices"][0]["message"]["content"]
            return [s.strip() for s in answer.split("\n") if s.strip()][:8]
    except Exception as e:
        print("Groq failed:", e)
        return [f"Topic: {question}", facts[:900],
                "Real-life example: Isko apne ghar ki cheez se jodo.",
                "Summary: " + facts[:300]]

def solve_maths(q):
    clean = q.lower().replace(" ", "").replace("?", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([+\-*/x])(\d+(?:\.\d+)?)", clean)
    if not m:
        return None
    a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
    ans = a + b if op == "+" else a - b if op == "-" else a * b if op in ("*", "x") else (a / b if b else 0)
    text = str(int(ans)) if ans == int(ans) else str(round(ans, 2))
    return [f"{m.group(1)} {op} {m.group(3)} = {text}",
            f"Real life: {m.group(1)} cheezein aur {m.group(3)} cheezein milao.",
            f"Final answer = {text}"]

@app.route("/api/ask_real", methods=["POST", "OPTIONS"])
def ask_real():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    d = request.json or {}
    q = (d.get("question") or "").strip()
    if not q:
        return jsonify({"text": "Ask me anything."}), 400
    grade = d.get("grade", "Grade 10")
    language = d.get("language", "English")
    mood = (d.get("mood") or "neutral").lower()
    steps = solve_maths(q) or teach(q, grade, language, mood)
    return jsonify({"steps": steps, "text": " ".join(steps), "mood": mood})

@app.route("/learni.webp")
def learni_image():
    if os.path.exists("learni.webp"):
        return send_file("learni.webp")
    return "", 404

@app.route("/health")
def health():
    return jsonify({"ok": True, "tavily": bool(TAVILY_KEY), "groq": bool(GROQ_KEY)})

@app.route("/")
def home():
    return APP_HTML

APP_HTML = r'''<!DOCTYPE html>
<html><head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LEARNIVERSE</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Arial;background:#0e0e1e;color:#fff}
header{height:58px;display:flex;align-items:center;justify-content:space-between;padding:0 18px;border-bottom:1px solid #ffffff20}
main{display:grid;grid-template-columns:42% 58%;height:calc(100vh - 58px)}
@media(max-width:850px){main{grid-template-columns:1fr;height:auto}}
.stage{position:relative;overflow:hidden;background:linear-gradient(#20204a,#12122a);min-height:520px}
.floor{position:absolute;left:0;right:0;bottom:0;height:90px;background:#1a1a38;border-top:3px solid #7c5cff}
#learniWrap{position:absolute;bottom:54px;left:8%;width:min(330px,72%);transition:left 2.4s ease-in-out;z-index:3}
#learni{width:100%;display:block;border-radius:24px;box-shadow:0 24px 60px #0009}
.walking #learni{animation:walkBob .42s infinite alternate ease-in-out}
.talking #learni{animation:talkBob .28s infinite alternate ease-in-out}
@keyframes walkBob{from{transform:translateY(0) rotate(-1.2deg)}to{transform:translateY(-13px) rotate(1.2deg)}}
@keyframes talkBob{from{transform:translateY(0) scale(1)}to{transform:translateY(-5px) scale(1.012)}}
#speech{position:absolute;top:18px;left:18px;right:18px;background:#fff;color:#111;border-radius:18px;padding:14px;line-height:1.55;z-index:4;min-height:64px}
#cam{position:absolute;right:14px;bottom:104px;width:118px;border-radius:14px;border:2px solid #22c55e;background:#000;z-index:5}
.controls{position:absolute;left:14px;bottom:14px;z-index:6;display:flex;gap:7px;flex-wrap:wrap}
button{border:0;border-radius:999px;padding:11px 16px;font-weight:800;cursor:pointer}
.primary{background:#7c5cff;color:#fff}
.green{background:#22c55e;color:#fff}
.ghost{background:#2a2a4d;color:#fff}
.right{display:flex;flex-direction:column;padding:14px;gap:12px;overflow:auto}
.boardCard{background:#fff;color:#111;border-radius:20px;padding:14px}
#board{width:100%;height:390px;display:block;touch-action:none;cursor:crosshair}
.tools{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin-bottom:8px}
.tools button{background:#eee}
.askCard{background:#1c1c36;border-radius:20px;padding:14px}
.row{display:flex;gap:8px}
input,select{padding:12px;border-radius:12px;border:1px solid #ffffff25;background:#0e0e1e;color:#fff}
#q{flex:1}
#chat{max-height:190px;overflow:auto;margin-top:10px}
.msg{padding:11px;border-radius:14px;margin:8px 0;line-height:1.55}
.user{background:#7c5cff;margin-left:34px}
.ai{background:#29294d}
#mood{color:#fda4af;font-weight:800}
</style></head><body>

<header>
  <b>🌍 LEARNIVERSE • HAANIYA TECH</b>
  <span id="mood">Face: neutral</span>
</header>

<main>
  <section class="stage" id="stage">
    <div id="speech">Hello! Main LEARNI hu. Sawaal pucho, main chal ke board tak jaungi aur real-life example se padhaungi.</div>
    <div id="learniWrap"><img id="learni" src="/learni.webp" alt="LEARNI"></div>
    <video id="cam" autoplay muted playsinline></video>
    <div class="floor"></div>
    <div class="controls">
      <button class="ghost" onclick="walkTo('left')">🚶 Walk to You</button>
      <button class="ghost" onclick="walkTo('board')">🚶 Walk to Board</button>
      <button class="green" onclick="startFace()">📹 Read My Face</button>
    </div>
  </section>

  <section class="right">
    <div class="boardCard">
      <div class="tools">
        <b>🖊 Whiteboard</b>
        <input type="color" id="penColor" value="#111111" style="width:48px;padding:2px;background:#fff">
        <button onclick="tool='pen'">✏️ Pen</button>
        <button onclick="tool='eraser'">🧽 Eraser</button>
        <button onclick="clearBoard()">Clear</button>
        <button onclick="readBoard()" style="background:#22c55e;color:#fff">👀 Read My Board</button>
      </div>
      <canvas id="board" width="1000" height="560"></canvas>
    </div>

    <div class="askCard">
      <div class="row">
        <select id="grade">
          <option>Grade 10</option><option>Grade 5</option><option>Grade 8</option>
          <option>Grade 9</option><option>Grade 11</option><option>Grade 12</option>
          <option>College</option><option>PHD</option>
        </select>
        <select id="lang">
          <option>English</option><option>Hindi</option><option>Telugu</option>
          <option>Tamil</option><option>Korean</option><option>Japanese</option>
          <option>Chinese</option><option>Spanish</option><option>French</option>
          <option>Arabic</option>
        </select>
      </div>
      <div class="row" style="margin-top:9px">
        <button class="ghost" onclick="micNow()">🎤</button>
        <input id="q" placeholder="Ask anything... e.g. Photosynthesis kya hai?"
               onkeydown="if(event.key==='Enter')sendMsg()">
        <button class="primary" onclick="sendMsg()">Teach Me</button>
      </div>
      <div id="chat"></div>
    </div>
  </section>
</main>

<script src="https://cdn.jsdelivr.net/npm/face-api.js@0.22.2/dist/face-api.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let mood = "neutral";
let tool = "pen";
let faceTimer = null;

/* WALK */
function walkTo(where){
  let stage = document.getElementById("stage");
  let wrap = document.getElementById("learniWrap");
  stage.classList.add("walking");
  wrap.style.left = where === "board" ? "52%" : "8%";
  setSpeech(where === "board" ? "Chalo, board par likh ke samjhati hu." : "Main yahan hu, tumhare paas.");
  setTimeout(function(){ stage.classList.remove("walking"); }, 2450);
}

/* TALK */
function setSpeech(text){
  document.getElementById("speech").textContent = text;
}
function speak(text){
  setSpeech(text);
  try{
    speechSynthesis.cancel();
    let u = new SpeechSynthesisUtterance(text);
    let codes = {English:"en-US",Hindi:"hi-IN",Telugu:"te-IN",Tamil:"ta-IN",
      Korean:"ko-KR",Japanese:"ja-JP",Chinese:"zh-CN",Spanish:"es-ES",
      French:"fr-FR",Arabic:"ar-SA"};
    u.lang = codes[document.getElementById("lang").value] || "en-US";
    u.rate = mood === "tired" ? 0.82 : 0.96;
    u.onstart = function(){ document.getElementById("stage").classList.add("talking"); };
    u.onend = function(){ document.getElementById("stage").classList.remove("talking"); };
    speechSynthesis.speak(u);
  }catch(e){}
}

/* FACE */
async function startFace(){
  try{
    setSpeech("Ek minute, tumhara face padhna seekh rahi hu...");
    const url = "https://cdn.jsdelivr.net/gh/justadudewhohacks/face-api.js@master/weights";
    await faceapi.nets.tinyFaceDetector.loadFromUri(url);
    await faceapi.nets.faceExpressionNet.loadFromUri(url);
    let stream = await navigator.mediaDevices.getUserMedia({video:true, audio:false});
    document.getElementById("cam").srcObject = stream;
    setSpeech("Ab main tumhe dekh sakti hu. Mood ke hisaab se padhaungi.");
    if(faceTimer) clearInterval(faceTimer);
    faceTimer = setInterval(readFace, 1800);
  }catch(e){
    setSpeech("Camera blocked hai. Browser me camera allow karo.");
  }
}
async function readFace(){
  let video = document.getElementById("cam");
  if(!video || video.readyState < 2) return;
  try{
    let result = await faceapi
      .detectSingleFace(video, new faceapi.TinyFaceDetectorOptions())
      .withFaceExpressions();
    if(!result) return;
    let ex = result.expressions;
    let map = {happy:"happy", sad:"sad", angry:"angry",
               fearful:"confused", disgusted:"confused", surprised:"neutral"};
    let bestMood = "neutral", best = 0.45;
    for(let key in map){
      if(ex[key] > best){ best = ex[key]; bestMood = map[key]; }
    }
    mood = ex.neutral > 0.75 ? "neutral" : bestMood;
    document.getElementById("mood").textContent = "Face: " + mood;
  }catch(e){}
}

/* WHITEBOARD - TUM LIKHO */
let board = document.getElementById("board");
let ctx = board.getContext("2d");
let drawing = false;

function boardBg(){
  ctx.fillStyle = "#fff";
  ctx.fillRect(0,0,board.width,board.height);
  ctx.strokeStyle = "#e7e7ef"; ctx.lineWidth = 1;
  for(let y=64; y<board.height; y+=64){
    ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(board.width,y); ctx.stroke();
  }
}
boardBg();
function clearBoard(){ boardBg(); }
function pos(e){
  let r = board.getBoundingClientRect();
  let x = e.touches ? e.touches[0].clientX : e.clientX;
  let y = e.touches ? e.touches[0].clientY : e.clientY;
  return {x:(x-r.left)*board.width/r.width, y:(y-r.top)*board.height/r.height};
}
board.addEventListener("mousedown", function(e){
  drawing = true; let p = pos(e); ctx.beginPath(); ctx.moveTo(p.x,p.y);
});
board.addEventListener("mousemove", function(e){
  if(!drawing) return;
  let p = pos(e);
  ctx.strokeStyle = tool === "eraser" ? "#fff" : document.getElementById("penColor").value;
  ctx.lineWidth = tool === "eraser" ? 36 : 6;
  ctx.lineCap = "round"; ctx.lineJoin = "round";
  ctx.lineTo(p.x,p.y); ctx.stroke();
});
window.addEventListener("mouseup", function(){ drawing = false; });
board.addEventListener("touchstart", function(e){
  e.preventDefault(); drawing = true;
  let p = pos(e); ctx.beginPath(); ctx.moveTo(p.x,p.y);
}, {passive:false});
board.addEventListener("touchmove", function(e){
  e.preventDefault(); if(!drawing) return;
  let p = pos(e);
  ctx.strokeStyle = tool === "eraser" ? "#fff" : document.getElementById("penColor").value;
  ctx.lineWidth = tool === "eraser" ? 36 : 6;
  ctx.lineCap = "round"; ctx.lineTo(p.x,p.y); ctx.stroke();
}, {passive:false});
board.addEventListener("touchend", function(){ drawing = false; });

async function readBoard(){
  setSpeech("Board padh rahi hu...");
  try{
    let result = await Tesseract.recognize(board.toDataURL(), "eng");
    let text = (result.data.text || "").trim();
    if(text) sendDirect(text);
    else setSpeech("Board par bada-bada saaf likho, phir Read dabao.");
  }catch(e){ setSpeech("Board read nahi hua, type karke bhejo."); }
}

/* WHITEBOARD - LEARNI LIKHEGI, EK-EK LINE */
async function writeSteps(steps){
  walkTo("board");
  await new Promise(function(r){ setTimeout(r, 2500); });
  boardBg();
  ctx.fillStyle = "#111";
  ctx.font = "bold 32px Arial";
  ctx.fillText("LEARNI • " + mood.toUpperCase() + " MODE", 34, 50);
  ctx.font = "27px Arial";
  let y = 112;
  for(let step of steps.slice(0,6)){
    let words = step.split(" "), line = "";
    for(let word of words){
      if((line + word).length > 54){
        ctx.fillText(line, 34, y); y += 40; line = "";
        await new Promise(function(r){ setTimeout(r, 260); });
      }
      line += word + " ";
    }
    if(line){ ctx.fillText(line, 34, y); y += 54; }
    speak(step);
    await new Promise(function(r){ setTimeout(r, 1500); });
  }
  walkTo("left");
}

/* TEACH */
function addMsg(who, text){
  let d = document.createElement("div");
  d.className = "msg " + (who === "You" ? "user" : "ai");
  d.textContent = (who === "You" ? "You: " : "LEARNI: ") + text;
  document.getElementById("chat").appendChild(d);
}
async function sendDirect(q){
  addMsg("You", q);
  setSpeech("Soch rahi hu... real-life example dhoondh rahi hu.");
  try{
    let r = await fetch("/api/ask_real", {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({
        question:q,
        grade:document.getElementById("grade").value,
        language:document.getElementById("lang").value,
        mood:mood
      })
    });
    let j = await r.json();
    addMsg("LEARNI", j.text);
    writeSteps(j.steps || []);
  }catch(e){
    setSpeech("Connection error. Dobara try karo.");
  }
}
function sendMsg(){
  let input = document.getElementById("q");
  let q = input.value.trim();
  if(!q) return;
  input.value = "";
  sendDirect(q);
}
function micNow(){
  let SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if(!SR){ alert("Mic needs Chrome."); return; }
  let rec = new SR();
  rec.onresult = function(e){ sendDirect(e.results[0][0].transcript); };
  rec.start();
}
</script>
</body></html>'''

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
