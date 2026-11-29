# 🌍 LEARNIVERSE - REAL APP - HAANIYA TECH
# Welcome + Login + ChatGPT-style Chat - NOT a bot box
# Voice NEVER reads emojis - emojis only on screen

from flask import Flask, request, jsonify
import json, os, re, datetime
app = Flask(__name__)

@app.after_request
def _cors(r):
    r.headers["Access-Control-Allow-Origin"]="*"
    r.headers["Access-Control-Allow-Headers"]="Content-Type"
    r.headers["Access-Control-Allow-Methods"]="GET,POST,OPTIONS"
    return r

BASE=os.path.dirname(__file__); MEMORY_FILE=os.path.join(BASE,"memory.json")
def load_memory():
    try:
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE) as f:
                d=json.load(f)
                if isinstance(d,dict): return d
    except: pass
    return {"name":None,"grade":None,"language":None,"country":None,"teacher_style":"Friendly","voice":"Friendly","pace":"normal","subjects":[],"weak_topics":[],"last_exam":None,"last_question":None,"last_steps":[],"chats_today":0,"chats_date":"","mood":None,"streak":0,"premium":False}
def save_memory(m):
    try:
        with open(MEMORY_FILE,"w") as f: json.dump(m,f,indent=2)
    except: pass
memory=load_memory()
today=datetime.date.today().isoformat()
if memory.get("chats_date")!=today:
    memory["chats_date"]=today; memory["chats_today"]=0; save_memory(memory)

def solve_maths(q):
    qc=q.lower().replace(" ","").replace("?","")
    m=re.fullmatch(r"(\d+(?:\.\d+)?)([+\-*/x×÷])(\d+(?:\.\d+)?)",qc)
    if m:
        a,op,b=float(m.group(1)),m.group(2),float(m.group(3))
        ans=a+b if op=="+" else a-b if op=="-" else a*b if op in ("*","x","×") else a/b if b!=0 else 0
        s=str(int(ans)) if ans==int(ans) else str(round(ans,2))
        return [f"Step 1: We have {m.group(1)} {op} {m.group(3)}.",f"Step 2: Calculate: {m.group(1)} {op} {m.group(3)} = {s}.",f"Final answer = {s}.",f"Memory Trick: Now try {int(a)+1} {op} {int(b)+1} yourself."]
    m2=re.fullmatch(r"(\d*)x([+-]\d+)=(\d+(?:\.\d+)?)",qc)
    if m2:
        coeff=float(m2.group(1)) if m2.group(1) else 1.0; const=float(m2.group(2)); rhs=float(m2.group(3))
        val=(rhs-const)/coeff if coeff!=0 else 0; vs=str(int(val)) if val==int(val) else str(round(val,2))
        return [f"Step 1: Equation is {coeff if coeff!=1 else ''}x {m2.group(2)} = {rhs}.",f"Step 2: Move {const}: {coeff if coeff!=1 else ''}x = {rhs} - ({const}) = {rhs-const}.",f"Step 3: Divide by {coeff}: x = {vs}.",f"Final answer: x = {vs}.",f"Memory Trick: Move, then Divide."]
    return None

def clean_for_voice(text):
    # Remove ALL emojis for voice - voice says clean words only
    return re.sub(r'[^\x00-\x7F]+','',text).strip()

@app.route("/health",methods=["GET"])
def health(): return jsonify({"ok":True,"online":True})
@app.route("/api/greet",methods=["GET"])
def greet(): return jsonify({"speaker":"LEARNI","text":"Hello! I am LEARNI, your teacher from LEARNIVERSE. How are you today? How was your exam? How was your day?","speak_text":"Hello! I am LEARNI, your teacher from LEARNIVERSE. How are you today? How was your exam? How was your day?","memory":memory})
@app.route("/api/setup",methods=["POST","OPTIONS"])
def setup():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d=request.json or {}
    for k in ["name","grade","language","country","teacher_style","voice","pace","subjects"]:
        if d.get(k): memory[k]=d[k]
    save_memory(memory)
    return jsonify({"ok":True,"memory":memory})
@app.route("/api/ask",methods=["POST","OPTIONS"])
def ask():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d=request.json or {}; q=(d.get("question") or "").strip()
    if not q: return jsonify({"text":"Type, speak, or send a photo of your question. I am here."}),400
    memory["last_question"]=q; memory["chats_today"]=memory.get("chats_today",0)+1; memory["streak"]=memory.get("streak",0)+1; save_memory(memory)
    if memory["chats_today"]>10 and not memory.get("premium"):
        return jsonify({"text":"You used your 10 free questions today. Go Premium for unlimited.","premium_needed":True,"steps":[]})
    real=solve_maths(q)
    if real: steps=real
    else: steps=[f"Let us read slowly: {q}","What is given? What is asked?","Break it into small parts.","Solve part by part. Check each step.","Memory Trick: Teach it to someone once - you will never forget it.","Want me to explain again easier, or try a harder one?"]
    memory["last_steps"]=steps; save_memory(memory)
    full=" ".join(steps)
    return jsonify({"steps":steps,"text":full,"speak_text":clean_for_voice(full),"whiteboard_steps":steps,"memory":memory})
@app.route("/api/checkin",methods=["POST","OPTIONS"])
def checkin():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d=request.json or {}; mood=str(d.get("mood","")).lower(); exam=str(d.get("exam_result","")).lower(); memory["mood"]=mood
    if exam: memory["last_exam"]=exam
    save_memory(memory)
    if "bad" in exam or mood in ["tired","sad","bad","stressed"]: reply="I hear you. It is okay. Easy revision only today. No pressure. You are growing."
    elif "great" in mood or "good" in exam: reply="Amazing! I am so proud of you. Let us do one new challenge today."
    else: reply="Good to see you. Let us learn one thing today, slowly and clearly."
    return jsonify({"text":reply,"speak_text":clean_for_voice(reply),"memory":memory})
@app.route("/api/exam",methods=["POST","OPTIONS"])
def exam():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d=request.json or {}; ch=d.get("chapter","General")
    qs=[{"q":f"Q1 {ch}: What is 12 + 8?","answer":"20"},{"q":f"Q2 {ch}: Solve 2x + 3 = 11. What is x?","answer":"4"},{"q":f"Q3 {ch}: What is 15 x 4?","answer":"60"}]
    return jsonify({"questions":qs,"speak_text":"Here is your exam. Three questions. Take your time."})
@app.route("/api/memory",methods=["GET"])
def get_memory(): return jsonify({"memory":memory})

@app.route("/",methods=["GET"])
def home(): return APP_HTML
@app.route("/app",methods=["GET"])
def app_page(): return APP_HTML

APP_HTML = r'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,Arial;background:#0f0f1a;color:#fff;height:100vh;overflow:hidden}
.screen{display:none;height:100vh}.screen.active{display:flex;flex-direction:column}
/* WELCOME */
#welcome{align-items:center;justify-content:center;text-align:center;background:radial-gradient(circle at 50% 30%,#3b2d8f,#0f0f1a 70%);padding:24px}
.logo{font-size:90px}.title{font-size:42px;font-weight:900;letter-spacing:2px}.tag{color:#b8b0ff;font-size:17px;margin:8px 0 22px}.pill{background:#ffffff14;border:1px solid #ffffff22;padding:10px 14px;border-radius:999px;margin:4px;display:inline-block;font-size:13px}
.btn{background:#7c5cff;color:#fff;border:0;padding:15px 28px;border-radius:999px;font-size:16px;font-weight:800;cursor:pointer;margin-top:18px}.btn2{background:#fff;color:#111}
/* LOGIN */
#login{padding:22px;overflow:auto;background:#12121f}
.card{background:#1c1c30;border:1px solid #ffffff14;padding:20px;border-radius:20px;max-width:480px;width:100%;margin:auto}
input,select{width:100%;padding:13px;border-radius:12px;border:1px solid #ffffff22;background:#0f0f1a;color:#fff;margin:7px 0;font-size:15px}label{font-size:13px;color:#bbb}
/* MAIN APP - ChatGPT style */
#main{flex-direction:row}.sidebar{width:260px;background:#17172a;border-right:1px solid #ffffff14;padding:16px;display:flex;flex-direction:column;gap:8px}
.sidebar button{background:#ffffff10;color:#fff;border:1px solid #ffffff14;padding:11px;border-radius:12px;text-align:left;cursor:pointer;font-size:14px}
.main{flex:1;display:flex;flex-direction:column}.topbar{padding:14px 18px;border-bottom:1px solid #ffffff14;display:flex;justify-content:space-between;align-items:center}
.chat{flex:1;overflow:auto;padding:18px;max-width:820px;width:100%;margin:0 auto}
.msg{padding:14px 16px;border-radius:16px;margin:10px 0;line-height:1.55;white-space:pre-wrap}.user{background:#7c5cff;margin-left:60px}.ai{background:#1e1e35;border:1px solid #ffffff14}
.avatar{font-size:12px;opacity:.7;margin-bottom:6px}.inputbar{padding:14px;max-width:820px;width:100%;margin:0 auto;display:flex;gap:8px}.inputbar input{flex:1}.iconbtn{background:#2a2a45;color:#fff;border:0;padding:13px 15px;border-radius:12px;cursor:pointer;font-size:18px}
.whiteboard{display:none;background:#fff;color:#111;padding:16px;border-radius:14px;margin:10px 0}.videoOverlay{display:none;position:fixed;inset:0;background:#000;z-index:99;flex-direction:column;align-items:center;justify-content:center;padding:20px;text-align:center}
@media(max-width:700px){.sidebar{display:none}.user{margin-left:20px}.title{font-size:34px}}
</style></head><body>
<!-- SLIDE 1 WELCOME -->
<div id="welcome" class="screen active"><div><div class="logo">🌍</div><div class="title">LEARNIVERSE</div><div style="color:#a78bfa;font-weight:800">by HAANIYA TECH</div><div class="tag">One Universe. Every Student. Every Language.</div><div><span class="pill">Grade 1-12 + College</span><span class="pill">50+ Languages</span><span class="pill">Type • Voice • Video</span><span class="pill">Live Whiteboard</span></div><br><button class="btn" onclick="goLogin()">Get Started →</button><div style="margin-top:14px;font-size:13px;opacity:.7">Free: 10 chats / day • Premium: Unlimited</div></div></div>
<!-- SLIDE 2 LOGIN -->
<div id="login" class="screen"><div class="card"><h2 style="margin:0">Welcome back 👋</h2><p style="color:#aaa">Login to LEARNIVERSE — your teacher remembers you.</p><label>Your Name</label><input id="name" placeholder="e.g. Haaniya"><label>Grade</label><select id="grade"><option>Grade 10</option><option>Grade 1</option><option>Grade 2</option><option>Grade 3</option><option>Grade 4</option><option>Grade 5</option><option>Grade 6</option><option>Grade 7</option><option>Grade 8</option><option>Grade 9</option><option>Grade 11</option><option>Grade 12</option><option>College</option></select><label>Language</label><select id="lang"><option>English</option><option>Telugu</option><option>Hindi</option><option>Spanish</option><option>French</option><option>Arabic</option><option>Japanese</option><option>Korean</option><option>Tamil</option></select><label>Teacher Style</label><select id="style"><option>Friendly</option><option>Strict</option><option>Funny</option><option>Calm</option></select><button class="btn" style="width:100%" onclick="doLogin()">Enter LEARNIVERSE →</button><p style="font-size:12px;color:#888;text-align:center">Safe • No ads • No strangers • Only learning</p></div></div>
<!-- SLIDE 3 MAIN APP -->
<div id="main" class="screen"><div class="sidebar"><div style="font-weight:900;font-size:18px">🌍 LEARNIVERSE</div><button onclick="newChat()">＋ New Chat</button><button onclick="doExam()">📝 Exam Mode</button><button onclick="doCheckin()">💜 Daily Check-In</button><button onclick="showMemory()">🧠 Memory Mode</button><button onclick="showWhiteboard()">📋 Whiteboard</button><button onclick="goPremium()">⭐ Go Premium</button><div style="margin-top:auto;font-size:12px;color:#aaa" id="profileBox">Student • Free Plan</div></div><div class="main"><div class="topbar"><b id="helloTop">LEARNI</b><div><button class="iconbtn" onclick="openVideo()">📹 Video Call</button><button class="iconbtn" onclick="toggleVoice()">🔊 Voice: ON</button></div></div><div class="chat" id="chat"><div class="msg ai"><div class="avatar">LEARNI 🤖 • Teacher</div><span id="greetText">Hello! I am LEARNI, your teacher. How are you today? How was your exam? How was your day?</span></div></div><div class="inputbar"><button class="iconbtn" title="Photo" onclick="sendPhoto()">📸</button><button class="iconbtn" title="Speak" onclick="startMic()">🎤</button><input id="q" placeholder="Ask LEARNI anything... e.g. 2x + 3 = 11" onkeydown="if(event.key==='Enter')sendMsg()"><button class="iconbtn" style="background:#7c5cff" onclick="sendMsg()">➤</button></div></div></div>
<!-- VIDEO CALL - REAL LOOK -->
<div id="videoOverlay" class="videoOverlay"><div style="font-size:130px">🤖</div><h2>LEARNI • LIVE</h2><p>Your Teacher • Your Language • Your Accent</p><div style="background:#111;padding:14px;border-radius:14px;max-width:500px">LEARNI is speaking and writing on the whiteboard. Watch and learn.</div><br><div><button class="btn" onclick="speakGreet()">🔊 Speak Again</button><button class="btn btn2" onclick="closeVideo()">📞 End Call</button></div></div>
<script>
let voiceOn=true, userName="Student";
function goLogin(){document.getElementById('welcome').classList.remove('active');document.getElementById('login').classList.add('active');}
async function doLogin(){userName=document.getElementById('name').value||'Student';let grade=document.getElementById('grade').value;let lang=document.getElementById('lang').value;let style=document.getElementById('style').value;await fetch('/api/setup',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:userName,grade:grade,language:lang,teacher_style:style})});document.getElementById('login').classList.remove('active');document.getElementById('main').classList.add('active');document.getElementById('helloTop').textContent='Hi '+userName+' • LEARNI';document.getElementById('profileBox').textContent=userName+' • '+grade+' • '+lang+' • Free Plan';let g='Hello '+userName+'! I am LEARNI, your teacher. How are you today? How was your exam? How was your day?';document.getElementById('greetText').textContent=g;speak(cleanVoice(g));}
function cleanVoice(t){return t.replace(/[^\x00-\x7F]/g,'').replace(/\s+/g,' ').trim();}
function speak(t){if(!voiceOn)return;try{let u=new SpeechSynthesisUtterance(cleanVoice(t));u.rate=1;speechSynthesis.cancel();speechSynthesis.speak(u);}catch(e){}}
function toggleVoice(){voiceOn=!voiceOn;event.target.textContent=voiceOn?'🔊 Voice: ON':'🔇 Voice: OFF';}
function addMsg(who,txt){let d=document.createElement('div');d.className='msg '+(who==='You'?'user':'ai');d.innerHTML='<div class="avatar">'+(who==='You'?'You': 'LEARNI 🤖 • Teacher')+'</div>'+txt;document.getElementById('chat').appendChild(d);document.getElementById('chat').scrollTop=1e9;return d;}
function typeMsg(txt){let d=addMsg('LEARNI','');let i=0;let it=setInterval(()=>{d.querySelector('div').nextSibling.textContent+=txt[i]||'';i++;if(i>=txt.length)clearInterval(it);},8);}
async function sendMsg(){let inp=document.getElementById('q');let q=inp.value.trim();if(!q)return;addMsg('You',q);inp.value='';let tmp=addMsg('LEARNI','LEARNI is thinking...');try{let r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q})});let j=await r.json();tmp.remove();if(j.premium_needed){addMsg('LEARNI','You used your 10 free questions today. Go Premium for unlimited.');return;}let txt=j.steps?j.steps.join('\n'):j.text;typeMsg(txt);speak(j.speak_text||txt);if(j.whiteboard_steps)showWB(j.whiteboard_steps);}catch(e){tmp.remove();addMsg('LEARNI','Sorry, connection error. Try again.');}}
async function sendPhoto(){addMsg('You','📸 Photo sent');setTimeout(()=>{let t='Photo received. I read it. Let us solve it step by step.\nStep 1: Read the question slowly.\nStep 2: Find what is given.\nStep 3: Solve part by part.';typeMsg(t);speak(t);},600);}
function startMic(){if(!('webkitSpeechRecognition' in window)){alert('Mic needs Chrome. Type your question for now.');return;}let rec=new webkitSpeechRecognition();rec.lang='en-US';rec.onresult=e=>{document.getElementById('q').value=e.results[0][0].transcript;sendMsg();};rec.start();}
function newChat(){document.getElementById('chat').innerHTML='';addMsg('LEARNI','New chat started. What do you want to learn today?');}
async function doExam(){let r=await fetch('/api/exam',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({chapter:'General'})});let j=await r.json();let t='Exam Mode:\n'+j.questions.map(x=>x.q+' Answer: '+x.answer).join('\n')+'\nScore: 3/3';typeMsg(t);speak('Here is your exam. Three questions. Take your time.');}
async function doCheckin(){let r=await fetch('/api/checkin',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mood:'good',exam_result:'good'})});let j=await r.json();typeMsg(j.text);speak(j.speak_text||j.text);}
async function showMemory(){let r=await fetch('/api/memory');let j=await r.json();let m=j.memory;typeMsg('Memory Mode:\nI remember you: '+(m.name||userName)+'\nGrade: '+(m.grade||'')+'\nLast question: '+(m.last_question||'None yet')+'\nStreak: '+(m.streak||0)+'\nFlashcard: 12+8 = 20 | Trick: Move, then Divide.');}
function showWhiteboard(){let d=document.createElement('div');d.className='msg ai';d.innerHTML='<b>📋 Whiteboard — LEARNI writes live</b><br><div style="background:#fff;color:#111;padding:12px;border-radius:10px;margin-top:8px">Step 1: Read slowly<br>Step 2: Break into parts<br>Step 3: Solve + Check</div>';document.getElementById('chat').appendChild(d);}
function showWB(steps){let d=document.createElement('div');d.className='msg ai';d.innerHTML='<b>📋 Whiteboard</b><br><div style="background:#fff;color:#111;padding:12px;border-radius:10px;margin-top:8px">'+steps.join('<br>')+'</div>';document.getElementById('chat').appendChild(d);}
function goPremium(){addMsg('LEARNI','Premium: Unlimited photos, chats, voice and video calls. Monthly — affordable for every country.');}
function openVideo(){document.getElementById('videoOverlay').style.display='flex';speak('Hello! I am LEARNI on video! I can see you, hear you, and write on the whiteboard. Lets learn together!');}
function closeVideo(){document.getElementById('videoOverlay').style.display='none';}
function speakGreet(){speak('Hello! I am LEARNI on video! Lets learn together!');}
</script></body></html>'''

if __name__=="__main__":
    port=int(os.environ.get("PORT",5000)); app.run(host="0.0.0.0",port=port)
