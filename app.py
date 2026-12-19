# LEARNIVERSE UPDATED - HAANIYA TECH
# Real-human LEARNI + Whiteboard + Face Expression Teaching
# Render Environment: TAVILY_API_KEY + GROQ_API_KEY
# requirements.txt me sirf: flask

from flask import Flask, request, jsonify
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
LANGS = {"English": "en-US", "Hindi": "hi-IN", "Telugu": "te-IN", "Tamil": "ta-IN",
         "Korean": "ko-KR", "Japanese": "ja-JP", "Chinese": "zh-CN",
         "Spanish": "es-ES", "French": "fr-FR", "Arabic": "ar-SA"}

MOOD_TEACHING = {
    "happy": "Student is HAPPY. Teach fast, energetic, give one challenge question.",
    "sad": "Student is SAD. Be very gentle, easy words, slow, encourage first, teach less.",
    "tired": "Student is TIRED. Very short, very easy, one idea only, give rest break.",
    "confused": "Student is CONFUSED. Stop, go back, use a real-life example, one tiny step at a time, ask check question.",
    "angry": "Student is ANGRY. Stay calm, short sentences, do not push, give choice.",
    "surprised": "Student is SURPRISED. Use that curiosity, explain the wow part first.",
    "neutral": "Student is NEUTRAL. Teach normally, warm and clear."
}

def search_any_question(q):
    if TAVILY_KEY:
        try:
            data = _json.dumps({"api_key": TAVILY_KEY, "query": q,
                                "search_depth": "advanced", "max_results": 3,
                                "include_answer": True})
            req = urllib.request.Request(
                "https://api.tavily.com/search", data=data.encode("utf-8"),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=12) as r:
                d = _json.loads(r.read().decode("utf-8"))
                txt = (d.get("answer", "") or "") + " "
                for res in d.get("results", [])[:2]:
                    txt += (res.get("content", "") or "")[:600] + " "
                if len(txt.strip()) > 50:
                    return txt.strip(), "Tavily"
        except Exception as e:
            print("Tavily failed:", e)
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={"User-Agent": "LEARNIVERSE/2.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            d = _json.loads(r.read().decode("utf-8"))
            if d.get("extract"):
                return d.get("extract"), "【entity-Wikipedia¦canonical_name=Wikipedia】"
    except Exception:
        pass
    return None, "None"

def ask_real_brain(question, grade="Grade 10", language="English", mood="neutral"):
    facts, source = search_any_question(question)
    if not facts:
        facts = "No web facts. Teach from general knowledge."
    mood_rule = MOOD_TEACHING.get(mood, MOOD_TEACHING["neutral"])
    if not GROQ_KEY:
        return [f"WHAT IS {question}? (Grade: {grade})", facts[:1200],
                "REAL LIFE EXAMPLE: Think of this in your home and school.",
                "SUMMARY: " + facts[:400],
                "Add GROQ_API_KEY in Render for full smart teaching."], source
    try:
        prompt = (
            f"You are LEARNI, a real human girl teacher from LEARNIVERSE by HAANIYA TECH. "
            f"Student is {grade}, language {language}. "
            f"FACE EXPRESSION READ: student mood is {mood}. {mood_rule} "
            f"Question: {question}. Facts: {facts[:1500]}. "
            f"Teach in exactly 7 numbered steps: 1 Hook 2 What is it simple in {language} "
            f"3 Why it matters 4 Real life example 5 Step by step together "
            f"6 Now you try 7 Summary. Warm, human, like a real teacher standing at a whiteboard. "
            f"Write board lines short, so they can be written on a whiteboard."
        )
        data = _json.dumps({
            "model": "llama-3.1-8b-instant",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7, "max_tokens": 1200})
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=data.encode("utf-8"),
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + GROQ_KEY})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = _json.loads(r.read().decode("utf-8"))
            answer = d["choices"][0]["message"]["content"]
            steps = [s.strip() for s in answer.split("\n") if s.strip()][:12]
            return steps, "GROQ Brain + Tavily + Face Mood: " + mood
    except Exception as e:
        print("Groq failed:", e)
        return [f"WHAT IS {question}?", facts[:1200],
                "SUMMARY: " + facts[:400]], source

def solve_simple(q):
    qc = q.lower().replace(" ", "").replace("?", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([+\-*/x])(\d+(?:\.\d+)?)", qc)
    if m:
        a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
        if op == "+":
            ans = a + b
        elif op == "-":
            ans = a - b
        elif op in ("*", "x"):
            ans = a * b
        else:
            ans = a / b if b != 0 else 0
        s = str(int(ans)) if ans == int(ans) else str(round(ans, 2))
        return [f"{m.group(1)} {op} {m.group(3)} = {s}", f"Final = {s}"]
    return None

@app.route("/api/ask_real", methods=["POST", "OPTIONS"])
def api_ask_real():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    d = request.json or {}
    q = (d.get("question") or "").strip()
    grade = d.get("grade", "Grade 10")
    lang = d.get("language", "English")
    mood = (d.get("mood") or "neutral").lower()
    if not q:
        return jsonify({"text": "Ask me anything."}), 400
    simple = solve_simple(q)
    if simple:
        return jsonify({"steps": simple, "text": " ".join(simple),
                        "source": "Maths", "mood": mood})
    steps, source = ask_real_brain(q, grade, lang, mood)
    return jsonify({"steps": steps, "text": " ".join(steps), "source": source,
                    "language": lang, "lang_code": LANGS.get(lang, "en-US"),
                    "mood": mood})

@app.route("/api/ask", methods=["POST", "OPTIONS"])
def api_ask():
    return api_ask_real()

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "online": True,
                    "tavily": bool(TAVILY_KEY), "groq": bool(GROQ_KEY)})

@app.route("/", methods=["GET"])
def home():
    return APP_HTML

@app.route("/app", methods=["GET"])
def app_page():
    return APP_HTML

APP_HTML = r'''<!DOCTYPE html>
<html><head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LEARNIVERSE</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Arial;background:#0b0b18;color:#fff;min-height:100vh}
.top{padding:14px 18px;display:flex;justify-content:space-between;border-bottom:1px solid #ffffff22}
.wrap{display:grid;grid-template-columns:340px 1fr;gap:14px;padding:14px;max-width:1200px;margin:auto}
@media(max-width:820px){.wrap{grid-template-columns:1fr}}
.card{background:#1c1c32;border-radius:20px;padding:16px}
.btn{background:#7c5cff;color:#fff;border:0;padding:12px 18px;border-radius:999px;font-weight:800;cursor:pointer}
.btn2{background:#22c55e;color:#fff;border:0;padding:12px 18px;border-radius:999px;font-weight:800;cursor:pointer}
.small{background:#2a2a48;color:#fff;border:0;padding:9px 13px;border-radius:999px;cursor:pointer}
input,select{width:100%;padding:12px;border-radius:12px;border:1px solid #ffffff22;background:#0b0b18;color:#fff;margin:6px 0}
#board{background:#fff;border-radius:16px;width:100%;height:420px;touch-action:none;cursor:crosshair}
.tools{display:flex;gap:7px;flex-wrap:wrap;margin:10px 0;align-items:center}
.msg{padding:13px;border-radius:16px;margin:9px 0;line-height:1.6;white-space:pre-wrap}
.user{background:#7c5cff;margin-left:36px}
.ai{background:#242442}
#moodBox{font-weight:800;color:#fda4af}
video{width:100%;border-radius:16px;background:#000}
.teacher{text-align:center}
#mouth{transition:all .15s}
</style></head><body>

<div class="top"><b>🌍 LEARNIVERSE • HAANIYA TECH</b><span id="moodBox">Face: not started</span></div>

<div class="wrap">
  <div class="card teacher">
    <!-- REAL-HUMAN LOOK LEARNI -->
    <svg id="learni" viewBox="0 0 300 380" width="280">
      <ellipse cx="150" cy="360" rx="95" ry="16" fill="#000" opacity=".25"/>
      <path d="M70 380 Q75 285 150 275 Q225 285 230 380 Z" fill="#7c5cff"/>
      <path d="M125 282 L150 320 L175 282 L165 275 L150 292 L135 275 Z" fill="#fff"/>
      <rect x="132" y="225" width="36" height="58" rx="14" fill="#e8a982"/>
      <path d="M62 150 Q55 35 150 28 Q245 35 238 150 Q242 245 218 268 Q228 165 205 105 Q150 72 95 105 Q72 165 82 268 Q58 245 62 150Z" fill="#1a120c"/>
      <ellipse cx="150" cy="145" rx="72" ry="88" fill="#f2b98c"/>
      <path d="M78 128 Q82 52 150 48 Q218 52 222 128 Q205 78 150 76 Q95 78 78 128Z" fill="#1a120c"/>
      <ellipse cx="82" cy="150" rx="10" ry="16" fill="#f2b98c"/>
      <ellipse cx="218" cy="150" rx="10" ry="16" fill="#f2b98c"/>
      <path id="browL" d="M102 128 Q120 120 138 128" stroke="#2a1a10" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path id="browR" d="M162 128 Q180 120 198 128" stroke="#2a1a10" stroke-width="5" fill="none" stroke-linecap="round"/>
      <ellipse cx="120" cy="148" rx="15" ry="10" fill="#fff"/>
      <ellipse cx="180" cy="148" rx="15" ry="10" fill="#fff"/>
      <circle id="pupilL" cx="120" cy="148" r="6" fill="#2a1608"/>
      <circle id="pupilR" cx="180" cy="148" r="6" fill="#2a1608"/>
      <circle cx="122" cy="146" r="2" fill="#fff"/>
      <circle cx="182" cy="146" r="2" fill="#fff"/>
      <path id="lidL" d="M104 148 Q120 138 136 148" stroke="#2a1a10" stroke-width="3" fill="none"/>
      <path id="lidR" d="M164 148 Q180 138 196 148" stroke="#2a1a10" stroke-width="3" fill="none"/>
      <path d="M150 155 Q143 178 150 184 Q157 187 161 183" stroke="#c47f52" stroke-width="3" fill="none" stroke-linecap="round"/>
      <ellipse cx="104" cy="188" rx="14" ry="8" fill="#f49ac1" opacity=".55"/>
      <ellipse cx="196" cy="188" rx="14" ry="8" fill="#f49ac1" opacity=".55"/>
      <path id="mouth" d="M128 205 Q150 222 172 205 Q150 214 128 205Z" fill="#b83a5e"/>
      <circle cx="82" cy="172" r="5" fill="#fbbf24"/>
      <circle cx="218" cy="172" r="5" fill="#fbbf24"/>
    </svg>
    <h2 style="margin:4px">LEARNI</h2>
    <div id="teacherStatus" style="color:#aaa">I am here. Ask me anything.</div>
    <br>
    <video id="cam" autoplay muted playsinline></video>
    <div style="margin-top:10px;display:flex;gap:7px;justify-content:center;flex-wrap:wrap">
      <button class="btn2" onclick="startFace()">📹 Read My Face</button>
      <button class="small" onclick="stopFace()">Stop Camera</button>
    </div>
    <p style="font-size:12px;color:#aaa">Camera sirf tumhare phone me mood padhta hai. Photo kahin save nahi hoti.</p>
    <div style="display:flex;gap:6px;flex-wrap:wrap;justify-content:center">
      <button class="small" onclick="setMood('happy')">😊 Happy</button>
      <button class="small" onclick="setMood('sad')">😔 Sad</button>
      <button class="small" onclick="setMood('tired')">🥱 Tired</button>
      <button class="small" onclick="setMood('confused')">😕 Confused</button>
    </div>
  </div>

  <div>
    <div class="card">
      <b>🖊 WHITEBOARD — LEARNI likhegi, tum bhi likh sakti ho</b>
      <div class="tools">
        <input type="color" id="penColor" value="#111111" style="width:52px;padding:3px">
        <select id="penSize" style="width:105px">
          <option value="3">Thin</option>
          <option value="6" selected>Marker</option>
          <option value="12">Thick</option>
        </select>
        <button class="small" onclick="setTool('pen')">✏️ Pen</button>
        <button class="small" onclick="setTool('eraser')">🧽 Eraser</button>
        <button class="small" onclick="undoBoard()">↩ Undo</button>
        <button class="small" onclick="clearBoard()">🗑 Clear</button>
        <button class="btn2" onclick="readBoard()">👀 Read My Board</button>
      </div>
      <canvas id="board" width="1000" height="560"></canvas>
      <div id="boardText" style="font-size:13px;color:#a78bfa;margin-top:8px"></div>
    </div>

    <div class="card" style="margin-top:14px">
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px">
        <input id="name" placeholder="Your name">
        <select id="grade">
          <option>Grade 10</option><option>Grade 1</option><option>Grade 5</option>
          <option>Grade 8</option><option>Grade 9</option><option>Grade 11</option>
          <option>Grade 12</option><option>College</option><option>PHD</option>
        </select>
        <select id="lang">
          <option>English</option><option>Hindi</option><option>Telugu</option>
          <option>Tamil</option><option>Korean</option><option>Japanese</option>
          <option>Chinese</option><option>Spanish</option><option>French</option>
          <option>Arabic</option>
        </select>
      </div>
      <div id="chat">
        <div class="msg ai">Hello! I am LEARNI. Camera on karo, main tumhara face padh ke usi hisaab se padhaungi.</div>
      </div>
      <div style="display:flex;gap:8px">
        <button class="small" onclick="micNow()">🎤</button>
        <input id="q" placeholder="Ask LEARNI anything..." style="flex:1"
               onkeydown="if(event.key==='Enter')sendMsg()">
        <button class="btn" onclick="sendMsg()">Teach Me ➤</button>
      </div>
    </div>
  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/face-api.js@0.22.2/dist/face-api.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let currentMood = "neutral";
let lastSteps = [];
let talkingTimer = null;
let faceTimer = null;
let camStream = null;

/* ---------- LEARNI HUMAN ANIMATION ---------- */
setInterval(function(){
  let l = document.getElementById("lidL");
  let r = document.getElementById("lidR");
  l.setAttribute("d", "M104 150 Q120 152 136 150");
  r.setAttribute("d", "M164 150 Q180 152 196 150");
  setTimeout(function(){
    l.setAttribute("d", "M104 148 Q120 138 136 148");
    r.setAttribute("d", "M164 148 Q180 138 196 148");
  }, 140);
}, 3200);

document.addEventListener("mousemove", function(e){
  let dx = (e.clientX / window.innerWidth - 0.5) * 8;
  let dy = (e.clientY / window.innerHeight - 0.5) * 5;
  document.getElementById("pupilL").setAttribute("cx", 120 + dx);
  document.getElementById("pupilL").setAttribute("cy", 148 + dy);
  document.getElementById("pupilR").setAttribute("cx", 180 + dx);
  document.getElementById("pupilR").setAttribute("cy", 148 + dy);
});

function setTeacherFace(mood){
  let mouth = document.getElementById("mouth");
  let browL = document.getElementById("browL");
  let browR = document.getElementById("browR");
  if(mood === "happy"){
    mouth.setAttribute("d", "M124 202 Q150 230 176 202 Q150 216 124 202Z");
    browL.setAttribute("d", "M102 124 Q120 116 138 124");
    browR.setAttribute("d", "M162 124 Q180 116 198 124");
  } else if(mood === "sad" || mood === "tired"){
    mouth.setAttribute("d", "M130 214 Q150 202 170 214 Q150 208 130 214Z");
    browL.setAttribute("d", "M102 122 Q120 130 138 124");
    browR.setAttribute("d", "M162 124 Q180 130 198 122");
  } else if(mood === "confused"){
    mouth.setAttribute("d", "M132 208 Q150 204 168 210 Q150 214 132 208Z");
    browL.setAttribute("d", "M102 118 Q120 112 138 122");
    browR.setAttribute("d", "M162 128 Q180 124 198 128");
  } else {
    mouth.setAttribute("d", "M128 205 Q150 222 172 205 Q150 214 128 205Z");
    browL.setAttribute("d", "M102 128 Q120 120 138 128");
    browR.setAttribute("d", "M162 128 Q180 120 198 128");
  }
}

function startTalking(){
  stopTalking();
  let open = false;
  talkingTimer = setInterval(function(){
    open = !open;
    document.getElementById("mouth").setAttribute("d",
      open ? "M130 203 Q150 232 170 203 Q150 214 130 203Z"
           : "M128 205 Q150 218 172 205 Q150 212 128 205Z");
  }, 180);
}
function stopTalking(){
  if(talkingTimer) clearInterval(talkingTimer);
  setTeacherFace(currentMood);
}

/* ---------- MOOD ---------- */
function setMood(mood){
  currentMood = mood;
  document.getElementById("moodBox").textContent = "Face mood: " + mood;
  document.getElementById("teacherStatus").textContent =
    mood === "sad" ? "I can see you feel low. Easy and slow today." :
    mood === "tired" ? "You look tired. One small idea only." :
    mood === "confused" ? "You look confused. I will explain with an example." :
    mood === "happy" ? "You look happy. Fast teaching plus challenge." :
    "I am with you.";
  setTeacherFace(mood);
}

async function startFace(){
  try{
    document.getElementById("teacherStatus").textContent = "Loading face reading...";
    const MODEL_URL = "https://cdn.jsdelivr.net/gh/justadudewhohacks/face-api.js@master/weights";
    await faceapi.nets.tinyFaceDetector.loadFromUri(MODEL_URL);
    await faceapi.nets.faceExpressionNet.loadFromUri(MODEL_URL);
    camStream = await navigator.mediaDevices.getUserMedia({video:true, audio:false});
    document.getElementById("cam").srcObject = camStream;
    document.getElementById("teacherStatus").textContent = "I can see you now.";
    if(faceTimer) clearInterval(faceTimer);
    faceTimer = setInterval(readFace, 1800);
  }catch(e){
    document.getElementById("teacherStatus").textContent =
      "Camera blocked. Neeche mood button dabao, main waise hi padhaungi.";
  }
}

async function readFace(){
  let video = document.getElementById("cam");
  if(!video || video.readyState < 2) return;
  try{
    let result = await faceapi
      .detectSingleFace(video, new faceapi.TinyFaceDetectorOptions())
      .withFaceExpressions();
    if(!result){
      document.getElementById("moodBox").textContent = "Face: not visible";
      return;
    }
    let ex = result.expressions;
    let mood = "neutral";
    let best = 0.45;
    let map = {happy:"happy", sad:"sad", angry:"angry",
               fearful:"confused", surprised:"surprised", disgusted:"confused"};
    for(let key in map){
      if(ex[key] > best){
        best = ex[key];
        mood = map[key];
      }
    }
    if(ex.neutral > 0.75) mood = "neutral";
    setMood(mood);
  }catch(e){}
}

function stopFace(){
  if(faceTimer) clearInterval(faceTimer);
  if(camStream) camStream.getTracks().forEach(function(t){ t.stop(); });
  document.getElementById("moodBox").textContent = "Face: camera off";
}

/* ---------- WHITEBOARD ---------- */
let board = document.getElementById("board");
let ctx = board.getContext("2d");
let drawing = false;
let tool = "pen";
let history = [];

function boardBackground(){
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, board.width, board.height);
  ctx.strokeStyle = "#e5e7eb";
  ctx.lineWidth = 1;
  for(let y = 60; y < board.height; y += 60){
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(board.width, y); ctx.stroke();
  }
}
boardBackground();

function saveHistory(){
  history.push(board.toDataURL());
  if(history.length > 20) history.shift();
}
function boardPos(e){
  let rect = board.getBoundingClientRect();
  let clientX = e.touches ? e.touches[0].clientX : e.clientX;
  let clientY = e.touches ? e.touches[0].clientY : e.clientY;
  return {
    x: (clientX - rect.left) * board.width / rect.width,
    y: (clientY - rect.top) * board.height / rect.height
  };
}
board.addEventListener("mousedown", function(e){
  saveHistory(); drawing = true;
  let p = boardPos(e); ctx.beginPath(); ctx.moveTo(p.x, p.y);
});
board.addEventListener("mousemove", function(e){
  if(!drawing) return;
  let p = boardPos(e);
  ctx.strokeStyle = tool === "eraser" ? "#ffffff"
    : document.getElementById("penColor").value;
  ctx.lineWidth = tool === "eraser" ? 34
    : Number(document.getElementById("penSize").value);
  ctx.lineCap = "round"; ctx.lineJoin = "round";
  ctx.lineTo(p.x, p.y); ctx.stroke();
});
window.addEventListener("mouseup", function(){ drawing = false; });
board.addEventListener("touchstart", function(e){
  e.preventDefault(); saveHistory(); drawing = true;
  let p = boardPos(e); ctx.beginPath(); ctx.moveTo(p.x, p.y);
}, {passive:false});
board.addEventListener("touchmove", function(e){
  e.preventDefault();
  if(!drawing) return;
  let p = boardPos(e);
  ctx.strokeStyle = tool === "eraser" ? "#ffffff"
    : document.getElementById("penColor").value;
  ctx.lineWidth = tool === "eraser" ? 34
    : Number(document.getElementById("penSize").value);
  ctx.lineCap = "round";
  ctx.lineTo(p.x, p.y); ctx.stroke();
}, {passive:false});
board.addEventListener("touchend", function(){ drawing = false; });

function setTool(t){ tool = t; }
function clearBoard(){ saveHistory(); boardBackground(); }
function undoBoard(){
  if(!history.length) return;
  let img = new Image();
  img.onload = function(){ ctx.drawImage(img, 0, 0); };
  img.src = history.pop();
}

function writeOnBoard(steps){
  saveHistory();
  boardBackground();
  ctx.fillStyle = "#111111";
  ctx.font = "bold 30px Arial";
  ctx.fillText("LEARNI • " + currentMood.toUpperCase() + " MODE", 36, 48);
  ctx.font = "25px Arial";
  let y = 105;
  steps.slice(0, 7).forEach(function(step){
    let words = step.split(" ");
    let line = "";
    words.forEach(function(word){
      if((line + word).length > 58){
        ctx.fillText(line, 36, y); y += 38; line = "";
      }
      line += word + " ";
    });
    if(line){ ctx.fillText(line, 36, y); y += 48; }
  });
}

async function readBoard(){
  document.getElementById("boardText").textContent = "LEARNI board padh rahi hai...";
  try{
    let result = await Tesseract.recognize(board.toDataURL(), "eng");
    let text = (result.data.text || "").trim();
    if(!text){
      document.getElementById("boardText").textContent =
        "Board par saaf bada-bada likho, phir Read dabao.";
      return;
    }
    document.getElementById("boardText").textContent = "Tumne likha: " + text;
    sendDirect(text);
  }catch(e){
    document.getElementById("boardText").textContent = "Board read nahi hua. Type karke bhejo.";
  }
}

/* ---------- TEACHING ---------- */
function addMsg(who, txt){
  let d = document.createElement("div");
  d.className = "msg " + (who === "You" ? "user" : "ai");
  d.textContent = (who === "You" ? "You: " : "LEARNI: ") + txt;
  document.getElementById("chat").appendChild(d);
}

function langCode(){
  let map = {English:"en-US", Hindi:"hi-IN", Telugu:"te-IN", Tamil:"ta-IN",
             Korean:"ko-KR", Japanese:"ja-JP", Chinese:"zh-CN",
             Spanish:"es-ES", French:"fr-FR", Arabic:"ar-SA"};
  return map[document.getElementById("lang").value] || "en-US";
}

function speak(text){
  try{
    speechSynthesis.cancel();
    let u = new SpeechSynthesisUtterance(text);
    u.lang = langCode(); u.rate = currentMood === "tired" ? 0.82 : 0.95;
    u.onstart = startTalking;
    u.onend = stopTalking;
    speechSynthesis.speak(u);
  }catch(e){}
}

async function sendDirect(q){
  addMsg("You", q);
  let wait = document.createElement("div");
  wait.className = "msg ai";
  wait.textContent = "LEARNI tumhara face dekh ke soch rahi hai... mood: " + currentMood;
  document.getElementById("chat").appendChild(wait);
  try{
    let r = await fetch("/api/ask_real", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        question: q,
        grade: document.getElementById("grade").value,
        language: document.getElementById("lang").value,
        mood: currentMood
      })
    });
    let j = await r.json();
    wait.remove();
    lastSteps = j.steps || [];
    addMsg("LEARNI", j.text);
    writeOnBoard(lastSteps);
    speak(j.text);
  }catch(e){
    wait.remove();
    addMsg("LEARNI", "Connection error. Try again.");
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
  rec.lang = langCode();
  rec.onresult = function(e){ sendDirect(e.results[0][0].transcript); };
  rec.start();
}
</script>
</body></html>'''

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
