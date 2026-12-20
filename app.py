
# LEARNIVERSE V1 - ChatGPT version + Tavily + Groq added
# Keys: set TAVILY_API_KEY and GROQ_API_KEY in environment / Streamlit secrets. Never paste keys in code.
import os, json, base64, urllib.request
import streamlit as st

def get_key(name):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.environ.get(name, "")

TAVILY_KEY = get_key("TAVILY_API_KEY")
GROQ_KEY = get_key("GROQ_API_KEY")

st.set_page_config(page_title="LEARNIVERSE V1", page_icon="🎓", layout="wide")
st.title("🎓 LEARNIVERSE V1")
st.caption("Type, talk, photo question, whiteboard. One teacher for every grade and language.")

# ---------- storage (simple, in-session) ----------
if "students" not in st.session_state:
    st.session_state.students = {}
if "checkins" not in st.session_state:
    st.session_state.checkins = []

def save_student(student_id, **fields):
    st.session_state.students.setdefault(student_id, {}).update(fields)

def log_checkin(student_id, mood, exam_result, note):
    st.session_state.checkins.append(
        {"student": student_id, "mood": mood, "exam_result": exam_result, "note": note})

# ---------- Tavily + Groq ----------
def tavily_facts(query):
    if not TAVILY_KEY:
        return ""
    try:
        data = json.dumps({"api_key": TAVILY_KEY, "query": query,
                           "search_depth": "advanced", "max_results": 3,
                           "include_answer": True}).encode()
        req = urllib.request.Request("https://api.tavily.com/search", data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read().decode())
        text = (d.get("answer") or "") + " "
        for item in d.get("results", [])[:2]:
            text += (item.get("content") or "")[:500] + " "
        return text.strip()
    except Exception as e:
        return ""

def clean(text):
    return text.replace("$", "").replace("\\", " ").replace("*", "").replace("#", "")

def ai_response(prompt, profile, image_bytes=None, image_type=None):
    if not GROQ_KEY:
        return "GROQ_API_KEY is missing. Add it in Streamlit secrets or Render Environment."
    facts = "" if image_bytes else tavily_facts(prompt)
    system = (
        "You are LEARNI, a warm human teacher who speaks naturally. You remember past questions, mistakes, mood, pace and weak topics. Greet by name. If sad or tired, comfort first. If happy, celebrate. Slow pace means tiny steps, fast pace means harder questions. Teach anything to anyone. "
        f"Student grade: {profile.get('grade','')}. Language: {profile.get('language','English')}. "
        f"Style: {profile.get('style','Friendly')}. Pace: {profile.get('pace','Normal')}. "
        f"Weak topics: {profile.get('weak_topics','')}. "
        "Reply in the same language as the student. School topics in NCERT textbook style. "
        "Use a real-life example first, then step by step, then one practice question. "
        "Never use dollar signs, LaTeX or markdown symbols. Maths in plain words: x squared."
    )
    if image_bytes:
        b64 = base64.b64encode(image_bytes).decode()
        messages = [{"role": "system", "content": system},
                    {"role": "user", "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url",
                         "image_url": {"url": f"data:{image_type};base64,{b64}"}}]}]
        model = "meta-llama/llama-4-scout-17b-16e-instruct"
    else:
        messages = [{"role": "system", "content": system},
                    {"role": "user", "content": prompt + ("\nFacts: " + facts[:1500] if facts else "")}]
        model = "llama-3.3-70b-versatile"
    try:
        data = json.dumps({"model": model, "messages": messages,
                           "temperature": 0.7, "max_tokens": 1200}).encode()
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions", data=data,
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + GROQ_KEY})
        with urllib.request.urlopen(req, timeout=40) as r:
            answer = json.loads(r.read().decode())["choices"][0]["message"]["content"]
        return clean(answer)
    except Exception as e:
        return f"Connection problem: {e}"

# ---------- sidebar profile ----------
with st.sidebar:
    st.header("Student profile")
    student_id = st.text_input("Student ID", "student1")
    profile = {
        "name": st.text_input("Name", ""),
        "grade": st.selectbox("Grade", [f"Grade {i}" for i in range(1, 13)] + ["College", "Adult"]),
        "language": st.selectbox("Language", ["English", "Hindi", "Hinglish", "Telugu", "Tamil",
                                              "Kannada", "Malayalam", "Bengali", "Marathi",
                                              "Urdu", "Spanish", "French", "Korean"]),
        "country_accent": st.text_input("Country / accent", "India"),
        "style": st.selectbox("Teacher style", ["Friendly", "Strict", "Funny", "Calm"]),
        "voice": st.selectbox("Voice", ["Female", "Male", "Default"]),
        "subjects": st.text_input("Subjects", ""),
        "weak_topics": st.text_input("Weak topics", ""),
        "pace": st.selectbox("Pace", ["Slow", "Normal", "Fast"]),
    }
    st.divider()
    st.write("Tavily key:", "✅ connected" if TAVILY_KEY else "❌ missing")
    st.write("Groq key:", "✅ connected" if GROQ_KEY else "❌ missing")

# ---------- LEARNI BOT (3D woman, talks + listens) ----------
import streamlit.components.v1 as components
AVATAR_HTML = r"""
<div style="font-family:Segoe UI,Arial;background:linear-gradient(180deg,#2e2e6b,#14142e);border-radius:22px;padding:14px;color:#fff;position:relative;overflow:hidden">
<div id="bubble" style="background:#fff;color:#1e1b4b;border-radius:16px;padding:12px 15px;line-height:1.5;min-height:48px">Hello! I am LEARNI. Press Talk to LEARNI and speak to me.</div>
<canvas id="c" style="width:100%;height:430px;display:block"></canvas>
<button id="talk" style="border:0;border-radius:999px;padding:13px 24px;font-weight:800;font-size:16px;background:linear-gradient(135deg,#22c55e,#14b8a6);color:#fff;cursor:pointer">Talk to LEARNI</button>
<span id="state" style="color:#6ee7b7;font-weight:800;margin-left:10px"></span>
</div>
<script>
const GROQ="__GROQ__";let talkMode=false,rec=null,busy=false,lastHeard="";
function bubble(t){document.getElementById('bubble').textContent=t}
function state(t){document.getElementById('state').textContent=t}
function speak(text){return new Promise(done=>{
 text=text.replace(/\$+/g,'').replace(/[*#`\\]/g,' ');
 bubble(text);speechSynthesis.cancel();
 let u=new SpeechSynthesisUtterance(text);
 let vs=speechSynthesis.getVoices();
 u.voice=vs.find(v=>/aria|jenny|zira|samantha|female|google us english/i.test(v.name))||vs[0];
 u.pitch=1.15;u.rate=0.98;window.talking=true;
 u.onend=()=>{window.talking=false;done()};u.onerror=()=>{window.talking=false;done()};
 speechSynthesis.speak(u);
 setTimeout(()=>{if(window.talking){window.talking=false;done()}},Math.max(4000,text.length*110));
})}
async function ask(q){
 if(busy)return;busy=true;state('Thinking...');
 try{
  let r=await fetch('https://api.groq.com/openai/v1/chat/completions',{method:'POST',
   headers:{'Content-Type':'application/json','Authorization':'Bearer '+GROQ},
   body:JSON.stringify({model:'llama-3.3-70b-versatile',max_tokens:500,messages:[
    {role:'system',content:'You are LEARNI, a cute friendly woman teacher. Teach anything to anyone in the same language as the student. NCERT style for school topics. Real-life example first, short spoken lines. Never use dollar signs, LaTeX or markdown. Maths in plain words.'},
    {role:'user',content:q}]})});
  let j=await r.json();
  await speak(j.choices[0].message.content);
 }catch(e){await speak('Connection problem. Please try again.')}
 busy=false;if(talkMode)listen();
}
function listen(){
 if(!talkMode)return;
 let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){bubble('Voice talk needs Chrome.');return}
 if(rec&&rec._on)return;
 rec=new SR();rec.lang='en-IN';rec.interimResults=true;rec.continuous=true;
 state('Listening...');
 rec.onstart=()=>rec._on=true;
 rec.onresult=e=>{
  let fin='',inter='';
  for(let i=e.resultIndex;i<e.results.length;i++){
   if(e.results[i].isFinal)fin+=e.results[i][0].transcript;else inter+=e.results[i][0].transcript;
  }
  let heard=(fin||inter).trim();if(!heard)return;
  if(window.talking){
   if(/\b(stop|wait|learni|ruk|suno)\b/i.test(heard)){speechSynthesis.cancel();window.talking=false;busy=false;bubble('Yes? I am listening.')}
   return;
  }
  bubble('You: '+heard);
  if(fin&&fin.trim()&&fin.trim()!==lastHeard&&!busy){lastHeard=fin.trim();ask(lastHeard)}
 };
 rec.onerror=()=>{rec._on=false;if(talkMode)setTimeout(listen,800)};
 rec.onend=()=>{rec._on=false;if(talkMode)setTimeout(listen,350)};
 try{rec.start()}catch(e){rec._on=false;setTimeout(listen,800)}
}
document.getElementById('talk').onclick=function(){
 talkMode=!talkMode;
 this.textContent=talkMode?'Stop Talking':'Talk to LEARNI';
 this.style.background=talkMode?'linear-gradient(135deg,#ef4444,#f97316)':'linear-gradient(135deg,#22c55e,#14b8a6)';
 if(talkMode)speak('I am listening. Talk to me.').then(listen);
 else{state('');try{rec&&rec.stop()}catch(e){}speechSynthesis.cancel();window.talking=false}
};
</script>
<script type="importmap">{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true});
const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(33,1.6,0.1,100);
camera.position.set(0,1.35,4.6);camera.lookAt(0,0.9,0);
scene.add(new THREE.HemisphereLight(0xffffff,0x334466,2.5));
const key=new THREE.DirectionalLight(0xffffff,2.4);key.position.set(2,4,4);scene.add(key);
const floor=new THREE.Mesh(new THREE.CircleGeometry(1.4,40),new THREE.MeshStandardMaterial({color:0x2c2c60}));
floor.rotation.x=-Math.PI/2;scene.add(floor);
let model=null,mixer=null,actions={},current=null,idle=null,clock=new THREE.Clock();
function play(n){if(!n||!actions[n]||current===n)return;actions[n].reset().fadeIn(0.35).play();
 if(current&&actions[current])actions[current].fadeOut(0.35);current=n}
new GLTFLoader().load('https://polyfork.dev/cdn/office-worker-base.glb',g=>{
 model=g.scene;
 let box=new THREE.Box3().setFromObject(model),size=new THREE.Vector3();box.getSize(size);
 let sc=1.55/(size.y||1.55);model.scale.set(sc,sc,sc);
 box=new THREE.Box3().setFromObject(model);model.position.y=-box.min.y;
 scene.add(model);mixer=new THREE.AnimationMixer(model);
 g.animations.forEach(c=>actions[c.name]=mixer.clipAction(c));
 idle=Object.keys(actions).find(n=>/idle|stand/i.test(n))||Object.keys(actions)[0];
 play(idle);
});
function resize(){let w=canvas.clientWidth||700;renderer.setSize(w,430,false);camera.aspect=w/430;camera.updateProjectionMatrix()}
addEventListener('resize',resize);resize();
let walkT=0;
renderer.setAnimationLoop(()=>{
 let dt=Math.min(clock.getDelta(),0.05),t=clock.elapsedTime;
 if(mixer)mixer.update(dt);
 if(model){
  if(window.talking){play(Object.keys(actions).find(n=>/walk/i.test(n))||idle);
   model.position.x=Math.sin(t*0.7)*0.55;model.rotation.y=Math.cos(t*0.7)>0?Math.PI/2:-Math.PI/2;}
  else{play(idle);model.position.x*=0.95;model.rotation.y=0.12+Math.sin(t*0.6)*0.06;}
 }
 renderer.render(scene,camera);
});
</script>
"""
components.html(AVATAR_HTML.replace("__GROQ__", GROQ_KEY), height=590)


tabs = st.tabs(["💬 Ask", "🎙️ Voice", "📚 NCERT", "✅ Check-in", "🧑‍🏫 Teacher & Board", "📷 Photo"])

with tabs[0]:
    q = st.text_area("Ask anything, in any language", key="ask_q")
    if st.button("Teach me") and q.strip():
        with st.spinner("LEARNI is thinking…"):
            st.markdown(ai_response(q, profile))

with tabs[1]:
    st.write("Use your browser microphone in the live version. For now, type what you would say:")
    vq = st.text_input("Speak / type", key="voice_q")
    if st.button("Answer me") and vq.strip():
        with st.spinner("LEARNI is thinking…"):
            ans = ai_response(vq, profile)
        st.markdown(ans)
        st.components.v1.html(
            "<script>var u=new SpeechSynthesisUtterance(" + json.dumps(ans[:600]) +
            ");u.pitch=1.15;speechSynthesis.speak(u);</script>", height=0)

with tabs[2]:
    topic = st.selectbox("NCERT topic", ["Class 10 Science Light", "Class 10 Maths Trigonometry",
                                         "Class 10 SST Nationalism in India", "Class 9 Science Motion",
                                         "Class 10 Science Carbon and its Compounds"])
    if st.button("Teach NCERT topic"):
        with st.spinner("Opening NCERT…"):
            st.markdown(ai_response("Teach NCERT " + topic + " with board exam points.", profile))

with tabs[3]:
    mood = st.selectbox("Mood today", ["Happy", "Neutral", "Sad", "Tired", "Confused", "Angry"])
    exam_result = st.text_input("Latest exam result", "")
    note = st.text_area("Note", "")
    submit_checkin = st.button("Save check-in")
    if submit_checkin:
        log_checkin(student_id, mood, exam_result, note)
        save_student(student_id, **{k: profile.get(k, "") for k in
                     ["name","grade","language","country_accent","style","voice","subjects","weak_topics","pace"]},
                     mood=mood)
        st.success("Check-in saved. Your next lesson can adapt to your pace.")

# Teacher choices and whiteboard
with tabs[4]:
    st.subheader("🧑‍🏫 Teacher preferences")
    st.write(f"**Language:** {profile.get('language','English')}  |  **Accent preference:** {profile.get('country_accent') or 'Not specified'}")
    st.write(f"**Style:** {profile.get('style','Friendly')}  |  **Voice:** {profile.get('voice','Default')}")
    st.info("Change these settings in the sidebar profile. 50+ language choices and natural local accents require compatible speech providers; this starter includes a smaller language selector.")
    st.markdown("#### Whiteboard")
    st.caption("Draw or write your working. This is a local interactive board, not yet synchronised with a live video call.")
    try:
        from streamlit_drawable_canvas import st_canvas
        canvas = st_canvas(stroke_width=3, stroke_color="#2563eb",
                           background_color="#ffffff", height=350, width=700,
                           drawing_mode="freedraw", key="learniverse_canvas", return_image_data=True)
        if canvas.image_data is not None:
            st.caption("Your drawing is visible above. Saving and AI interpretation can be added as a next step.")
    except ImportError:
        st.warning("Install streamlit-drawable-canvas to enable the whiteboard.")

# Photo question
with tabs[5]:
    st.subheader("📷 Ask from a photo")
    st.write("Upload a clear picture of a textbook or worksheet question.")
    photo = st.file_uploader("Choose an image", type=["png","jpg","jpeg"], key="photo_tab")
    photo_prompt = st.text_area("What should the teacher do?", "Explain the question step by step in simple language.")
    if photo and st.button("Solve photo question"):
        with st.spinner("Reading the photo…"):
            result = ai_response(photo_prompt, profile, image_bytes=photo.getvalue(), image_type=photo.type)
        st.markdown(result)

st.divider()
st.caption("LEARNIVERSE V1 starter • No advertisements are included in this app. This is a prototype, not a substitute for a qualified teacher.")
