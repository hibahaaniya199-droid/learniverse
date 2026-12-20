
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
        "You are LEARNI, a warm human teacher in LEARNIVERSE. Teach anything to anyone. "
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
