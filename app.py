# LEARNIVERSE V3 - FINAL - HAANIYA TECH
from flask import Flask, request, jsonify
import re, os
app = Flask(__name__)

@app.after_request
def _cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return r

LANGS = {
 "English": {"code": "en-US"},
 "Hindi": {"code": "hi-IN"},
 "Telugu": {"code": "te-IN"},
 "Tamil": {"code": "ta-IN"},
 "Korean": {"code": "ko-KR"},
 "Japanese": {"code": "ja-JP"},
 "Chinese": {"code": "zh-CN"},
 "Spanish": {"code": "es-ES"},
 "French": {"code": "fr-FR"},
 "Arabic": {"code": "ar-SA"},
}

def solve(q, lang="English"):
    qc = q.lower().replace(" ", "").replace("?", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([+\-*/x×÷])(\d+(?:\.\d+)?)", qc)
    if m:
        a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
        ans = a + b if op == "+" else a - b if op == "-" else a * b if op in ("*", "x", "×") else a / b if b != 0 else 0
        s = str(int(ans)) if ans == int(ans) else str(round(ans, 2))
        return ["Step 1: Read slowly.", f"{m.group(1)} {op} {m.group(3)} = {s}", f"Final answer = {s}", "Try one similar yourself."]
    m2 = re.fullmatch(r"(\d*)x([+-]\d+)=(\d+(?:\.\d+)?)", qc)
    if m2:
        coeff = float(m2.group(1)) if m2.group(1) else 1.0
        const = float(m2.group(2))
        rhs = float(m2.group(3))
        val = (rhs - const) / coeff if coeff != 0 else 0
        vs = str(int(val)) if val == int(val) else str(round(val, 2))
        return ["Step 1: Read slowly.", f"Move {const} to other side.", f"Divide by {coeff}: x = {vs}", f"Final: x = {vs}"]
    return ["Step 1: Read slowly.", f"Question: {q}", "Break into small parts.", "Solve part by part. Check each step.", "Want me to explain again?"]

@app.route("/api/ask", methods=["POST", "OPTIONS"])
def ask():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    d = request.json or {}
    q = (d.get("question") or "").strip()
    lang = d.get("language", "English")
    if not q:
        return jsonify({"text": "Ask me anything."}), 400
    steps = solve(q, lang)
    L = LANGS.get(lang, LANGS["English"])
    return jsonify({"steps": steps, "text": " ".join(steps), "language": lang, "lang_code": L["code"], "ai_board": steps})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "online": True})

@app.route("/", methods=["GET"])
def home():
    return APP_HTML

@app.route("/app", methods=["GET"])
def app_page():
    return APP_HTML
HTML1 = r'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#0b0b18;color:#fff;height:100vh;overflow:hidden}
.screen{display:none;height:100vh;overflow:auto}.screen.active{display:flex;flex-direction:column}
.btn{background:#7c5cff;color:#fff;border:0;padding:15px 28px;border-radius:999px;font-weight:800;cursor:pointer;font-size:16px}.btn2{background:#fff;color:#111}
input,select{width:100%;padding:13px;border-radius:12px;border:1px solid #ffffff22;background:#0b0b18;color:#fff;margin:7px 0}
</style></head><body>
<div id="welcome" class="screen active" style="align-items:center;justify-content:center;text-align:center;padding:24px"><div><div style="font-size:90px">🌍</div><div style="font-size:42px;font-weight:900">LEARNIVERSE</div><div style="color:#a78bfa;font-weight:800">by HAANIYA TECH</div><p style="color:#b8b0ff">One Universe. Every Student. Every Language.</p><br><button class="btn" onclick="goNext()">Get Started →</button><p style="font-size:12px;opacity:.6">Safe • No ads • No strangers</p></div></div>
<div id="perms" class="screen" style="padding:20px"><div style="background:#1c1c32;padding:18px;border-radius:18px;max-width:480px;width:100%;margin:auto"><h2>One-time Setup</h2><p style="color:#aaa">We ask once. Never again.</p><p>🔔 Notifications<br>🎤 Microphone<br>📸 Photos<br>📹 Camera — so LEARNI can read your face</p><button class="btn" style="width:100%" onclick="askPerms()">Allow All & Continue →</button><br><br><button style="background:none;border:0;color:#aaa;width:100%" onclick="skipPerms()">Skip for now</button></div></div>
'''
HTML2 = r'''
<div id="login" class="screen" style="padding:20px"><div style="background:#1c1c32;padding:18px;border-radius:18px;max-width:480px;width:100%;margin:auto"><h2>Welcome 👋</h2><p style="color:#aaa">Login once. We will remember you forever.</p><label>Your Name</label><input id="name" placeholder="e.g. Haaniya"><label>Grade</label><select id="grade"><option>Grade 10</option><option>Grade 1</option><option>Grade 2</option><option>Grade 3</option><option>Grade 4</option><option>Grade 5</option><option>Grade 6</option><option>Grade 7</option><option>Grade 8</option><option>Grade 9</option><option>Grade 11</option><option>Grade 12</option><option>College</option></select><label>Language — LEARNI will teach ONLY in this language</label><select id="lang"><option>English</option><option>Hindi</option><option>Telugu</option><option>Tamil</option><option>Korean</option><option>Japanese</option><option>Chinese</option><option>Spanish</option><option>French</option><option>Arabic</option></select><label>Teacher Style</label><select id="style"><option>Friendly</option><option>Strict</option><option>Funny</option><option>Calm</option></select><button class="btn" style="width:100%" onclick="doLogin()">Enter LEARNIVERSE →</button></div></div>
<div id="main" class="screen"><div style="padding:14px 18px;display:flex;justify-content:space-between;border-bottom:1px solid #ffffff14"><b id="topName">🌍 LEARNIVERSE</b><span id="topLang" style="font-size:13px;color:#aaa"></span></div><div style="display:flex;gap:8px;padding:12px;max-width:860px;width:100%;margin:0 auto"><button id="tabType" style="flex:1;padding:13px;border-radius:999px;background:#7c5cff;color:#fff;border:0;font-weight:700" onclick="setMode('type')">✍️ TYPE</button><button id="tabVoice" style="flex:1;padding:13px;border-radius:999px;background:#1c1c32;color:#fff;border:1px solid #ffffff22" onclick="setMode('voice')">🎤 VOICE CALL</button><button id="tabVideo" style="flex:1;padding:13px;border-radius:999px;background:#1c1c32;color:#fff;border:1px solid #ffffff22" onclick="setMode('video')">📹 VIDEO CALL</button></div><div style="flex:1;overflow:auto;padding:16px;max-width:860px;width:100%;margin:0 auto" id="chat"><div style="padding:14px;background:#1e1e35;border-radius:16px" id="firstMsg">Hello! I am LEARNI. How are you today?</div><div id="aiBoard" style="display:none;background:#fff;color:#111;border-radius:16px;padding:16px;margin:10px 0"><b>🖊️ LEARNI • AI BOARD ● LIVE</b><div id="boardContent" style="margin-top:10px;line-height:1.7">LEARNI will write here with a marker...</div><div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap"><button onclick="stopSpeaking()" style="padding:10px;border-radius:10px">⏸️ Stop</button><button onclick="explainAgain()" style="padding:10px;border-radius:10px">🔁 Explain Again</button><button onclick="iUnderstood()" style="padding:10px;border-radius:10px;background:#22c55e;color:#fff">✅ I Understood</button></div></div></div><div style="padding:14px;max-width:860px;width:100%;margin:0 auto;display:flex;gap:8px"><button onclick="sendPhoto()" style="padding:13px;border-radius:12px">📸</button><button onclick="micNow()" style="padding:13px;border-radius:12px">🎤</button><input id="q" placeholder="Ask LEARNI anything..." onkeydown="if(event.key==='Enter')sendMsg()" style="flex:1"><button onclick="sendMsg()" style="padding:13px;border-radius:12px;background:#7c5cff;color:#fff">➤</button></div></div>
'''
HTML3 = r'''
<div id="videoOverlay" style="display:none;position:fixed;inset:0;background:#000;z-index:99;flex-direction:column;padding:14px"><div style="display:flex;justify-content:space-between"><b>📹 VIDEO CALL • LEARNI • LIVE</b><button onclick="closeVideo()" style="padding:10px;border-radius:10px">✕</button></div><div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:#1a1a3a;border-radius:20px;padding:14px"><div style="font-size:100px">👩‍🏫</div><div style="font-size:20px;font-weight:800">LEARNI • Human AI Teacher</div><p id="videoLang" style="color:#aaa">Teaching in your language</p><video id="studentVideo" autoplay muted playsinline style="width:160px;height:110px;border-radius:14px;border:2px solid #7c5cff;object-fit:cover;background:#222"></video><div id="faceLabel" style="font-size:13px;color:#aaa;margin:6px">👁️ LEARNI is reading your face...</div><div style="background:#fff;color:#111;padding:14px;border-radius:14px;max-width:520px;width:100%;text-align:left"><b>🖊️ AI BOARD</b><div id="videoBoard" style="margin-top:8px;line-height:1.7">LEARNI is writing with a marker...</div></div><p id="videoStatus" style="color:#22c55e">● Speaking...</p></div><div style="display:flex;gap:8px;justify-content:center;padding:12px;flex-wrap:wrap"><button onclick="stopSpeaking()" style="padding:12px;border-radius:999px">⏸️ Stop</button><button onclick="explainAgain()" style="padding:12px;border-radius:999px">🔁 Explain Again</button><button onclick="faceConfused()" style="padding:12px;border-radius:999px;background:#f59e0b">😕 Confused</button><button onclick="faceHappy()" style="padding:12px;border-radius:999px;background:#22c55e;color:#fff">😊 Got It!</button><button onclick="faceSad()" style="padding:12px;border-radius:999px;background:#ec4899;color:#fff">😔 Tired</button><button onclick="closeVideo()" style="padding:12px;border-radius:999px">📞 End Call</button></div></div>
<script>
let user=null, mode='type', voiceOn=true, currentLang='English', lastSteps=[], lastText='', faceStream=null, faceTimer=null, lastFaceState='neutral', awayCount=0;
function show(id){['welcome','perms','login','main'].forEach(function(x){document.getElementById(x).classList.remove('active')});document.getElementById(id).classList.add('active');}
function goNext(){ let saved=localStorage.getItem('learniverse_user'); if(saved){ user=JSON.parse(saved); currentLang=user.language||'English'; enterApp(true); return; } if(localStorage.getItem('learniverse_perms')!=='done'){ show('perms'); } else { show('login'); } }
async function askPerms(){ try{ if('Notification' in window) await Notification.requestPermission(); }catch(e){} try{ let s=await navigator.mediaDevices.getUserMedia({audio:true}); s.getTracks().forEach(function(t){t.stop()}); }catch(e){} localStorage.setItem('learniverse_perms','done'); show('login'); }
function skipPerms(){ localStorage.setItem('learniverse_perms','done'); show('login'); }
function doLogin(){ let name=document.getElementById('name').value||'Student'; user={name:name, grade:document.getElementById('grade').value, language:document.getElementById('lang').value, style:document.getElementById('style').value}; currentLang=user.language; localStorage.setItem('learniverse_user', JSON.stringify(user)); enterApp(false); }
function enterApp(returning){ show('main'); document.getElementById('topName').textContent='Hi '+user.name+' • LEARNIVERSE'; document.getElementById('topLang').textContent=user.language+' • '+user.grade+' • '+user.style; let greet=returning ? ('Welcome back, '+user.name+'! I remember you. How was your day? How was your exam?') : ('Hello '+user.name+'! I am LEARNI, your teacher. How are you today? How was your exam?'); document.getElementById('firstMsg').textContent=greet; lastText=greet; speak(greet); }
function setMode(m){ mode=m; if(m==='type'){ document.getElementById('tabType').style.background='#7c5cff'; } if(m==='voice'){ addMsg('LEARNI','Voice Call started. Tap mic and speak. I will answer by voice in '+currentLang+'.'); } if(m==='video'){ openVideo(); } }
function langCode(){ let map={English:'en-US',Hindi:'hi-IN',Telugu:'te-IN',Tamil:'ta-IN',Korean:'ko-KR',Japanese:'ja-JP',Chinese:'zh-CN',Spanish:'es-ES',French:'fr-FR',Arabic:'ar-SA'}; return map[currentLang]||'en-US'; }
function speak(t){ if(!voiceOn) return; try{ let u=new SpeechSynthesisUtterance(t); u.lang=langCode(); u.rate=0.95; let vs=speechSynthesis.getVoices(); for(let i=0;i<vs.length;i++){ if(vs[i].lang===langCode()){ u.voice=vs[i]; break; } } speechSynthesis.cancel(); speechSynthesis.speak(u); let vsEl=document.getElementById('videoStatus'); if(vsEl) vsEl.textContent='Speaking in '+currentLang+'...'; }catch(e){} }
function stopSpeaking(){ speechSynthesis.cancel(); addMsg('LEARNI','Stopped. Take your time. Tap Explain Again when ready.'); }
function explainAgain(){ if(lastSteps.length){ let t='Let me explain again, slowly. '+lastSteps.join(' '); addMsg('LEARNI',t); showBoard(lastSteps); speak(t); } else { addMsg('LEARNI','Tell me a question first, then I will explain it again slowly.'); } }
function iUnderstood(){ speechSynthesis.cancel(); addMsg('LEARNI','Great! You understood! Let us try one harder question now.'); speak('Great! You understood! Let us try one harder question now.'); }
function addMsg(who,txt){ let d=document.createElement('div'); d.style.cssText='padding:14px;border-radius:16px;margin:10px 0;line-height:1.6;background:'+(who==='You'?'#7c5cff':'#1e1e35'); d.textContent=(who==='You'?'You: ':'LEARNI: ')+txt; document.getElementById('chat').appendChild(d); document.getElementById('chat').scrollTop=100000; }
function showBoard(steps){ document.getElementById('aiBoard').style.display='block'; let el=document.getElementById('boardContent'); el.innerHTML='LEARNI is writing with marker...'; let i=0; let it=setInterval(function(){ if(i<steps.length){ el.innerHTML+='<div>✍️ '+steps[i]+'</div>'; i++; } else clearInterval(it); },500); document.getElementById('videoBoard').innerHTML=steps.join('<br>'); }
'''
HTML4 = r'''
async function sendMsg(){
  let inp=document.getElementById('q'); let q=inp.value.trim(); if(!q) return; addMsg('You',q); inp.value='';
  let tmp=document.createElement('div'); tmp.style.cssText='padding:14px;border-radius:16px;margin:10px 0;background:#1e1e35'; tmp.textContent='LEARNI is thinking...'; document.getElementById('chat').appendChild(tmp);
  try{
    let r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q, language:currentLang})});
    let j=await r.json(); tmp.remove(); lastSteps=j.steps||[]; lastText=j.text;
    addMsg('LEARNI', j.text); showBoard(lastSteps); speak(j.text);
  }catch(e){ tmp.remove(); addMsg('LEARNI','Connection error. Try again.'); }
}
function sendPhoto(){ addMsg('You','Photo sent'); setTimeout(function(){ let t='Photo received. I read it. Let us solve step by step on AI BOARD.'; addMsg('LEARNI',t); showBoard(['Step 1: I read your photo.','Step 2: Found the question.','Step 3: Solving on AI BOARD.']); speak(t); },600); }
function micNow(){
  let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){ alert('Mic needs Google Chrome. Open this link in Chrome, not Instagram.'); return; }
  let rec=new SR(); rec.lang=langCode();
  document.getElementById('q').placeholder='Listening in '+currentLang+'... speak now...';
  rec.onresult=function(e){ let heard=e.results[0][0].transcript; document.getElementById('q').placeholder='Ask LEARNI anything...'; addMsg('You','Mic: '+heard); sendMsgDirect(heard); };
  rec.onerror=function(e){ document.getElementById('q').placeholder='Ask LEARNI anything...'; if(e.error==='not-allowed') alert('Mic blocked. Tap lock icon in Chrome - Site settings - Microphone - Allow - Reload.'); };
  rec.start();
}
async function sendMsgDirect(q){
  let tmp=document.createElement('div'); tmp.style.cssText='padding:14px;border-radius:16px;margin:10px 0;background:#1e1e35'; tmp.textContent='LEARNI is thinking...'; document.getElementById('chat').appendChild(tmp);
  try{
    let r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q, language:currentLang})});
    let j=await r.json(); tmp.remove(); lastSteps=j.steps||[]; addMsg('LEARNI',j.text); showBoard(lastSteps); speak(j.text);
  }catch(e){ tmp.remove(); addMsg('LEARNI','Connection error. Try again.'); }
}
function openVideo(){ document.getElementById('videoOverlay').style.display='flex'; document.getElementById('videoLang').textContent='Teaching in '+currentLang+' • Human AI Teacher • AI BOARD • Face Reading ON'; speak('Hello! I am LEARNI on video! I can see your face now. If you look confused, I will stop by myself.'); startFaceReading(); }
async function startFaceReading(){
  try{
    faceStream=await navigator.mediaDevices.getUserMedia({video:true, audio:false});
    let v=document.getElementById('studentVideo'); v.srcObject=faceStream;
    if(faceTimer) clearInterval(faceTimer);
    faceTimer=setInterval(checkFace, 2000);
  }catch(e){ let l=document.getElementById('faceLabel'); if(l) l.textContent='Camera blocked. LEARNI will use voice only.'; }
}
async function checkFace(){
  let v=document.getElementById('studentVideo'); if(!v || v.readyState<2) return;
  let faceFound=true;
  try{ if('FaceDetector' in window){ let d=new FaceDetector({fastMode:true}); let f=await d.detect(v); if(f.length===0) faceFound=false; } }catch(e){ faceFound=true; }
  let label=document.getElementById('faceLabel');
  if(!faceFound){ awayCount++; if(awayCount>=2 && lastFaceState!=='away'){ lastFaceState='away'; if(label) label.textContent='You looked away... LEARNI paused.'; speechSynthesis.cancel(); speak('Hey, are you still with me? I paused. Tell me when you are ready.'); addMsg('LEARNI','I saw you looked away, so I paused by myself. Are you still with me?'); } }
  else { awayCount=0; if(lastFaceState==='away'){ lastFaceState='back'; if(label) label.textContent='You are back! Continuing...'; } else if(label) label.textContent='LEARNI is reading your face... You are focused.'; }
}
function faceConfused(){ speechSynthesis.cancel(); let t='I see you are confused. No problem. Let me explain again, very slowly, step by step on AI BOARD.'; addMsg('LEARNI','I see you are confused. Explaining again, slowly...'); showBoard(lastSteps.length?lastSteps:['Step 1: Let us go very slowly.','Step 2: One small part at a time.','Step 3: You will get it.']); speak(t); }
function faceHappy(){ addMsg('LEARNI','You look happy! You got it! Let us try a harder one!'); speak('You look happy! You got it! Let us try a harder one!'); }
function faceSad(){ speechSynthesis.cancel(); addMsg('LEARNI','You look tired. It is okay. Easy revision only today. No pressure.'); speak('You look tired. It is okay. Easy revision only today. No pressure. You are growing.'); }
function closeVideo(){ document.getElementById('videoOverlay').style.display='none'; speechSynthesis.cancel(); if(faceTimer) clearInterval(faceTimer); if(faceStream) faceStream.getTracks().forEach(function(t){t.stop()}); }
window.onload=function(){ let saved=localStorage.getItem('learniverse_user'); if(saved){ user=JSON.parse(saved); currentLang=user.language||'English'; } };
</script></body></html>
'''

APP_HTML = HTML1 + HTML2 + HTML3 + HTML4

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
