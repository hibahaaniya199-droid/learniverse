import os
import json
import base64
import urllib.request
import streamlit as st
from streamlit_drawable_canvas import st_canvas

# ------------------ KEYS ------------------
def get_key(name):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.environ.get(name, "")

TAVILY_KEY = get_key("TAVILY_API_KEY")
GROQ_KEY = get_key("GROQ_API_KEY")

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="LEARNIVERSE V2", page_icon="🎓", layout="wide")
st.title("🎓 LEARNIVERSE V2")
st.caption("One teacher for every grade and language.")

# ------------------ STORAGE ------------------
if "students" not in st.session_state:
    st.session_state.students = {}
if "checkins" not in st.session_state:
    st.session_state.checkins = []

def save_student(student_id, **fields):
    st.session_state.students.setdefault(student_id, {}).update(fields)

def log_checkin(student_id, mood, exam_result, note):
    st.session_state.checkins.append(
        {"student": student_id, "mood": mood, "exam_result": exam_result, "note": note}
    )

# ------------------ TAVILY SEARCH ------------------
def tavily_facts(query):
    if not TAVILY_KEY:
        return ""
    try:
        payload = json.dumps({
            "api_key": TAVILY_KEY,
            "query": query,
            "search_depth": "advanced",
            "max_results": 3,
            "include_answer": True
        }).encode()

        req = urllib.request.Request(
            "https://api.tavily.com/search",
            data=payload,
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode())

        text = (data.get("answer") or "") + " "
        for item in data.get("results", [])[:2]:
            text += (item.get("content") or "")[:500] + " "

        return text.strip()

    except Exception:
        return ""

# ------------------ AI RESPONSE ------------------
def clean(text):
    return text.replace("$", "").replace("\\", " ").replace("*", "").replace("#", "")

def ai_response(prompt, profile, image_bytes=None, image_type=None):
    if not GROQ_KEY:
        return "Groq key missing."

    facts = "" if image_bytes else tavily_facts(prompt)

    system_prompt = (
        "You are LEARNI, a warm human teacher. "
        f"Student grade: {profile.get('grade')}. Language: {profile.get('language')}. "
        f"Style: {profile.get('style')}. Pace: {profile.get('pace')}. "
        f"Weak topics: {profile.get('weak_topics')}. "
        "Use real-life examples first. No LaTeX or markdown."
    )

    if image_bytes:
        b64 = base64.b64encode(image_bytes).decode()
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:{image_type};base64,{b64}"}}
            ]}
        ]
        model = "meta-llama/llama-4-scout-17b-16e-instruct"
    else:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt + ("\nFacts: " + facts[:1500] if facts else "")}
        ]
        model = "llama-3.3-70b-versatile"

    try:
        payload = json.dumps({
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 1200
        }).encode()

        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + GROQ_KEY}
        )

        with urllib.request.urlopen(req, timeout=40) as r:
            answer = json.loads(r.read().decode())["choices"][0]["message"]["content"]

        return clean(answer)

    except Exception as e:
        return f"Connection problem: {e}"

# ------------------ SIDEBAR PROFILE ------------------
with st.sidebar:
    st.header("Student Profile")
    student_id = st.text_input("Student ID", "student1")

    profile = {
        "name": st.text_input("Name", ""),
        "grade": st.selectbox("Grade", [f"Grade {i}" for i in range(1, 13)] + ["College", "Adult"]),
        "language": st.selectbox("Language", ["English", "Hindi", "Telugu", "Tamil", "Kannada", "Malayalam", "Bengali", "Marathi", "Urdu"]),
        "country_accent": st.text_input("Accent", "India"),
        "style": st.selectbox("Style", ["Friendly", "Strict", "Funny", "Calm"]),
        "voice": st.selectbox("Voice", ["Female", "Male", "Default"]),
        "subjects": st.text_input("Subjects", ""),
        "weak_topics": st.text_input("Weak topics", ""),
        "pace": st.selectbox("Pace", ["Slow", "Normal", "Fast"]),
    }

    st.divider()
    st.write("Tavily:", "Connected" if TAVILY_KEY else "Missing")
    st.write("Groq:", "Connected" if GROQ_KEY else "Missing")

# ------------------ TABS ------------------
tabs = st.tabs(["Ask", "Voice", "NCERT", "Check-in", "Whiteboard", "Photo"])

# ASK TAB
with tabs[0]:
    q = st.text_area("Ask anything")
    if st.button("Teach me") and q.strip():
        st.markdown(ai_response(q, profile))

# VOICE TAB
with tabs[1]:
    vq = st.text_input("Speak / type")
    if st.button("Answer me") and vq.strip():
        ans = ai_response(vq, profile)
        st.markdown(ans)

# NCERT TAB
with tabs[2]:
    topic = st.selectbox("NCERT topic", ["Class 10 Science Light", "Class 10 Maths Trigonometry"])
    if st.button("Teach NCERT"):
        st.markdown(ai_response("Teach NCERT " + topic, profile))

# CHECK-IN TAB
with tabs[3]:
    mood = st.selectbox("Mood", ["Happy", "Neutral", "Sad", "Tired"])
    exam_result = st.text_input("Exam result")
    note = st.text_area("Note")
    if st.button("Save"):
        log_checkin(student_id, mood, exam_result, note)
        save_student(student_id, **profile, mood=mood)
        st.success("Saved.")

# WHITEBOARD TAB
with tabs[4]:
    st.subheader("Whiteboard")
    canvas = st_canvas(stroke_width=3, stroke_color="#2563eb",
                       background_color="#ffffff", height=350, width=700,
                       drawing_mode="freedraw", key="canvas")

# PHOTO TAB
with tabs[5]:
    photo = st.file_uploader("Upload photo", type=["png", "jpg", "jpeg"])
    prompt = st.text_area("Instruction", "Explain step by step.")
    if photo and st.button("Solve"):
        st.markdown(ai_response(prompt, profile, image_bytes=photo.getvalue(), image_type=photo.type))
