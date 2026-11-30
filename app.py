# LEARNIVERSE - WHOLE CODE - FINAL FRESH - HAANIYA TECH
# CODE FIRST, THEN FRESH DEPLOY
# Keys come from Render Environment: TAVILY_API_KEY + GROQ_API_KEY
from flask import Flask, request, jsonify
import re, os, urllib.request, urllib.parse, json as _json
app = Flask(__name__)

@app.after_request
def _cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return r

# --- KEYS FROM RENDER ENVIRONMENT (Fresh Deploy) ---
TAVILY_KEY = os.environ.get("TAVILY_API_KEY", "")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
LANGS = {"English":"en-US","Hindi":"hi-IN","Telugu":"te-IN","Tamil":"ta-IN","Korean":"ko-KR","Japanese":"ja-JP","Chinese":"zh-CN","Spanish":"es-ES","French":"fr-FR","Arabic":"ar-SA"}

def search_any_question(q):
    if TAVILY_KEY:
        try:
            data = _json.dumps({"api_key": TAVILY_KEY, "query": q, "search_depth": "advanced", "max_results": 3, "include_answer": True})
            req = urllib.request.Request("https://api.tavily.com/search", data=data.encode("utf-8"), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=12) as r:
                d = _json.loads(r.read().decode("utf-8"))
                ans = d.get("answer", "") or ""
                txt = ans + " "
                for res in d.get("results", [])[:2]:
                    txt += (res.get("content", "") or "")[:600] + " "
                if len(txt.strip()) > 50:
                    return txt.strip(), "Tavily"
        except Exception as e:
            print("Tavily failed:", e)
    try:
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={"User-Agent": "LEARNIVERSE/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            d = _json.loads(r.read().decode("utf-8"))
            if d.get("extract"): return d.get("extract"), "【entity-Wikipedia¦canonical_name=Wikipedia】"
    except Exception: pass
    return None, "None"

def ask_real_brain(question, grade="Grade 10", language="English"):
    facts, source = search_any_question(question)
    if not facts: facts = "No web facts. Teach from general knowledge."
    if not GROQ_KEY:
        return [f"WHAT IS {question}? (Grade: {grade})", facts[:1200], "REAL LIFE EXAMPLE: Think of this in your home, school, daily life.", "SUMMARY: " + facts[:400], "Add GROQ_API_KEY in Render for full smart teaching."], source + " (No Groq yet)"
    try:
        prompt = f"You are LEARNI, best teacher from LEARNIVERSE by HAANIYA TECH. Student is {grade}, language {language}. Question: {question}. Facts: {facts[:1500]}. Teach in 7 steps: 1 Hook 2 What is it simple in {language} 3 Why it matters 4 Real life example 5 Step by step together 6 Now you try 7 Summary. Warm, human, girl teacher. Use emojis. Real teaching."
        data = _json.dumps({"model": "llama-3.1-8b-instant", "messages": [{"role": "user", "content": prompt}], "temperature": 0.7, "max_tokens": 1200})
        req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=data.encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": "Bearer " + GROQ_KEY})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = _json.loads(r.read().decode("utf-8"))
            answer = d["choices"][0]["message"]["content"]
            steps = [s.strip() for s in answer.split("\n") if s.strip()][:12]
            return steps, "GROQ Brain + Tavily"
    except Exception as e:
        print("Groq failed:", e)
        return [f"WHAT IS {question}?", facts[:1200], "REAL LIFE EXAMPLE: Think in daily life.", "SUMMARY: " + facts[:400]], source

def solve_simple(q):
    qc = q.lower().replace(" ", "").replace("?", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([+\-*/x×÷])(\d+(?:\.\d+)?)", qc)
    if m:
        a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
        ans = a+b if op=="+" else a-b if op=="-" else a*b if op in ("*","x","×") else a/b if b!=0 else 0
        s = str(int(ans)) if ans==int(ans) else str(round(ans,2))
        return [f"{m.group(1)} {op} {m.group(3)} = {s}", f"Final = {s}"]
    return None

@app.route("/api/ask_real", methods=["POST","OPTIONS"])
def api_ask_real():
    if request.method=="OPTIONS": return jsonify({"ok":True})
    d = request.json or {}
    q = (d.get("question") or "").strip()
    grade = d.get("grade","Grade 10"); lang = d.get("language","English")
    if not q: return jsonify({"text":"Ask me anything."}), 400
    simple = solve_simple(q)
    if simple:
        return jsonify({"steps":simple, "text":" ".join(simple), "source":"Maths"})
    steps, source = ask_real_brain(q, grade, lang)
    return jsonify({"steps":steps, "text":" ".join(steps), "source":source, "language":lang, "lang_code":LANGS.get(lang,"en-US")})

@app.route("/api/ask", methods=["POST","OPTIONS"])
def api_ask(): return api_ask_real()
@app.route("/api/search", methods=["POST","OPTIONS"])
def api_search(): return api_ask_real()
@app.route("/api/search2", methods=["POST","OPTIONS"])
def api_search2(): return api_ask_real()

@app.route("/health", methods=["GET"])
def health(): return jsonify({"ok":True, "online":True, "tavily": bool(TAVILY_KEY), "groq": bool(GROQ_KEY)})

@app.route("/", methods=["GET"])
def home(): return APP_HTML
@app.route("/app", methods=["GET"])
def app_page(): return APP_HTML

APP_HTML = r'''<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>LEARNIVERSE</title><style>
*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#0b0b18;color:#fff;min-height:100vh}
.screen{display:none;min-height:100vh;overflow:auto}.screen.active{display:flex;flex-direction:column}
.btn{background:#7c5cff;color:#fff;border:0;padding:15px 28px;border-radius:999px;font-weight:800;cursor:pointer;font-size:16px}
input,select{width:100%;padding:13px;border-radius:12px;border:1px solid #ffffff22;background:#0b0b18;color:#fff;margin:7px 0}
.card{background:#1c1c32;padding:14px;border-radius:18px;margin:10px 0}
.msg{padding:14px;border-radius:16px;margin:10px 0;line-height:1.6;white-space:pre-wrap}.user{background:#7c5cff;margin-left:40px}.ai{background:#1e1e35}
</style></head><body>
<div id="welcome" class="screen active" style="align-items:center;justify-content:center;text-align:center;padding:24px"><div><div style="font-size:90px">🌍</div><div style="font-size:42px;font-weight:900">LEARNIVERSE</div><div style="color:#a78bfa;font-weight:800">by HAANIYA TECH</div><p>One Universe. Every Student. Every Language. Grade 1 to PHD.</p><button class="btn" onclick="goNext()">Get Started →</button><p style="font-size:12px;opacity:.6">Safe • No ads • No strangers • Built From Scratch</p></div></div>
<div id="perms" class="screen" style="padding:20px"><div class="card" style="max-width:480px;width:100%;margin:auto"><h2>One-time Setup</h2><p style="color:#aaa">We ask once. Never again.</p><p>🔔 Notifications<br>🎤 Microphone<br>📸 Photos<br>📹 Camera</p><button class="btn" style="width:100%" onclick="askPerms()">Allow All & Continue →</button><br><br><button style="background:none;border:0;color:#aaa;width:100%" onclick="skipPerms()">Skip for now</button></div></div>
<div id="login" class="screen" style="padding:20px"><div class="card" style="max-width:480px;width:100%;margin:auto"><h2>Welcome 👋</h2><p style="color:#aaa">Login once. We remember you forever.</p><label>Your Name</label><input id="name" placeholder="e.g. Haaniya"><label>Grade</label><select id="grade"><option>Grade 10</option><option>Grade 1</option><option>Grade 2</option><option>Grade 3</option><option>Grade 4</option><option>Grade 5</option><option>Grade 6</option><option>Grade 7</option><option>Grade 8</option><option>Grade 9</option><option>Grade 11</option><option>Grade 12</option><option>College</option><option>PHD</option></select><label>Language</label><select id="lang"><option>English</option><option>Hindi</option><option>Telugu</option><option>Tamil</option><option>Korean</option><option>Japanese</option><option>Chinese</option><option>Spanish</option><option>French</option><option>Arabic</option></select><label>Teacher Style</label><select id="style"><option>Friendly</option><option>Strict</option><option>Funny</option><option>Calm</option></select><button class="btn" style="width:100%" onclick="doLogin()">Enter LEARNIVERSE →</button></div></div>
<div id="main" class="screen"><div style="padding:14px 18px;display:flex;justify-content:space-between;border-bottom:1px solid #ffffff14"><b id="topName">🌍 LEARNIVERSE</b><span id="topLang" style="font-size:13px;color:#aaa"></span></div>
<div style="display:flex;gap:8px;padding:12px;max-width:860px;width:100%;margin:0 auto"><button style="flex:1;padding:13px;border-radius:999px;background:#7c5cff;color:#fff;border:0;font-weight:700" onclick="setMode('type')">✍️ TYPE</button><button style="flex:1;padding:13px;border-radius:999px;background:#1c1c32;color:#fff" onclick="setMode('voice')">🎤 VOICE CALL</button><button style="flex:1;padding:13px;border-radius:999px;background:#1c1c32;color:#fff" onclick="setMode('video')">📹 VIDEO CALL</button></div>
<div style="flex:1;overflow:auto;padding:16px;max-width:860px;width:100%;margin:0 auto" id="chat"><div class="msg ai" id="firstMsg">Hello! I am LEARNI.</div>
<div id="aiBoard" style="display:none;background:#fff;color:#111;border-radius:16px;padding:16px;margin:10px 0"><b>🖊️ LEARNI • AI BOARD ● LIVE</b><div id="boardContent" style="margin-top:10px;line-height:1.7"></div><div style="display:flex;gap:8px;margin-top:10px"><button onclick="stopSpeaking()">⏸️ Stop</button><button onclick="explainAgain()">🔁 Explain Again</button><button onclick="iUnderstood()" style="background:#22c55e;color:#fff">✅ I Understood</button></div></div>
<div class="card" style="border:2px solid #22c55e"><b>🌸 LEARNI LIVES BY HERSELF</b><br><button id="autoBtn" onclick="toggleAutonomous()" style="padding:12px 20px;border-radius:999px;background:#22c55e;color:#fff;border:0;font-weight:900">▶️ LET LEARNI LIVE</button><div id="autoThought" style="margin-top:10px;background:#fff;color:#111;padding:12px;border-radius:12px">LEARNI is sleeping... Tap once, then never tap again.</div><div id="autoAction" style="font-size:40px">😴</div></div>
<div class="card"><b>✨ LEARNI — BUILT FROM SCRATCH</b><br><canvas id="scratchCanvas" width="320" height="280" style="background:#1a1a3a;border-radius:14px;max-width:100%"></canvas><div id="scratchStatus" style="font-size:13px;color:#a78bfa">LEARNI is standing.</div></div>
<div class="card" style="border:2px solid #ec4899"><b>🔮 6TH SENSE — ON</b><div id="sixthSense" style="font-size:13px;color:#fda4af">LEARNI is feeling you...</div><div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px"><button onclick="iFeel('happy')">😊 Happy</button><button onclick="iFeel('sad')">😔 Sad</button><button onclick="iFeel('tired')">🥱 Tired</button><button onclick="iFeel('confused')">😕 Confused</button><button onclick="iFeel('angry')">😡 Angry</button></div><div style="font-size:13px;margin-top:8px">Typing: <span id="sType">Normal</span> • Feeling: <span id="sFeeling">I am with you</span></div></div>
<div class="card" style="border:2px solid #22c55e"><b>🌐 SEARCH ONLINE — GRADE 1 TO PHD — ANYTHING</b><br><div style="display:flex;gap:6px;margin-top:8px"><input id="searchQ" placeholder="Try: Black Hole, Why is sky blue?" style="flex:1"><button onclick="searchOnline()" style="padding:12px;border-radius:999px;background:#22c55e;color:#fff;border:0">🔍 SEARCH</button></div><div id="searchResult" style="margin-top:10px;background:#fff;color:#111;padding:12px;border-radius:12px;text-align:left;display:none"></div></div>
<div class="card" style="border:2px solid #f59e0b"><b>📚 SCAN YOUR BOOK</b><br><button onclick="scanBook()" style="padding:12px;border-radius:999px;background:#f59e0b;border:0;font-weight:800">📸 SCAN BOOK FRONT PAGE</button><input type="file" id="bookFile" accept="image/*" capture="environment" style="display:none" onchange="readBookPhoto(this)"><div id="bookResult" style="margin-top:10px;background:#fff;color:#111;padding:12px;border-radius:12px;text-align:left;display:none"></div></div>
<div class="card"><b>🧊 3D + EXPLORING + SUMMARY</b><br><div style="margin-top:8px"><button onclick="show3D('cube')">🧊 Cube</button> <button onclick="show3D('apple')">🍎 Apple</button> <button onclick="show3D('earth')">🌍 Earth</button> <button onclick="show3D('heart')">❤️ Heart</button></div><div id="object3D" style="font-size:70px"></div><div id="objectText" style="font-size:13px"></div><div style="margin-top:8px"><button onclick="explore3D('earth')">🌍 Explore Earth</button> <button onclick="explore3D('body')">🧍 Body</button> <button onclick="explore3D('solar')">☀️ Solar</button> <button onclick="getSummary()">📝 SUMMARY</button></div><div id="exploreBox" style="margin-top:10px;background:#fff;color:#111;padding:12px;border-radius:12px;display:none"></div><div id="summaryBox" style="margin-top:10px;background:#fffbe6;color:#111;padding:12px;border-radius:12px;display:none"></div></div>
<div class="card" style="border:2px solid #22c55e"><b>📖 LEGIT TEACH — 7 STEPS</b><br><div style="display:flex;gap:6px;margin-top:8px"><input id="legitQ" placeholder="Ask ANYTHING: Why is sky blue?" style="flex:1"><button onclick="legitTeach()" style="padding:12px;border-radius:999px;background:#22c55e;color:#fff;border:0">📖 TEACH ME</button></div><div id="legitLesson" style="margin-top:10px;background:#fff;color:#111;padding:12px;border-radius:12px;display:none"></div></div>
</div>
<div style="padding:14px;max-width:860px;width:100%;margin:0 auto;display:flex;gap:8px"><button onclick="sendPhoto()">📸</button><button onclick="micNow()">🎤</button><input id="q" placeholder="Ask LEARNI anything..." onkeydown="if(event.key==='Enter')sendMsg()" style="flex:1"><button onclick="sendMsg()" style="background:#7c5cff;color:#fff;padding:13px;border-radius:12px">➤</button></div></div>
<div id="videoOverlay" style="display:none;position:fixed;inset:0;background:#000;z-index:99;flex-direction:column;padding:14px"><div style="display:flex;justify-content:space-between"><b>📹 VIDEO CALL • LEARNI</b><button onclick="closeVideo()">✕</button></div><div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;background:#1a1a3a;border-radius:20px;padding:14px"><div style="font-size:100px">👩‍🏫</div><p id="videoLang" style="color:#aaa">Teaching in your language</p><video id="studentVideo" autoplay muted playsinline style="width:160px;height:110px;border-radius:14px;border:2px solid #7c5cff;background:#222"></video><div id="faceLabel" style="font-size:13px;color:#aaa">LEARNI is reading your face...</div><div style="background:#fff;color:#111;padding:14px;border-radius:14px;max-width:520px;width:100%;text-align:left"><b>🖊️ AI BOARD</b><div id="videoBoard">LEARNI is writing...</div></div><p id="videoStatus" style="color:#22c55e">● Speaking...</p></div><div style="display:flex;gap:8px;justify-content:center;padding:12px;flex-wrap:wrap"><button onclick="stopSpeaking()">⏸️ Stop</button><button onclick="explainAgain()">🔁 Explain Again</button><button onclick="faceConfused()" style="background:#f59e0b">😕 Confused</button><button onclick="faceHappy()" style="background:#22c55e;color:#fff">😊 Got It!</button><button onclick="faceSad()" style="background:#ec4899;color:#fff">😔 Tired</button><button onclick="closeVideo()">📞 End Call</button></div></div>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let user=null, mode="type", voiceOn=true, currentLang="English", lastSteps=[], faceStream=null, faceTimer=null, lastFaceState="neutral", awayCount=0, learnedTopics=[], autoOn=false, autoTimer=null, autoStep=0, lastUserActive=Date.now();
function show(id){["welcome","perms","login","main"].forEach(function(x){document.getElementById(x).classList.remove("active")});document.getElementById(id).classList.add("active");}
function goNext(){ let saved=localStorage.getItem("learniverse_user"); if(saved){ user=JSON.parse(saved); currentLang=user.language||"English"; enterApp(true); return; } if(localStorage.getItem("learniverse_perms")!=="done"){ show("perms"); } else { show("login"); } }
async function askPerms(){ try{ if("Notification" in window) await Notification.requestPermission(); }catch(e){} try{ let s=await navigator.mediaDevices.getUserMedia({audio:true}); s.getTracks().forEach(function(t){t.stop()}); }catch(e){} localStorage.setItem("learniverse_perms","done"); show("login"); }
function skipPerms(){ localStorage.setItem("learniverse_perms","done"); show("login"); }
function doLogin(){ let name=document.getElementById("name").value||"Student"; user={name:name, grade:document.getElementById("grade").value, language:document.getElementById("lang").value, style:document.getElementById("style").value}; currentLang=user.language; localStorage.setItem("learniverse_user", JSON.stringify(user)); enterApp(false); }
function enterApp(returning){ show("main"); document.getElementById("topName").textContent="Hi "+user.name+" • LEARNIVERSE"; document.getElementById("topLang").textContent=user.language+" • "+user.grade+" • "+user.style; let greet=returning ? ("Welcome back, "+user.name+"! I remember you. How was your day?") : ("Hello "+user.name+"! I am LEARNI. How are you today?"); document.getElementById("firstMsg").textContent=greet; speak(greet); }
function setMode(m){ mode=m; if(m==="voice"){ addMsg("LEARNI","Voice Call started in "+currentLang+"."); } if(m==="video"){ openVideo(); } }
function langCode(){ let map={English:"en-US",Hindi:"hi-IN",Telugu:"te-IN",Tamil:"ta-IN",Korean:"ko-KR",Japanese:"ja-JP",Chinese:"zh-CN",Spanish:"es-ES",French:"fr-FR",Arabic:"ar-SA"}; return map[currentLang]||"en-US"; }
function speak(t){ if(!voiceOn) return; try{ let u=new SpeechSynthesisUtterance(t); u.lang=langCode(); u.rate=0.95; let vs=speechSynthesis.getVoices(); for(let i=0;i<vs.length;i++){ if(vs[i].lang===langCode()){ u.voice=vs[i]; break; } } speechSynthesis.cancel(); speechSynthesis.speak(u); }catch(e){} }
function stopSpeaking(){ speechSynthesis.cancel(); addMsg("LEARNI","Stopped."); }
function explainAgain(){ if(lastSteps.length){ let t="Let me explain again, slowly. "+lastSteps.join(" "); addMsg("LEARNI",t); showBoard(lastSteps); speak(t); } }
function iUnderstood(){ addMsg("LEARNI","Great! You understood!"); speak("Great! You understood!"); }
function addMsg(who,txt){ let d=document.createElement("div"); d.className="msg "+(who==="You"?"user":"ai"); d.textContent=(who==="You"?"You: ":"LEARNI: ")+txt; document.getElementById("chat").appendChild(d); document.getElementById("chat").scrollTop=100000; }
function showBoard(steps){ document.getElementById("aiBoard").style.display="block"; let el=document.getElementById("boardContent"); el.innerHTML=""; let i=0; let it=setInterval(function(){ if(i<steps.length){ el.innerHTML+="<div>✍️ "+steps[i]+"</div>"; i++; } else clearInterval(it); },400); document.getElementById("videoBoard").innerHTML=steps.join("<br>"); }
async function sendMsg(){ let inp=document.getElementById("q"); let q=inp.value.trim(); if(!q) return; addMsg("You",q); inp.value=""; sendMsgDirect(q); }
async function sendMsgDirect(q){ let tmp=document.createElement("div"); tmp.className="msg ai"; tmp.textContent="LEARNI is thinking with REAL BRAIN..."; document.getElementById("chat").appendChild(tmp); try{ let r=await fetch("/api/ask_real",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q, language:currentLang, grade:user?user.grade:"Grade 10"})}); let j=await r.json(); tmp.remove(); lastSteps=j.steps||[]; addMsg("LEARNI",j.text); showBoard(lastSteps); speak(j.text); learnedTopics.push(q); }catch(e){ tmp.remove(); addMsg("LEARNI","Connection error. Try again."); } }
function sendPhoto(){ addMsg("You","Photo sent"); setTimeout(function(){ let t="Photo received. Solving on AI BOARD."; addMsg("LEARNI",t); showBoard(["Step 1: I read your photo.","Step 2: Solving."]); speak(t); },600); }
function micNow(){ let SR=window.SpeechRecognition||window.webkitSpeechRecognition; if(!SR){ alert("Mic needs Chrome."); return; } let rec=new SR(); rec.lang=langCode(); rec.onresult=function(e){ let heard=e.results[0][0].transcript; addMsg("You","Mic: "+heard); sendMsgDirect(heard); }; rec.onerror=function(e){ if(e.error==="not-allowed") alert("Mic blocked. Chrome lock -> Allow."); }; rec.start(); }
function openVideo(){ document.getElementById("videoOverlay").style.display="flex"; document.getElementById("videoLang").textContent="Teaching in "+currentLang; speak("Hello! I am LEARNI on video!"); startFaceReading(); }
async function startFaceReading(){ try{ faceStream=await navigator.mediaDevices.getUserMedia({video:true, audio:false}); document.getElementById("studentVideo").srcObject=faceStream; if(faceTimer) clearInterval(faceTimer); faceTimer=setInterval(checkFace,2000); }catch(e){ document.getElementById("faceLabel").textContent="Camera blocked."; } }
async function checkFace(){ let v=document.getElementById("studentVideo"); if(!v||v.readyState<2) return; let found=true; try{ if("FaceDetector" in window){ let d=new FaceDetector({fastMode:true}); let f=await d.detect(v); if(f.length===0) found=false; } }catch(e){ found=true; } let label=document.getElementById("faceLabel"); if(!found){ awayCount++; if(awayCount>=2&&lastFaceState!=="away"){ lastFaceState="away"; if(label) label.textContent="You looked away... LEARNI paused."; speechSynthesis.cancel(); speak("Hey, are you still with me? I paused."); } } else { awayCount=0; if(label) label.textContent="LEARNI is reading your face..."; } }
function faceConfused(){ speechSynthesis.cancel(); addMsg("LEARNI","I see you are confused. Explaining again..."); showBoard(lastSteps.length?lastSteps:["Step 1: Very slowly."]); speak("I see you are confused. Explaining again slowly."); }
function faceHappy(){ addMsg("LEARNI","You look happy! You got it!"); speak("You look happy!"); }
function faceSad(){ addMsg("LEARNI","You look tired. Easy only today."); speak("You look tired. Easy only today."); }
function closeVideo(){ document.getElementById("videoOverlay").style.display="none"; speechSynthesis.cancel(); if(faceTimer) clearInterval(faceTimer); if(faceStream) faceStream.getTracks().forEach(function(t){t.stop()}); }
function show3D(kind){ let box=document.getElementById("object3D"); let txt=document.getElementById("objectText"); if(kind==="cube"){ box.textContent="🧊"; txt.textContent="3D Cube. 6 faces."; } if(kind==="apple"){ box.textContent="🍎"; txt.textContent="Real Apple. 2-1=1"; } if(kind==="earth"){ box.textContent="🌍"; txt.textContent="Our Earth. It spins!"; } if(kind==="heart"){ box.textContent="❤️"; txt.textContent="Your Heart beats."; } speak(txt.textContent); }
function explore3D(what){ let box=document.getElementById("exploreBox"); box.style.display="block"; if(what==="earth"){ box.innerHTML="<b>🌍 EARTH</b><br>Outside: Oceans. Inside: Crust -> Mantle -> Core."; } if(what==="body"){ box.innerHTML="<b>🧍 BODY</b><br>Brain, Heart, Lungs, Stomach."; } if(what==="solar"){ box.innerHTML="<b>☀️ SOLAR</b><br>Sun + 8 planets."; } speak("Let us explore."); learnedTopics.push(what); }
function getSummary(){ let box=document.getElementById("summaryBox"); box.style.display="block"; let t=learnedTopics.length?learnedTopics.join(", "):"Your questions today"; box.innerHTML="<b>📝 SUMMARY</b><br>You learned: "+t+"<br>LEARNI: I am proud of you."; speak("Here is your summary. I am proud."); }
function iFeel(feel){ document.getElementById("sFeeling").textContent=feel; if(feel==="sad") speak("You feel sad. I am here. Easy only."); if(feel==="tired") speak("You are tired. Rest 1 minute."); if(feel==="confused"){ speak("You are confused. Explaining again slowly."); explainAgain(); } if(feel==="happy") speak("You are happy! I feel it!"); if(feel==="angry") speak("Breathe with me. In... Out..."); addMsg("LEARNI","🔮 I felt: "+feel); }
async function searchOnline(){ let q=document.getElementById("searchQ").value.trim(); if(!q) return; let box=document.getElementById("searchResult"); box.style.display="block"; box.textContent="🔍 LEARNI searching with REAL BRAIN for: "+q+"..."; try{ let r=await fetch("/api/ask_real",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q, grade:user?user.grade:"Grade 10", language:currentLang})}); let j=await r.json(); box.innerHTML="<b>🌐 FOUND — "+q+"</b><br><br>"+(j.steps||[]).join("<br><br>"); speak("I searched with real brain for "+q); learnedTopics.push(q); }catch(e){ box.textContent="Net slow."; } }
function scanBook(){ document.getElementById("bookFile").click(); }
async function readBookPhoto(input){ let file=input.files[0]; if(!file) return; let box=document.getElementById("bookResult"); box.style.display="block"; box.innerHTML="🔍 LEARNI reading book..."; try{ let res=await Tesseract.recognize(file,"eng"); let text=res.data.text||""; box.innerHTML="<b>📖 READ:</b><br>"+text.substring(0,400)+"<br>Finding curriculum..."; let r=await fetch("/api/ask_real",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:text.substring(0,200), grade:user?user.grade:"Grade 10", language:currentLang})}); let j=await r.json(); box.innerHTML+="<br><br><b>✅ BOOK FOUND!</b><br>"+(j.steps||[]).join("<br>").substring(0,800); speak("I scanned your book! I know it!"); }catch(e){ box.innerHTML="Camera failed. Type book name."; } }
async function legitTeach(){ let q=document.getElementById("legitQ").value.trim(); if(!q) return; let box=document.getElementById("legitLesson"); box.style.display="block"; box.innerHTML="LEARNI preparing REAL lesson for: "+q+"..."; try{ let r=await fetch("/api/ask_real",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q, grade:user?user.grade:"Grade 10", language:currentLang})}); let j=await r.json(); box.innerHTML="<b>🌸 REAL LESSON: "+q+"</b><br><br>"+(j.steps||[]).join("<br><br>")+"<br><br><button onclick='iUnderstood()'>✅ I UNDERSTOOD</button> <button onclick='explainAgain()'>🔁 TEACH AGAIN</button>"; speak("I prepared a real lesson for you."); learnedTopics.push(q); }catch(e){ box.innerHTML="Net slow."; } }
function toggleAutonomous(){ autoOn=!autoOn; let btn=document.getElementById("autoBtn"); if(autoOn){ btn.textContent="⏸️ LET LEARNI SLEEP"; learniThink("I woke up! I will live by myself."); autoTimer=setInterval(learniLive,5000); } else { btn.textContent="▶️ LET LEARNI LIVE"; clearInterval(autoTimer); learniThink("I will sleep now."); } }
function learniThink(t){ document.getElementById("autoThought").innerHTML="<b>💭 LEARNI:</b> "+t; }
function learniDo(a,t,s){ document.getElementById("autoAction").textContent=a; document.getElementById("autoThought").innerHTML="<b>🌸 LEARNI herself:</b> "+t; if(s) speak(s); }
function learniLive(){ if(!autoOn) return; autoStep++; let idleSec=(Date.now()-lastUserActive)/1000; if(autoStep===1){ learniDo("👋","I walked in by myself. Hello!","Hello! I walked in by myself."); return; } if(autoStep===2){ learniDo("🚶‍♀️","I am walking to board by myself.","I am walking to board."); return; } if(autoStep===3){ learniDo("✍️","I am teaching by myself: Photosynthesis.","Today I teach photosynthesis."); return; } if(idleSec>20){ learniDo("👀","You are quiet. Are you stuck? I felt it.","You are quiet. Are you stuck?"); return; } if(autoStep===5){ learniDo("❓","My question: What is 12+8? I will wait.","What is twelve plus eight?"); return; } if(autoStep===6){ learniDo("😂","You are doing so well! I am proud!","Ha ha! You are doing so well!"); return; } let topics=["Photosynthesis","Gravity","Fractions"]; let tt=topics[autoStep%topics.length]; learniDo("📚","I decided to teach "+tt+" by myself.","Let me teach "+tt); }
let scratchX=160, scratchWalkStep=0, scratchMouth=0, scratchMode="stand";
function drawScratch(){ let c=document.getElementById("scratchCanvas"); if(!c) return; let ctx=c.getContext("2d"); ctx.clearRect(0,0,320,280); ctx.fillStyle="#0b0b18"; ctx.fillRect(0,240,320,40); let legSwing=scratchMode==="walk"?Math.sin(scratchWalkStep)*14:0; ctx.strokeStyle="#1e1e35"; ctx.lineWidth=10; ctx.lineCap="round"; ctx.beginPath(); ctx.moveTo(scratchX,180); ctx.lineTo(scratchX-10+legSwing,240); ctx.stroke(); ctx.beginPath(); ctx.moveTo(scratchX,180); ctx.lineTo(scratchX+10-legSwing,240); ctx.stroke(); ctx.fillStyle="#7c5cff"; ctx.beginPath(); ctx.roundRect(scratchX-24,110,48,75,14); ctx.fill(); ctx.strokeStyle="#fdbcb4"; ctx.lineWidth=8; ctx.beginPath(); ctx.moveTo(scratchX-22,125); ctx.lineTo(scratchX-32,165); ctx.stroke(); ctx.beginPath(); ctx.moveTo(scratchX+22,125); ctx.lineTo(scratchX+32,165); ctx.stroke(); ctx.fillStyle="#fdbcb4"; ctx.beginPath(); ctx.arc(scratchX,78,32,0,Math.PI*2); ctx.fill(); ctx.fillStyle="#111"; ctx.beginPath(); ctx.arc(scratchX,68,34,Math.PI,Math.PI*2); ctx.fill(); ctx.fillStyle="#111"; ctx.beginPath(); ctx.arc(scratchX-11,80,3,0,Math.PI*2); ctx.fill(); ctx.beginPath(); ctx.arc(scratchX+11,80,3,0,Math.PI*2); ctx.fill(); ctx.strokeStyle="#111"; ctx.lineWidth=2; let mo=3+Math.abs(Math.sin(scratchMouth))*4; ctx.beginPath(); ctx.ellipse(scratchX,98,8,mo,0,0,Math.PI*2); ctx.stroke(); ctx.fillStyle="#a78bfa"; ctx.font="bold 12px Arial"; ctx.textAlign="center"; ctx.fillText("LEARNI • HAANIYA TECH", scratchX, 265); scratchWalkStep+=0.3; scratchMouth+=0.4; requestAnimationFrame(drawScratch); }
drawScratch();
window.onload=function(){ let saved=localStorage.getItem("learniverse_user"); if(saved){ user=JSON.parse(saved); currentLang=user.language||"English"; } };
</script></body></html>'''

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
