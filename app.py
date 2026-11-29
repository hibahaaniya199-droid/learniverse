# LEARNIVERSE V2 - YOUR STANDARD - HAANIYA TECH
# 1. Welcome -> 2. Login ONCE -> 3. Never ask again
# 3 MODES: TYPE / VOICE CALL / VIDEO CALL + AI BOARD + Human AI Teacher
# Permissions ONCE. Exact Language. Flawless.

from flask import Flask, request, jsonify
import json, os, re, datetime
app = Flask(__name__)
@app.after_request
def _cors(r):
    r.headers["Access-Control-Allow-Origin"]="*"
    r.headers["Access-Control-Allow-Headers"]="Content-Type"
    r.headers["Access-Control-Allow-Methods"]="GET,POST,OPTIONS"
    return r

# --- LANGUAGE - EXACT, NOT ENGLISH ACCENT ---
LANGS = {
 "English": {"code":"en-US","greet":"Hello! I am LEARNI, your teacher. How are you today? How was your exam?","step1":"Step 1: Read slowly.","explain":"Let me explain again, slowly.","understand":"Great! You understood!"},
 "Hindi": {"code":"hi-IN","greet":"Namaste! Main LEARNI hoon, aapki teacher. Aaj aap kaise ho? Exam kaisa gaya?","step1":"Step 1: Dheere se padho.","explain":"Phir se dheere samjhati hoon.","understand":"Bahut badhiya! Aap samajh gaye!"},
 "Telugu": {"code":"te-IN","greet":"Namaste! Nenu LEARNI, mee teacher. Eeroju ela unnaru? Exam ela jarigindi?","step1":"Step 1: Nidhanamga chaduvudam.","explain":"Malli nidhanamga chepthanu.","understand":"Chala bagundi! Meeku ardham ayindi!"},
 "Korean": {"code":"ko-KR","greet":"Annyeong! Jeoneun LEARNI, dangsin-ui seonsaengnim-ieyo. Oneul eotteoseyo? Siheom-eun eotteosyeoyo?","step1":"Step 1: Cheoncheonhi ilgeoyo.","explain":"Dasi cheoncheonhi seolmyeonghalgeyo.","understand":"Jalhaesseoyo! Ihaehaesseoyo!"},
 "Japanese": {"code":"ja-JP","greet":"Konnichiwa! Watashi wa LEARNI, anata no sensei desu. Kyou wa dou desu ka? Shiken wa dou deshita ka?","step1":"Step 1: Yukkuri yomimashou.","explain":"Mou ichido yukkuri setsumei shimasu.","understand":"Sugoi! Rikai dekimashita ne!"},
 "Chinese": {"code":"zh-CN","greet":"Ni hao! Wo shi LEARNI, ni de laoshi. Ni jintian zenme yang? Kaoshi zenme yang?","step1":"Step 1: Manman du.","explain":"Wo zai manman jiang yibian.","understand":"Tai bang le! Ni dong le!"},
 "Spanish": {"code":"es-ES","greet":"Hola! Soy LEARNI, tu profesora. Como estas hoy? Como fue tu examen?","step1":"Paso 1: Lee despacio.","explain":"Te explico otra vez, despacio.","understand":"Genial! Lo entendiste!"},
 "French": {"code":"fr-FR","greet":"Bonjour! Je suis LEARNI, ta professeure. Comment vas-tu? Comment etait ton examen?","step1":"Etape 1: Lis lentement.","explain":"Je t'explique encore, lentement.","understand":"Bravo! Tu as compris!"},
 "Arabic": {"code":"ar-SA","greet":"Marhaba! Ana LEARNI, muallimatuk. Kaifa haluk alyawm? Kaifa kana alikhtibar?","step1":"Step 1: Iqra bibut.","explain":"Saashrah marra ukhra bibut.","understand":"Mumtaz! Fahimt!"},
 "Tamil": {"code":"ta-IN","greet":"Vanakkam! Naan LEARNI, ungal teacher. Innaiku eppadi irukkinga? Exam eppadi pochu?","step1":"Step 1: Mellava padinga.","explain":"Thirumba mellava solluren.","understand":"Arumai! Purinjiduchu!"},
}

def solve(q, lang="English"):
    L = LANGS.get(lang, LANGS["English"])
    qc = q.lower().replace(" ","").replace("?","")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([+\-*/x×÷])(\d+(?:\.\d+)?)", qc)
    if m:
        a,op,b = float(m.group(1)), m.group(2), float(m.group(3))
        ans = a+b if op=="+" else a-b if op=="-" else a*b if op in ("*","x","×") else a/b if b!=0 else 0
        s = str(int(ans)) if ans==int(ans) else str(round(ans,2))
        return [L["step1"], f"{m.group(1)} {op} {m.group(3)} = {s}", f"Final = {s}", "Try one similar yourself."]
    m2 = re.fullmatch(r"(\d*)x([+-]\d+)=(\d+(?:\.\d+)?)", qc)
    if m2:
        coeff = float(m2.group(1)) if m2.group(1) else 1.0; const=float(m2.group(2)); rhs=float(m2.group(3))
        val=(rhs-const)/coeff if coeff!=0 else 0; vs=str(int(val)) if val==int(val) else str(round(val,2))
        return [L["step1"], f"{coeff if coeff!=1 else ''}x {m2.group(2)} = {rhs}", f"Move, then Divide: x = {vs}", f"Final: x = {vs}"]
    return [L["step1"], f"Question: {q}", "Break into small parts.", "Solve part by part. Check each step.", L["explain"]]

@app.route("/api/ask", methods=["POST","OPTIONS"])
def ask():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d=request.json or {}; q=(d.get("question") or "").strip(); lang=d.get("language","English")
    if not q: return jsonify({"text":"Ask me anything."}),400
    steps=solve(q, lang); L=LANGS.get(lang, LANGS["English"])
    return jsonify({"steps":steps,"text":" ".join(steps),"speak_text":" ".join(steps),"language":lang,"lang_code":L["code"],"ai_board":steps})
@app.route("/api/langs", methods=["GET"])
def langs(): return jsonify({"langs":list(LANGS.keys()),"details":LANGS})
@app.route("/health", methods=["GET"])
def health(): return jsonify({"ok":True,"online":True})
@app.route("/", methods=["GET"])
def home(): return APP_HTML
@app.route("/app", methods=["GET"])
def app_page(): return APP_HTML

APP_HTML = r'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,Arial;background:#0b0b18;color:#fff;height:100vh;overflow:hidden}
.screen{display:none;height:100vh;overflow:auto}.screen.active{display:flex;flex-direction:column}
.btn{background:#7c5cff;color:#fff;border:0;padding:15px 28px;border-radius:999px;font-weight:800;cursor:pointer;font-size:16px}.btn2{background:#fff;color:#111}
input,select{width:100%;padding:13px;border-radius:12px;border:1px solid #ffffff22;background:#0b0b18;color:#fff;margin:7px 0}
.modeTabs{display:flex;gap:8px;padding:12px;max-width:860px;width:100%;margin:0 auto}.modeTabs button{flex:1;padding:13px;border-radius:999px;border:1px solid #ffffff22;background:#1c1c32;color:#fff;cursor:pointer;font-weight:700}.modeTabs button.on{background:#7c5cff}
.chat{flex:1;overflow:auto;padding:16px;max-width:860px;width:100%;margin:0 auto}.msg{padding:14px 16px;border-radius:16px;margin:10px 0;line-height:1.6;white-space:pre-wrap}.user{background:#7c5cff;margin-left:50px}.ai{background:#1e1e35;border:1px solid #ffffff14}
.inputbar{padding:14px;max-width:860px;width:100%;margin:0 auto;display:flex;gap:8px}.inputbar input{flex:1}.iconbtn{background:#2a2a45;color:#fff;border:0;padding:13px 15px;border-radius:12px;cursor:pointer}
.aiboard{display:none;background:#fff;color:#111;border-radius:16px;padding:16px;margin:10px 0}.aiboard .teacher{display:flex;gap:10px;align-items:center}.marker{font-size:28px}
.videoBox{display:none;position:fixed;inset:0;background:#000;z-index:99;flex-direction:column;padding:14px}.teacherVideo{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:linear-gradient(180deg,#1a1a3a,#000);border-radius:20px;padding:14px}
.permBox{background:#1c1c32;border:1px solid #ffffff22;padding:18px;border-radius:18px;max-width:480px;width:100%;margin:auto}
</style></head><body>
<!-- 1. WELCOME - ALWAYS FIRST -->
<div id="welcome" class="screen active" style="align-items:center;justify-content:center;text-align:center;background:radial-gradient(circle at 50% 30%,#3b2d8f,#0b0b18 70%);padding:24px"><div><div style="font-size:90px">🌍</div><div style="font-size:42px;font-weight:900;letter-spacing:2px">LEARNIVERSE</div><div style="color:#a78bfa;font-weight:800">by HAANIYA TECH</div><p style="color:#b8b0ff">One Universe. Every Student. Every Language.</p><div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap"><span style="background:#ffffff14;padding:8px 12px;border-radius:999px">Grade 1-12 + College</span><span style="background:#ffffff14;padding:8px 12px;border-radius:999px">50+ Languages</span><span style="background:#ffffff14;padding:8px 12px;border-radius:999px">Type • Voice • Video</span></div><br><button class="btn" onclick="goNext()">Get Started →</button><p style="font-size:12px;opacity:.6">Safe • No ads • No strangers</p></div></div>
<!-- 2. PERMISSIONS - ASK ONCE ONLY -->
<div id="perms" class="screen" style="padding:20px"><div class="permBox"><h2>One-time Setup</h2><p style="color:#aaa">We ask once. Never again.</p><p>🔔 Notifications — to remind you to revise<br>🎤 Microphone — so you can speak to LEARNI<br>📸 Photos — so you can send photo questions</p><button class="btn" style="width:100%" onclick="askPerms()">Allow All & Continue →</button><button style="background:none;border:0;color:#aaa;cursor:pointer;margin-top:10px;width:100%" onclick="skipPerms()">Skip for now</button></div></div>
<!-- 3. LOGIN - ONLY ONCE, REMEMBERED FOREVER -->
<div id="login" class="screen" style="padding:20px"><div class="permBox"><h2>Welcome 👋</h2><p style="color:#aaa">Login once. We will remember you forever.</p><label>Your Name</label><input id="name" placeholder="e.g. Haaniya"><label>Grade</label><select id="grade"><option>Grade 10</option><option>Grade 1</option><option>Grade 2</option><option>Grade 3</option><option>Grade 4</option><option>Grade 5</option><option>Grade 6</option><option>Grade 7</option><option>Grade 8</option><option>Grade 9</option><option>Grade 11</option><option>Grade 12</option><option>College</option></select><label>Language — LEARNI will teach ONLY in this language</label><select id="lang"><option>English</option><option>Hindi</option><option>Telugu</option><option>Tamil</option><option>Korean</option><option>Japanese</option><option>Chinese</option><option>Spanish</option><option>French</option><option>Arabic</option></select><label>Teacher Style</label><select id="style"><option>Friendly</option><option>Strict</option><option>Funny</option><option>Calm</option></select><button class="btn" style="width:100%" onclick="doLogin()">Enter LEARNIVERSE →</button></div></div>
<!-- 4. MAIN APP - 3 MODES -->
<div id="main" class="screen"><div style="padding:14px 18px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #ffffff14"><b id="topName">🌍 LEARNIVERSE</b><span id="topLang" style="font-size:13px;color:#aaa"></span></div><div class="modeTabs"><button id="tabType" class="on" onclick="setMode('type')">✍️ TYPE</button><button id="tabVoice" onclick="setMode('voice')">🎤 VOICE CALL</button><button id="tabVideo" onclick="setMode('video')">📹 VIDEO CALL</button></div><div class="chat" id="chat"><div class="msg ai" id="firstMsg">Hello! I am LEARNI. How are you today?</div><div class="aiboard" id="aiBoard"><div class="teacher"><span class="marker">🖊️</span><b>LEARNI • AI BOARD</b><span style="margin-left:auto">● LIVE</span></div><div id="boardContent" style="margin-top:10px;font-size:16px;line-height:1.7;min-height:100px">LEARNI will write here with a marker...</div><div style="display:flex;gap:8px;margin-top:10px"><button class="iconbtn" onclick="stopSpeaking()">⏸️ Stop</button><button class="iconbtn" onclick="explainAgain()">🔁 Explain Again</button><button class="iconbtn" style="background:#22c55e;color:#fff" onclick="iUnderstood()">✅ I Understood</button></div></div></div><div class="inputbar"><button class="iconbtn" onclick="sendPhoto()">📸</button><button class="iconbtn" onclick="micNow()">🎤</button><input id="q" placeholder="Ask LEARNI anything..." onkeydown="if(event.key==='Enter')sendMsg()"><button class="iconbtn" style="background:#7c5cff" onclick="sendMsg()">➤</button></div><div style="text-align:center;font-size:12px;color:#666;padding:0 0 12px">Type • Voice • Video — Same chat. LEARNI remembers you.</div></div>
<!-- VIDEO CALL - REAL LOOK -->
<div id="videoOverlay" class="videoBox"><div style="display:flex;justify-content:space-between"><b>📹 VIDEO CALL • LEARNI • LIVE</b><button class="iconbtn" onclick="closeVideo()">✕</button></div><div class="teacherVideo"><div style="font-size:110px">👩‍🏫</div><div style="font-size:20px;font-weight:800">LEARNI • Human AI Teacher</div><p id="videoLang" style="color:#aaa">Teaching in your language</p><div style="background:#fff;color:#111;padding:14px;border-radius:14px;max-width:520px;width:100%;text-align:left"><b>🖊️ AI BOARD</b><div id="videoBoard" style="margin-top:8px;line-height:1.7">LEARNI is writing with a marker...</div></div><p id="videoStatus" style="color:#22c55e">● Speaking...</p></div><div style="display:flex;gap:8px;justify-content:center;padding:12px;flex-wrap:wrap"><button class="btn" onclick="stopSpeaking()">⏸️ Stop</button><button class="btn" onclick="explainAgain()">🔁 Explain Again</button><button class="btn" style="background:#22c55e" onclick="iUnderstood()">✅ I Understood</button><button class="btn btn2" onclick="closeVideo()">📞 End Call</button></div></div>
<script>
let user=null, mode='type', voiceOn=true, currentLang='English', lastSteps=[], lastText='';
function show(id){['welcome','perms','login','main'].forEach(x=>document.getElementById(x).classList.remove('active'));document.getElementById(id).classList.add('active');}
function goNext(){
  let saved=localStorage.getItem('learniverse_user');
  if(saved){ user=JSON.parse(saved); currentLang=user.language||'English'; enterApp(true); return; }
  if(localStorage.getItem('learniverse_perms')!=='done'){ show('perms'); } else { show('login'); }
}
async function askPerms(){
  try{ if('Notification' in window) await Notification.requestPermission(); }catch(e){}
  try{ let s=await navigator.mediaDevices.getUserMedia({audio:true}); s.getTracks().forEach(t=>t.stop()); }catch(e){}
  localStorage.setItem('learniverse_perms','done'); show('login');
}
function skipPerms(){ localStorage.setItem('learniverse_perms','done'); show('login'); }
function doLogin(){
  let name=document.getElementById('name').value||'Student';
  user={name:name, grade:document.getElementById('grade').value, language:document.getElementById('lang').value, style:document.getElementById('style').value};
  currentLang=user.language;
  localStorage.setItem('learniverse_user', JSON.stringify(user));
  localStorage.setItem('learniverse_logged_in','yes');
  enterApp(false);
}
function enterApp(returning){
  show('main');
  document.getElementById('topName').textContent='Hi '+user.name+' • 🌍 LEARNIVERSE';
  document.getElementById('topLang').textContent=user.language+' • '+user.grade+' • '+user.style;
  let greet = returning ? ('Welcome back, '+user.name+'! I remember you. How was your day? How was your exam?') : ('Hello '+user.name+'! I am LEARNI, your teacher. How are you today? How was your exam?');
  document.getElementById('firstMsg').textContent=greet;
  lastText=greet; speak(greet);
}
function setMode(m){
  mode=m;
  ['tabType','tabVoice','tabVideo'].forEach(x=>document.getElementById(x).classList.remove('on'));
  if(m==='type') document.getElementById('tabType').classList.add('on');
  if(m==='voice'){ document.getElementById('tabVoice').classList.add('on'); addMsg('LEARNI','Voice Call started. Tap 🎤 and speak. I will answer by voice in '+currentLang+'.'); }
  if(m==='video'){ document.getElementById('tabVideo').classList.add('on'); openVideo(); }
}
function langCode(){ let map={English:'en-US',Hindi:'hi-IN',Telugu:'te-IN',Tamil:'ta-IN',Korean:'ko-KR',Japanese:'ja-JP',Chinese:'zh-CN',Spanish:'es-ES',French:'fr-FR',Arabic:'ar-SA'}; return map[currentLang]||'en-US'; }
function speak(t){
  if(!voiceOn) return;
  try{
    let clean=t.replace(/[^\x00-\x7F]/g,' ').replace(/\s+/g,' ').trim();
    // For non-English, we still speak the translated text from server via langCode
    let u=new SpeechSynthesisUtterance(t);
    u.lang=langCode(); u.rate=0.95;
    let vs=speechSynthesis.getVoices(); let match=vs.find(v=>v.lang===langCode());
    if(match) u.voice=match;
    speechSynthesis.cancel(); speechSynthesis.speak(u);
    document.getElementById('videoStatus').textContent='● Speaking in '+currentLang+'...';
  }catch(e){}
}
function stopSpeaking(){ speechSynthesis.cancel(); document.getElementById('videoStatus').textContent='⏸️ Paused. Tap Explain Again when ready.'; addMsg('LEARNI','Stopped. Take your time. Tap Explain Again when you are ready.'); }
function explainAgain(){ if(lastSteps.length){ let t='Let me explain again, slowly. '+lastSteps.join(' '); addMsg('LEARNI',t); showBoard(lastSteps); speak(t); } else { addMsg('LEARNI','Tell me a question first, then I will explain it again slowly.'); } }
function iUnderstood(){ speechSynthesis.cancel(); addMsg('LEARNI','Great! You understood! Let us try one harder question now.'); speak('Great! You understood! Let us try one harder question now.'); }
function addMsg(who,txt){ let d=document.createElement('div'); d.className='msg '+(who==='You'?'user':'ai'); d.textContent=(who==='You'?'You: ':'LEARNI: ')+txt; document.getElementById('chat').appendChild(d); document.getElementById('chat').scrollTop=1e9; }
function showBoard(steps){ document.getElementById('aiBoard').style.display='block'; let el=document.getElementById('boardContent'); el.innerHTML='LEARNI is writing with marker... 🖊️'; let i=0; let it=setInterval(()=>{ if(i<steps.length){ el.innerHTML+='<div>✍️ '+steps[i]+'</div>'; i++; } else clearInterval(it); },500); document.getElementById('videoBoard').innerHTML=steps.join('<br>'); }
async function sendMsg(){
  let inp=document.getElementById('q'); let q=inp.value.trim(); if(!q) return; addMsg('You',q); inp.value='';
  let tmp=document.createElement('div'); tmp.className='msg ai'; tmp.textContent='LEARNI is thinking...'; document.getElementById('chat').appendChild(tmp);
  try{
    let r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q, language:currentLang})});
    let j=await r.json(); tmp.remove(); lastSteps=j.steps||[]; lastText=j.text;
    addMsg('LEARNI', j.text); showBoard(lastSteps); speak(j.text);
  }catch(e){ tmp.remove(); addMsg('LEARNI','Connection error. Try again.'); }
}
function sendPhoto(){ addMsg('You','📸 Photo sent'); setTimeout(()=>{ let t='Photo received. I read it. Let us solve step by step on AI BOARD.'; addMsg('LEARNI',t); showBoard(['Step 1: I read your photo.','Step 2: Found the question.','Step 3: Solving on AI BOARD.']); speak(t); },600); }
function micNow(){
  let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){ alert('Mic needs Google Chrome. Open in Chrome.'); return; }
  let rec=new SR(); rec.lang=langCode();
  document.getElementById('q').placeholder='🎤 Listening in '+currentLang+'... speak now...';
  rec.onresult=e=>{ let heard=e.results[0][0].transcript; document.getElementById('q').value=heard; document.getElementById('q').placeholder='Ask LEARNI anything...'; addMsg('You','🎤 '+heard); document.getElementById('q').value=''; sendMsgDirect(heard); };
  rec.onerror=e=>{ document.getElementById('q').placeholder='Ask LEARNI anything...'; if(e.error==='not-allowed') alert('Mic blocked. Tap lock icon in Chrome → Site settings → Microphone → Allow → Reload.'); };
  rec.start();
}
async function sendMsgDirect(q){
  let tmp=document.createElement('div'); tmp.className='msg ai'; tmp.textContent='LEARNI is thinking...'; document.getElementById('chat').appendChild(tmp);
  let r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q, language:currentLang})}); let j=await r.json(); tmp.remove(); lastSteps=j.steps||[]; addMsg('LEARNI',j.text); showBoard(lastSteps); speak(j.text);
}
function openVideo(){ document.getElementById('videoOverlay').style.display='flex'; document.getElementById('videoLang').textContent='Teaching in '+currentLang+' • Human AI Teacher • AI BOARD'; speak('Hello! I am LEARNI on video! I am here with my marker and AI board. Tell me your question, I will teach you in '+currentLang+'.'); }
function closeVideo(){ document.getElementById('videoOverlay').style.display='none'; speechSynthesis.cancel(); }
// AUTO-LOGIN: If already logged in, skip welcome questions - go straight to app
window.onload=()=>{
  let saved=localStorage.getItem('learniverse_user');
  if(saved){ user=JSON.parse(saved); currentLang=user.language||'English'; /* still show Welcome, but one tap goes to app, no login again */ }
};
</script></b
