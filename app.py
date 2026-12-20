# =============================================================================
# LEARNIVERSE AI — Humanoid AI Robot Tutor + First-Run Welcome & Syllabus Path
# Copy-Paste Single-File Streamlit App
#
# What's new in this version:
#   1. FIRST-RUN WELCOME POPUP / ONBOARDING SCREEN:
#      Appears automatically before the app opens. Asks for Name, Class (1–12,
#      College, Adult), Board (NCERT/CBSE, ICSE, State, College), Language (52),
#      and Teacher Style — then automatically builds your exact Syllabus!
#   2. HUMAN AI ROBOT TEACHER (no owl!):
#      Futuristic humanoid AI teacher avatar with glowing eyes, blinking,
#      talking lip-sync mouth, head-nod/wave animation, mood-reactive aura,
#      and voice readout synced to your chosen language.
#   3. FULL SYLLABUS-DRIVEN DUOLINGO PATH:
#      Every chapter from your Class + Board appears as a subject-wise
#      clickable learning path with XP, 🔥 Streak, ❤️ Hearts, 💎 Gems,
#      Leagues, Daily Quests, Sound FX, and Confetti!
#   4. Keeps ALL features: Type/Voice/Video, Photo Vision, Whisper Mic,
#      Live Whiteboard Checker, Exam Mode, Memory Cards, Daily Check-In,
#      Persistent SQLite Memory, Free(10/day)/Premium, NO exposed API keys.
#
# Run:
#   pip install streamlit streamlit-drawable-canvas Pillow
#   Set GROQ_API_KEY (required) and TAVILY_API_KEY (optional)
#   streamlit run app.py
# =============================================================================

from __future__ import annotations

import base64
import datetime as dt
import io
import json
import math
import os
import re
import sqlite3
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st
import streamlit.components.v1 as components

# -----------------------------------------------------------------------------
# PAGE CONFIG & MODERN UI THEME
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="LEARNIVERSE AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Nunito', 'Segoe UI', system-ui, sans-serif; }
    .block-container { padding-top: 0.9rem; padding-bottom: 2.5rem; max-width: 1180px; }

    /* First-Run Welcome Screen Card */
    .lv-welcome-hero {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 52%, #0d9488 100%);
        color: #f8fafc; border-radius: 26px; padding: 26px 28px;
        margin-bottom: 18px; box-shadow: 0 14px 36px rgba(15, 23, 42, 0.25);
        border: 2px solid rgba(56, 189, 248, 0.35);
    }
    .lv-welcome-hero h1 { margin: 0; font-size: 2.05rem; font-weight: 900; letter-spacing: -0.02em; }
    .lv-welcome-hero p { margin: 6px 0 0; font-size: 1.02rem; opacity: 0.92; }

    /* Top Gamification HUD */
    .lv-hud {
        display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
        gap: 10px; background: #ffffff; border: 2px solid #e2e8f0;
        border-radius: 18px; padding: 10px 16px; margin-bottom: 14px;
        box-shadow: 0 4px 0 #e2e8f0;
    }
    .lv-hud-brand {
        font-weight: 900; font-size: 1.2rem; color: #0f172a;
        display: flex; align-items: center; gap: 8px;
    }
    .lv-stats { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .lv-stat {
        display: inline-flex; align-items: center; gap: 5px;
        padding: 4px 11px; border-radius: 14px; font-weight: 800; font-size: 0.9rem;
        border: 2px solid #e2e8f0; background: #f8fafc;
    }
    .lv-streak { color: #ea580c; border-color: #fed7aa; background: #fff7ed; }
    .lv-xp     { color: #0284c7; border-color: #bae6fd; background: #f0f9ff; }
    .lv-gems   { color: #9333ea; border-color: #e9d5ff; background: #faf5ff; }
    .lv-hearts { color: #e11d48; border-color: #fecdd3; background: #fff1f2; }
    .lv-league { color: #16a34a; border-color: #bbf7d0; background: #f0fdf4; }

    /* Tactile 3D Buttons */
    .stButton > button {
        border-radius: 14px !important; font-weight: 800 !important;
        border: 2px solid #cbd5e1 !important; box-shadow: 0 4px 0 #cbd5e1 !important;
        transition: transform 0.08s ease, box-shadow 0.08s ease !important;
    }
    .stButton > button:active { transform: translateY(3px) !important; box-shadow: 0 1px 0 #cbd5e1 !important; }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #22c55e, #16a34a) !important;
        border-color: #15803d !important; box-shadow: 0 4px 0 #15803d !important;
        color: #ffffff !important;
    }

    .lv-subject-banner {
        background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%);
        color: #fff; border-radius: 16px; padding: 12px 16px;
        margin: 10px 0 8px; box-shadow: 0 4px 0 #1d4ed8; font-weight: 900;
    }
    .lv-quest-card {
        background: #fff; border: 2px solid #e2e8f0; border-radius: 16px;
        padding: 12px 14px; margin-bottom: 10px; box-shadow: 0 3px 0 #e2e8f0;
    }
    .lv-xp-bg { height: 11px; background: #e2e8f0; border-radius: 999px; overflow: hidden; margin-top: 6px; }
    .lv-xp-fill { height: 100%; background: linear-gradient(90deg, #06b6d4, #22c55e); border-radius: 999px; }
    .lv-correct {
        background: #dcfce7; color: #166534; border: 2px solid #22c55e;
        border-radius: 14px; padding: 11px 15px; font-weight: 800; margin: 10px 0;
    }
    .lv-wrong {
        background: #ffe4e6; color: #9f1239; border: 2px solid #f43f5e;
        border-radius: 14px; padding: 11px 15px; font-weight: 800; margin: 10px 0;
    }
    .lv-board {
        background: #0f172a; color: #f1f5f9; border: 4px solid #334155;
        border-radius: 16px; padding: 14px 16px; font-family: "Courier New", monospace;
        line-height: 1.65; white-space: pre-wrap;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# CONSTANTS: 52 LANGUAGES, GRADES, BOARDS & REAL SYLLABUS DATABASE
# -----------------------------------------------------------------------------
LANGUAGES: Dict[str, str] = {
    "English (India)": "en-IN", "English (US)": "en-US", "English (UK)": "en-GB",
    "Hindi": "hi-IN", "Hinglish": "hi-IN", "Telugu": "te-IN", "Tamil": "ta-IN",
    "Kannada": "kn-IN", "Malayalam": "ml-IN", "Bengali": "bn-IN", "Marathi": "mr-IN",
    "Gujarati": "gu-IN", "Punjabi": "pa-IN", "Odia": "or-IN", "Assamese": "as-IN",
    "Urdu": "ur-IN", "Sanskrit": "sa-IN", "Nepali": "ne-NP", "Kashmiri": "ks-IN",
    "Konkani": "kok-IN", "Maithili": "mai-IN", "Sindhi": "sd-IN", "Manipuri": "mni-IN",
    "Dogri": "doi-IN", "Spanish": "es-ES", "French": "fr-FR", "German": "de-DE",
    "Italian": "it-IT", "Portuguese": "pt-BR", "Dutch": "nl-NL", "Russian": "ru-RU",
    "Ukrainian": "uk-UA", "Polish": "pl-PL", "Czech": "cs-CZ", "Slovak": "sk-SK",
    "Romanian": "ro-RO", "Greek": "el-GR", "Turkish": "tr-TR", "Arabic": "ar-SA",
    "Persian": "fa-IR", "Hebrew": "he-IL", "Swahili": "sw-KE",
    "Chinese (Simplified)": "zh-CN", "Chinese (Traditional)": "zh-TW",
    "Japanese": "ja-JP", "Korean": "ko-KR", "Thai": "th-TH", "Vietnamese": "vi-VN",
    "Indonesian": "id-ID", "Malay": "ms-MY", "Filipino (Tagalog)": "fil-PH",
    "Swedish": "sv-SE",
}

GRADES = [f"Class {i}" for i in range(1, 13)] + ["College / Degree", "Adult / Self-Learner"]
BOARDS = ["NCERT / CBSE", "ICSE", "State Board (India)", "IB / IGCSE", "College / University"]

# Structured default syllabus mapped by Class (exact chapters per subject)
DEFAULT_SYLLABUS: Dict[str, Dict[str, List[str]]] = {
    "Class 1": {
        "Maths": ["Shapes and Space", "Numbers 1 to 20", "Addition & Subtraction", "Measurement", "Time & Money"],
        "English": ["Alphabet & Phonics", "Simple Words & Rhymes", "Naming Words (Nouns)", "Action Words (Verbs)", "Short Stories"],
        "EVS": ["My Body", "My Family & Home", "Plants Around Us", "Animals Around Us", "Good Habits"],
    },
    "Class 2": {
        "Maths": ["Counting in Groups", "Place Value (Tens & Ones)", "Addition with Carry", "Subtraction", "Patterns & Shapes"],
        "English": ["Sentence Building", "Singular & Plural", "Opposites", "Prepositions", "Reading Comprehension"],
        "EVS": ["Sense Organs", "Food & Health", "Water & Air", "Seasons", "Means of Transport"],
    },
    "Class 3": {
        "Maths": ["Numbers up to 1000", "Multiplication Tables", "Division Basics", "Fractions Intro", "Clock & Calendar"],
        "English": ["Parts of Speech", "Tenses Intro", "Pronouns", "Adjectives", "Paragraph Writing"],
        "EVS": ["Living & Non-Living", "Parts of a Plant", "Birds & Insects", "Water Cycle", "Maps & Directions"],
    },
    "Class 4": {
        "Maths": ["Large Numbers", "Factors & Multiples", "Fractions & Decimals", "Perimeter & Area", "Data Handling"],
        "English": ["Subject & Predicate", "Verb Tenses", "Adverbs", "Conjunctions", "Letter Writing"],
        "EVS": ["Digestion & Teeth", "Adaptations in Animals", "States of Matter", "Force & Work", "Solar System"],
    },
    "Class 5": {
        "Maths": ["LCM & HCF", "Fractions Operations", "Decimals & Percentages", "Area & Volume", "Angles & Symmetry"],
        "English": ["Active & Passive Intro", "Direct Speech Intro", "Vocabulary & Idioms", "Essay Writing", "Story Comprehension"],
        "EVS": ["Skeletal & Nervous System", "Photosynthesis", "Simple Machines", "Rocks & Soil", "Environment & Pollution"],
    },
    "Class 6": {
        "Maths": ["Knowing Our Numbers", "Whole Numbers", "Playing with Numbers", "Integers", "Fractions", "Algebra Intro", "Ratio & Proportion"],
        "Science": ["Components of Food", "Sorting Materials", "Motion & Measurement", "Light, Shadows & Reflections", "Electricity & Circuits", "Magnets"],
        "Social Studies": ["What, Where, How & When", "The Earth in the Solar System", "Diversity & Government", "Maps & Motions of the Earth"],
        "English": ["Grammar Essentials", "Reading Unseen Passages", "Notice & Diary Writing", "Prose & Poetry"],
    },
    "Class 7": {
        "Maths": ["Integers", "Fractions & Decimals", "Simple Equations", "Lines & Angles", "Triangles & Properties", "Perimeter & Area", "Algebraic Expressions"],
        "Science": ["Nutrition in Plants", "Heat & Temperature", "Acids, Bases & Salts", "Physical & Chemical Changes", "Respiration", "Motion & Time", "Electric Current"],
        "Social Studies": ["Tracing Changes in History", "Delhi Sultans & Mughals", "Environment & Inside Our Earth", "Democracy & Equality"],
        "English": ["Tenses Mastery", "Active & Passive Voice", "Formal Letters", "Prose & Poetry"],
    },
    "Class 8": {
        "Maths": ["Rational Numbers", "Linear Equations", "Understanding Quadrilaterals", "Squares & Cubes", "Algebraic Expressions", "Mensuration", "Factorisation"],
        "Science": ["Crop Production", "Microorganisms", "Coal & Petroleum", "Force & Pressure", "Friction", "Sound", "Light", "Chemical Effects of Current"],
        "Social Studies": ["Modern India & 1857 Revolt", "Resources & Agriculture", "Indian Constitution", "Judiciary & Law"],
        "English": ["Reported Speech", "Clauses & Modals", "Article & Story Writing", "Literature Analysis"],
    },
    "Class 9": {
        "Maths": ["Number Systems", "Polynomials", "Coordinate Geometry", "Linear Equations in Two Variables", "Lines & Angles", "Triangles", "Circles", "Surface Areas & Volumes"],
        "Science": ["Matter in Our Surroundings", "Atoms & Molecules", "Fundamental Unit of Life", "Motion", "Force & Laws of Motion", "Gravitation", "Work & Energy", "Sound"],
        "Social Studies": ["The French Revolution", "Nazism & Rise of Hitler", "India: Size & Location", "Physical Features of India", "What is Democracy?", "People as Resource"],
        "English": ["Beehive Prose & Poetry", "Grammar Gap Filling", "Descriptive Writing", "Reading Comprehension"],
    },
    "Class 10": {
        "Maths": ["Real Numbers", "Polynomials", "Quadratic Equations", "Arithmetic Progressions", "Triangles", "Coordinate Geometry", "Introduction to Trigonometry", "Statistics & Probability"],
        "Science": ["Chemical Reactions & Equations", "Acids, Bases & Salts", "Metals & Non-Metals", "Carbon & its Compounds", "Life Processes", "Light: Reflection & Refraction", "Electricity", "Magnetic Effects of Current"],
        "Social Studies": ["Rise of Nationalism in Europe", "Nationalism in India", "Resources & Development", "Power Sharing & Federalism", "Money & Credit"],
        "English": ["First Flight Literature", "Tenses & Modals", "Analytical Paragraph & Formal Letter", "Unseen Passages"],
    },
    "Class 11": {
        "Physics": ["Units & Measurements", "Motion in a Straight Line", "Laws of Motion", "Work, Energy & Power", "Rotational Motion", "Gravitation", "Thermodynamics"],
        "Chemistry": ["Basic Concepts & Mole", "Structure of Atom", "Chemical Bonding", "Thermodynamics", "Equilibrium", "Organic Chemistry Basics"],
        "Mathematics": ["Sets, Relations & Functions", "Trigonometric Functions", "Complex Numbers", "Permutations & Combinations", "Binomial Theorem", "Limits & Derivatives"],
        "Biology": ["The Living World", "Cell: The Unit of Life", "Biomolecules", "Photosynthesis in Higher Plants", "Respiration & Circulation"],
    },
    "Class 12": {
        "Physics": ["Electrostatics", "Current Electricity", "Magnetism & Matter", "Electromagnetic Induction", "Ray & Wave Optics", "Dual Nature & Atoms", "Semiconductors"],
        "Chemistry": ["Solutions", "Electrochemistry", "Chemical Kinetics", "Coordination Compounds", "Aldehydes, Ketones & Acids", "Biomolecules"],
        "Mathematics": ["Relations & Functions", "Matrices & Determinants", "Continuity & Differentiability", "Integrals", "Differential Equations", "Vectors & 3D Geometry", "Probability"],
        "Biology": ["Reproduction", "Principles of Inheritance", "Molecular Basis of Inheritance", "Biotechnology", "Ecosystem & Biodiversity"],
    },
    "College / Degree": {
        "Computer Science": ["Python & OOP", "Data Structures & Algorithms", "DBMS & SQL", "Operating Systems", "Computer Networks"],
        "Core Skills": ["Aptitude & Reasoning", "Technical Communication", "Statistics & Probability", "Machine Learning Basics"],
        "Finance & Career": ["Resume & Interviews", "Financial Literacy", "Compound Interest & Investing", "Project Management"],
    },
    "Adult / Self-Learner": {
        "Tech & AI": ["Python from Scratch", "Prompt Engineering & AI Tools", "Web Development Basics", "Excel & Data Analysis"],
        "Life & Money": ["Personal Budgeting", "Investing Fundamentals", "Time Management", "Effective English Speaking"],
    },
}

FREE_DAILY_LIMIT = 10
MAX_HEARTS = 5
DAILY_XP_GOAL = 50
DB_PATH = os.environ.get("LEARNIVERSE_DB", "learniverse_human_ai.db")
TEXT_MODEL = "llama-3.3-70b-versatile"
VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
WHISPER_MODEL = "whisper-large-v3-turbo"


def get_key(name: str) -> str:
    try:
        if name in st.secrets:
            return str(st.secrets[name]).strip()
    except Exception:
        pass
    return os.environ.get(name, "").strip()


GROQ_KEY = get_key("GROQ_API_KEY")
TAVILY_KEY = get_key("TAVILY_API_KEY")


def compute_league(xp: int) -> Tuple[str, str]:
    if xp >= 1500: return "Diamond", "💎"
    if xp >= 800:  return "Sapphire", "🔷"
    if xp >= 400:  return "Gold", "🥇"
    if xp >= 150:  return "Silver", "🥈"
    return "Bronze", "🥉"


def compute_level(xp: int) -> Tuple[int, int, int]:
    return int(math.floor(xp / 100)) + 1, xp % 100, 100


# -----------------------------------------------------------------------------
# PERSISTENT SQLITE DATABASE
# -----------------------------------------------------------------------------
def db_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with db_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                onboarded INTEGER DEFAULT 0,
                name TEXT DEFAULT '',
                grade TEXT DEFAULT 'Class 10',
                board TEXT DEFAULT 'NCERT / CBSE',
                language TEXT DEFAULT 'English (India)',
                country_accent TEXT DEFAULT 'India',
                style TEXT DEFAULT 'Friendly',
                voice TEXT DEFAULT 'Female',
                weak_topics TEXT DEFAULT '',
                pace TEXT DEFAULT 'Normal',
                answer_mode TEXT DEFAULT 'Text + Voice',
                plan TEXT DEFAULT 'Free',
                last_topic TEXT DEFAULT '',
                last_mistake TEXT DEFAULT '',
                current_mood TEXT DEFAULT 'Neutral',
                syllabus_json TEXT DEFAULT '{}',
                xp INTEGER DEFAULT 0,
                gems INTEGER DEFAULT 50,
                hearts INTEGER DEFAULT 5,
                streak INTEGER DEFAULT 0,
                last_study_date TEXT DEFAULT '',
                daily_xp INTEGER DEFAULT 0,
                daily_xp_date TEXT DEFAULT '',
                daily_lessons INTEGER DEFAULT 0,
                daily_checkin_done INTEGER DEFAULT 0,
                completed_nodes TEXT DEFAULT '[]',
                sound_fx INTEGER DEFAULT 1,
                updated_at TEXT
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT, mode TEXT, role TEXT, content TEXT, topic TEXT DEFAULT '', created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT, mood TEXT, energy TEXT, understood_yesterday TEXT,
                exam_result TEXT, note TEXT, teacher_reply TEXT, created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT, topic TEXT, grade TEXT, score INTEGER, total INTEGER,
                percentage REAL, feedback TEXT, created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS flashcards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT, topic TEXT, front TEXT, back TEXT, mnemonic TEXT DEFAULT '',
                mastery INTEGER DEFAULT 0, created_at TEXT, last_reviewed TEXT
            );
            CREATE TABLE IF NOT EXISTS usage_daily (
                student_id TEXT, usage_date TEXT, count INTEGER DEFAULT 0,
                PRIMARY KEY (student_id, usage_date)
            );
            """
        )


def now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def today_str() -> str:
    return dt.date.today().isoformat()


def default_student(student_id: str) -> Dict[str, Any]:
    return {
        "student_id": student_id, "onboarded": 0, "name": "",
        "grade": "Class 10", "board": "NCERT / CBSE", "language": "English (India)",
        "country_accent": "India", "style": "Friendly", "voice": "Female",
        "weak_topics": "", "pace": "Normal", "answer_mode": "Text + Voice",
        "plan": "Free", "last_topic": "", "last_mistake": "", "current_mood": "Neutral",
        "syllabus_json": "{}", "xp": 0, "gems": 50, "hearts": MAX_HEARTS,
        "streak": 0, "last_study_date": "", "daily_xp": 0, "daily_xp_date": today_str(),
        "daily_lessons": 0, "daily_checkin_done": 0, "completed_nodes": "[]", "sound_fx": 1,
    }


def load_student(student_id: str) -> Dict[str, Any]:
    with db_conn() as conn:
        row = conn.execute("SELECT * FROM students WHERE student_id=?", (student_id,)).fetchone()
    if not row:
        return default_student(student_id)
    d = dict(row)
    if d.get("daily_xp_date") != today_str():
        d["daily_xp"] = 0
        d["daily_lessons"] = 0
        d["daily_checkin_done"] = 0
        d["daily_xp_date"] = today_str()
        upsert_student(student_id, daily_xp=0, daily_lessons=0, daily_checkin_done=0, daily_xp_date=today_str())
    return d


def upsert_student(student_id: str, **fields: Any) -> None:
    with db_conn() as conn:
        row = conn.execute("SELECT * FROM students WHERE student_id=?", (student_id,)).fetchone()
    existing = dict(row) if row else default_student(student_id)
    existing.update(fields)
    existing["student_id"] = student_id
    existing["updated_at"] = now_iso()
    cols = [
        "student_id", "onboarded", "name", "grade", "board", "language",
        "country_accent", "style", "voice", "weak_topics", "pace", "answer_mode",
        "plan", "last_topic", "last_mistake", "current_mood", "syllabus_json",
        "xp", "gems", "hearts", "streak", "last_study_date", "daily_xp",
        "daily_xp_date", "daily_lessons", "daily_checkin_done", "completed_nodes",
        "sound_fx", "updated_at",
    ]
    ph = ",".join("?" for _ in cols)
    upd = ",".join(f"{c}=excluded.{c}" for c in cols if c != "student_id")
    with db_conn() as conn:
        conn.execute(
            f"INSERT INTO students ({','.join(cols)}) VALUES ({ph}) "
            f"ON CONFLICT(student_id) DO UPDATE SET {upd}",
            [existing.get(c) for c in cols],
        )


def get_student_syllabus(s: Dict[str, Any]) -> Dict[str, List[str]]:
    try:
        parsed = json.loads(s.get("syllabus_json") or "{}")
        if isinstance(parsed, dict) and parsed:
            return parsed
    except Exception:
        pass
    return DEFAULT_SYLLABUS.get(s.get("grade", "Class 10"), DEFAULT_SYLLABUS["Class 10"])


def award_reward(student_id: str, xp_gain: int = 10, gems_gain: int = 0, complete_lesson: bool = False) -> None:
    s = load_student(student_id)
    today = today_str()
    yesterday = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    streak = int(s.get("streak", 0))
    if s.get("last_study_date") != today:
        streak = (streak + 1) if s.get("last_study_date") == yesterday else 1
    upsert_student(
        student_id,
        xp=int(s.get("xp", 0)) + xp_gain,
        gems=int(s.get("gems", 50)) + gems_gain,
        daily_xp=int(s.get("daily_xp", 0)) + xp_gain,
        daily_xp_date=today,
        daily_lessons=int(s.get("daily_lessons", 0)) + (1 if complete_lesson else 0),
        streak=streak,
        last_study_date=today,
    )


def lose_heart(student_id: str) -> None:
    s = load_student(student_id)
    upsert_student(student_id, hearts=max(0, int(s.get("hearts", MAX_HEARTS)) - 1))


def refill_hearts(student_id: str, gem_cost: int = 20) -> bool:
    s = load_student(student_id)
    if int(s.get("gems", 0)) < gem_cost:
        return False
    upsert_student(student_id, hearts=MAX_HEARTS, gems=int(s.get("gems", 0)) - gem_cost)
    return True


def get_completed_nodes(student_id: str) -> List[str]:
    try:
        return list(json.loads(load_student(student_id).get("completed_nodes") or "[]"))
    except Exception:
        return []


def mark_node_completed(student_id: str, node_id: str) -> None:
    done = get_completed_nodes(student_id)
    if node_id not in done:
        done.append(node_id)
        upsert_student(student_id, completed_nodes=json.dumps(done))


def save_message(student_id: str, mode: str, role: str, content: str, topic: str = "") -> None:
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO messages (student_id, mode, role, content, topic, created_at) VALUES (?,?,?,?,?,?)",
            (student_id, mode, role, content, topic, now_iso()),
        )


def get_recent_messages(student_id: str, limit: int = 12) -> List[Dict[str, Any]]:
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT mode, role, content, topic, created_at FROM messages WHERE student_id=? ORDER BY id DESC LIMIT ?",
            (student_id, limit),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]


def clear_chat(student_id: str) -> None:
    with db_conn() as conn:
        conn.execute("DELETE FROM messages WHERE student_id=?", (student_id,))


def save_checkin(student_id: str, mood: str, energy: str, understood: str, exam_result: str, note: str, reply: str) -> None:
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO checkins (student_id, mood, energy, understood_yesterday, exam_result, note, teacher_reply, created_at) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (student_id, mood, energy, understood, exam_result, note, reply, now_iso()),
        )
    upsert_student(student_id, current_mood=mood, daily_checkin_done=1)


def get_checkins(student_id: str, limit: int = 6) -> List[Dict[str, Any]]:
    with db_conn() as conn:
        rows = conn.execute("SELECT * FROM checkins WHERE student_id=? ORDER BY id DESC LIMIT ?", (student_id, limit)).fetchall()
    return [dict(r) for r in rows]


def save_exam(student_id: str, topic: str, grade: str, score: int, total: int, feedback: str) -> None:
    pct = round((score / total) * 100, 1) if total > 0 else 0.0
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO exams (student_id, topic, grade, score, total, percentage, feedback, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (student_id, topic, grade, score, total, pct, feedback, now_iso()),
        )


def get_exams(student_id: str, limit: int = 6) -> List[Dict[str, Any]]:
    with db_conn() as conn:
        rows = conn.execute("SELECT * FROM exams WHERE student_id=? ORDER BY id DESC LIMIT ?", (student_id, limit)).fetchall()
    return [dict(r) for r in rows]


def add_flashcards(student_id: str, topic: str, cards: List[Dict[str, str]]) -> None:
    ts = now_iso()
    with db_conn() as conn:
        for c in cards:
            f, b, m = str(c.get("front", "")).strip(), str(c.get("back", "")).strip(), str(c.get("mnemonic", "")).strip()
            if f and b:
                conn.execute(
                    "INSERT INTO flashcards (student_id, topic, front, back, mnemonic, mastery, created_at, last_reviewed) "
                    "VALUES (?,?,?,?,?,0,?,?)",
                    (student_id, topic, f, b, m, ts, ts),
                )


def get_flashcards(student_id: str, limit: int = 40) -> List[Dict[str, Any]]:
    with db_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM flashcards WHERE student_id=? ORDER BY mastery ASC, id DESC LIMIT ?",
            (student_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def update_flashcard_mastery(card_id: int, delta: int) -> None:
    with db_conn() as conn:
        conn.execute("UPDATE flashcards SET mastery=MAX(0, MIN(5, mastery+?)), last_reviewed=? WHERE id=?", (delta, now_iso(), card_id))


def delete_flashcard(card_id: int) -> None:
    with db_conn() as conn:
        conn.execute("DELETE FROM flashcards WHERE id=?", (card_id,))


def get_daily_usage(student_id: str) -> int:
    with db_conn() as conn:
        row = conn.execute("SELECT count FROM usage_daily WHERE student_id=? AND usage_date=?", (student_id, today_str())).fetchone()
    return int(row["count"]) if row else 0


def increment_daily_usage(student_id: str) -> int:
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO usage_daily (student_id, usage_date, count) VALUES (?,?,1) "
            "ON CONFLICT(student_id, usage_date) DO UPDATE SET count=count+1",
            (student_id, today_str()),
        )
    return get_daily_usage(student_id)


def can_use_ai(student_id: str, plan: str) -> Tuple[bool, int]:
    used = get_daily_usage(student_id)
    return (True, used) if plan == "Premium" else (used < FREE_DAILY_LIMIT, used)


def append_weak_topic(student_id: str, topic: str) -> None:
    s = load_student(student_id)
    items = [t.strip() for t in (s.get("weak_topics") or "").split(",") if t.strip()]
    if topic.strip() and topic.strip().lower() not in [t.lower() for t in items]:
        items.append(topic.strip())
        upsert_student(student_id, weak_topics=", ".join(items[-8:]))


# -----------------------------------------------------------------------------
# SOUND EFFECTS & HUMAN AI ROBOT AVATAR (NO OWL, NO EXTERNAL GLB, NO KEY LEAK!)
# -----------------------------------------------------------------------------
def play_sound_fx(kind: str, enabled: bool = True) -> None:
    if not enabled:
        return
    js_map = {
        "correct": "[[523.25,0.0,0.08],[659.25,0.07,0.11],[783.99,0.14,0.18]]",
        "wrong":   "[[230,0.0,0.14],[180,0.11,0.22]]",
        "levelup": "[[523.25,0.0,0.09],[659.25,0.08,0.09],[783.99,0.16,0.09],[1046.5,0.24,0.34]]",
    }
    notes = js_map.get(kind, js_map["correct"])
    components.html(
        f"""<script>try{{const ctx=new(window.AudioContext||window.webkitAudioContext)();
        {notes}.forEach(([f,s,d])=>{{const o=ctx.createOscillator(),g=ctx.createGain();
        o.type='{'sawtooth' if kind=='wrong' else 'triangle'}';o.frequency.value=f;
        g.gain.setValueAtTime(0.001,ctx.currentTime+s);
        g.gain.exponentialRampToValueAtTime(0.13,ctx.currentTime+s+0.02);
        g.gain.exponentialRampToValueAtTime(0.001,ctx.currentTime+s+d);
        o.connect(g);g.connect(ctx.destination);o.start(ctx.currentTime+s);o.stop(ctx.currentTime+s+d+0.02);}});}}catch(e){{}}</script>""",
        height=0,
    )


def clean_text(text: str) -> str:
    text = text.replace("$", "").replace("\\", " ")
    text = re.sub(r"\*{1,3}", "", text)
    text = re.sub(r"#{1,6}\s*", "", text)
    return text.strip()


def render_human_ai_robot(
    caption: str,
    student_name: str = "",
    mood: str = "Neutral",
    lang_code: str = "en-IN",
    voice_gender: str = "Female",
    state: str = "idle",
    auto_speak: bool = False,
    height: int = 215,
) -> None:
    """
    Sleek futuristic Humanoid AI Robot teacher avatar (human silhouette, glowing
    visor eyes, blinking, speaking waveform mouth, chest core reactor, waving arm).
    """
    themes = {
        "celebrate": ("#22c55e", "#4ade80", "🎉 CELEBRATING YOUR WIN"),
        "encourage": ("#f59e0b", "#fbbf24", "💙 HERE TO HELP YOU"),
        "speaking":  ("#06b6d4", "#38bdf8", "🎙️ LEARNI AI • SPEAKING LIVE"),
        "welcome":   ("#06b6d4", "#a855f7", "🤖 LEARNI • YOUR HUMAN AI TEACHER"),
        "idle":      ("#06b6d4", "#22c55e", f"🤖 LEARNI AI • MOOD: {mood.upper()}"),
    }
    glow, accent, badge = themes.get(state, themes["idle"])
    arm_anim = "animation: wave 1.1s ease-in-out infinite alternate;" if state in ("welcome", "celebrate") else "animation: breathe 3.6s ease-in-out infinite;"
    mouth_anim = "animation: talkbar 0.28s ease-in-out infinite alternate;" if state == "speaking" else ""
    safe_cap = clean_text(caption or f"Hi {student_name or 'friend'}! I am LEARNI, your personal Human AI teacher.")[:390]

    components.html(
        f"""
        <style>
          body {{ margin: 0; font-family: 'Nunito', 'Segoe UI', sans-serif; background: transparent; }}
          .stage {{
            background: radial-gradient(circle at 20% 20%, #1e293b 0%, #0f172a 60%, #020617 100%);
            border: 2px solid {glow}; border-radius: 22px; padding: 14px 20px;
            display: flex; align-items: center; gap: 20px; flex-wrap: wrap;
            box-shadow: 0 0 28px rgba(6, 182, 212, 0.22); color: #f8fafc;
          }}
          .robot-box {{
            position: relative; width: 146px; height: 174px; flex-shrink: 0;
            display: flex; align-items: flex-end; justify-content: center;
          }}
          .halo {{
            position: absolute; top: 10px; left: 10px; width: 126px; height: 126px;
            border-radius: 999px; border: 2px dashed {glow}; opacity: 0.45;
            animation: spin 16s linear infinite;
          }}
          .bot-head {{ animation: nod 4.2s ease-in-out infinite; transform-origin: 70px 76px; }}
          .bot-eye {{ animation: blink 4.8s infinite; transform-origin: center; }}
          .bot-arm-r {{ {arm_anim} transform-origin: 104px 96px; }}
          .bot-mouth {{ {mouth_anim} transform-origin: 70px 64px; }}
          .core {{ animation: pulse 2s ease-in-out infinite; transform-origin: 70px 124px; }}
          .badge {{
            display: inline-block; font-size: 10.5px; font-weight: 900; letter-spacing: 0.08em;
            padding: 3px 10px; border-radius: 999px; background: rgba(6,182,212,0.18);
            border: 1px solid {glow}; color: {accent}; margin-bottom: 8px;
          }}
          .bubble {{
            background: rgba(255,255,255,0.96); color: #0f172a; border-radius: 16px;
            padding: 12px 15px; font-weight: 700; font-size: 14.5px; line-height: 1.5;
            border-left: 5px solid {glow};
          }}
          .btn-row {{ display: flex; gap: 8px; margin-top: 9px; align-items: center; }}
          .btn-say {{
            border: 0; border-radius: 999px; padding: 6px 14px; font-weight: 800;
            font-size: 12.5px; cursor: pointer; color: #020617;
            background: linear-gradient(135deg, {accent}, {glow});
          }}
          .btn-stop {{
            border: 1px solid #475569; background: transparent; color: #cbd5e1;
            border-radius: 999px; padding: 5px 12px; font-weight: 700; font-size: 12px; cursor: pointer;
          }}
          @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
          @keyframes nod {{ 0%,100% {{ transform: translateY(0px) rotate(0deg); }} 50% {{ transform: translateY(-2px) rotate(1.2deg); }} }}
          @keyframes blink {{ 0%,92%,100% {{ transform: scaleY(1); }} 95% {{ transform: scaleY(0.12); }} }}
          @keyframes wave {{ from {{ transform: rotate(-18deg); }} to {{ transform: rotate(-52deg); }} }}
          @keyframes breathe {{ 0%,100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2px); }} }}
          @keyframes talkbar {{ from {{ transform: scaleY(0.5); }} to {{ transform: scaleY(1.9); }} }}
          @keyframes pulse {{ 0%,100% {{ opacity: 0.7; }} 50% {{ opacity: 1; }} }}
        </style>
        <div class="stage">
          <div class="robot-box">
            <div class="halo"></div>
            <svg width="140" height="170" viewBox="0 0 140 170">
              <defs>
                <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stop-color="#f8fafc"/>
                  <stop offset="55%" stop-color="#cbd5e1"/>
                  <stop offset="100%" stop-color="#64748b"/>
                </linearGradient>
                <linearGradient id="visor" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="#0f172a"/>
                  <stop offset="100%" stop-color="#020617"/>
                </linearGradient>
              </defs>
              <!-- Left Arm -->
              <rect x="20" y="96" width="16" height="46" rx="8" fill="url(#metal)"/>
              <circle cx="28" cy="144" r="7" fill="#334155"/>
              <!-- Right Arm (waves during welcome/celebrate) -->
              <g class="bot-arm-r">
                <rect x="104" y="96" width="16" height="44" rx="8" fill="url(#metal)"/>
                <circle cx="112" cy="143" r="7.5" fill="{glow}"/>
              </g>
              <!-- Torso / Humanoid Shoulders -->
              <path d="M36 96 Q70 84 104 96 L98 158 Q70 166 42 158 Z" fill="url(#metal)"/>
              <rect x="50" y="106" width="40" height="36" rx="10" fill="#0f172a" stroke="#475569" stroke-width="1.5"/>
              <!-- Glowing AI Chest Reactor -->
              <circle class="core" cx="70" cy="124" r="10" fill="{glow}" opacity="0.28"/>
              <circle class="core" cx="70" cy="124" r="5.5" fill="{accent}"/>
              <!-- Neck -->
              <rect x="61" y="78" width="18" height="14" rx="4" fill="#334155"/>
              <!-- Humanoid Head -->
              <g class="bot-head">
                <!-- Ear Sensor Pods -->
                <rect x="33" y="42" width="7" height="20" rx="3.5" fill="{glow}"/>
                <rect x="100" y="42" width="7" height="20" rx="3.5" fill="{glow}"/>
                <!-- Smooth Humanoid Helmet / Face Shell -->
                <rect x="38" y="18" width="64" height="62" rx="28" fill="url(#metal)"/>
                <!-- Dark Glass Face Visor -->
                <rect x="44" y="31" width="52" height="39" rx="17" fill="url(#visor)" stroke="{glow}" stroke-width="1.8"/>
                <!-- Expressive Glowing Human Eyes -->
                <g class="bot-eye">
                  <ellipse cx="58" cy="48" rx="6.5" ry="5" fill="{accent}"/>
                  <ellipse cx="82" cy="48" rx="6.5" ry="5" fill="{accent}"/>
                  <circle cx="59.5" cy="46.5" r="1.8" fill="#ffffff"/>
                  <circle cx="83.5" cy="46.5" r="1.8" fill="#ffffff"/>
                </g>
                <!-- Voice Waveform Mouth -->
                <g class="bot-mouth">
                  <rect x="59" y="61" width="22" height="3.8" rx="2" fill="{glow}"/>
                </g>
              </g>
            </svg>
          </div>
          <div style="flex:1;min-width:230px;">
            <span class="badge">{badge}</span>
            <div class="bubble" id="rcap"></div>
            <div class="btn-row">
              <button class="btn-say" id="rsay">🔊 Hear Voice</button>
              <button class="btn-stop" id="rstop">Stop</button>
              <span id="rst" style="font-size:11.5px;color:#94a3b8;font-weight:700;">{lang_code}</span>
            </div>
          </div>
        </div>
        <script>
          const txt={json.dumps(safe_cap)}, loc={json.dumps(lang_code)}, gen={json.dumps(voice_gender)};
          document.getElementById('rcap').textContent = txt;
          function speakNow() {{
            if (!('speechSynthesis' in window)) return;
            speechSynthesis.cancel();
            const u = new SpeechSynthesisUtterance(txt);
            u.lang = loc;
            const vs = speechSynthesis.getVoices(), p = loc.split('-')[0].toLowerCase();
            u.voice = vs.find(v => v.lang && v.lang.toLowerCase() === loc.toLowerCase())
                   || vs.find(v => v.lang && v.lang.toLowerCase().startsWith(p))
                   || vs[0];
            u.pitch = gen === 'Male' ? 0.92 : 1.08;
            u.rate = 0.98;
            u.onstart = () => document.getElementById('rst').textContent = 'Speaking...';
            u.onend = () => document.getElementById('rst').textContent = 'Listening';
            speechSynthesis.speak(u);
          }}
          document.getElementById('rsay').onclick = speakNow;
          document.getElementById('rstop').onclick = () => {{ speechSynthesis.cancel(); document.getElementById('rst').textContent = 'Muted'; }};
          if ({"true" if auto_speak else "false"}) setTimeout(speakNow, 260);
        </script>
        """,
        height=height,
    )


def render_tts_player(text: str, lang_code: str, voice_gender: str = "Female", auto_play: bool = False) -> None:
    if not text:
        return
    components.html(
        f"""<div style="display:flex;align-items:center;gap:8px;font-family:Nunito,sans-serif;">
        <button id="p" style="border:0;border-radius:10px;padding:5px 12px;background:#0ea5e9;color:#fff;font-weight:800;cursor:pointer;">🔊 Listen</button>
        <button id="s" style="border:1px solid #cbd5e1;border-radius:10px;padding:5px 10px;background:#fff;font-weight:700;cursor:pointer;">Stop</button></div>
        <script>const t={json.dumps(clean_text(text)[:800])},l={json.dumps(lang_code)},g={json.dumps(voice_gender)};
        function go(){{if(!('speechSynthesis' in window))return;speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang=l;
        const vs=speechSynthesis.getVoices(),pf=l.split('-')[0].toLowerCase();
        u.voice=vs.find(v=>v.lang&&v.lang.toLowerCase().startsWith(pf))||vs[0];
        u.pitch=g==='Male'?0.92:1.08;speechSynthesis.speak(u);}}
        document.getElementById('p').onclick=go;document.getElementById('s').onclick=()=>speechSynthesis.cancel();
        if({"true" if auto_play else "false"})setTimeout(go,250);</script>""",
        height=40,
    )


# -----------------------------------------------------------------------------
# SERVER-SIDE AI LAYER (GROQ + TAVILY + WHISPER)
# -----------------------------------------------------------------------------
def extract_json(raw: str) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(raw)
    except Exception:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
    return None


def tavily_facts(query: str) -> str:
    if not TAVILY_KEY or not query.strip():
        return ""
    try:
        payload = json.dumps({"api_key": TAVILY_KEY, "query": query[:300], "search_depth": "basic", "max_results": 3, "include_answer": True}).encode("utf-8")
        req = urllib.request.Request("https://api.tavily.com/search", data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=12) as r:
            d = json.loads(r.read().decode("utf-8"))
        out = [str(d["answer"])] if d.get("answer") else []
        for item in d.get("results", [])[:2]:
            snip = (item.get("content") or "")[:400]
            if snip:
                out.append(snip)
        return " ".join(out).strip()
    except Exception:
        return ""


def groq_chat(messages: List[Dict[str, Any]], model: str = TEXT_MODEL, temperature: float = 0.65, max_tokens: int = 1100, json_mode: bool = False) -> str:
    if not GROQ_KEY:
        return "GROQ_API_KEY is missing. Add it to .streamlit/secrets.toml or environment variables."
    body: Dict[str, Any] = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    try:
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {GROQ_KEY}", "User-Agent": "LEARNIVERSE-AI/3.0"},
        )
        with urllib.request.urlopen(req, timeout=45) as r:
            return str(json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"])
    except urllib.error.HTTPError as e:
        return f"API error ({e.code}): {e.read().decode('utf-8', errors='ignore')[:220]}"
    except Exception as e:
        return f"Connection problem: {e}"


def groq_transcribe(audio_bytes: bytes, filename: str = "voice.wav", lang_hint: str = "") -> str:
    if not GROQ_KEY:
        return ""
    boundary = "----LearniverseAIBoundary"
    parts: List[bytes] = []
    def field(k: str, v: str) -> None:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
    field("model", WHISPER_MODEL)
    if lang_hint and len(lang_hint) == 2:
        field("language", lang_hint)
    parts.append((f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode("utf-8") + audio_bytes + b"\r\n" + f"--{boundary}--\r\n".encode("utf-8"))
    try:
        req = urllib.request.Request("https://api.groq.com/openai/v1/audio/transcriptions", data=b"".join(parts),
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "Authorization": f"Bearer {GROQ_KEY}"})
        with urllib.request.urlopen(req, timeout=35) as r:
            return str(json.loads(r.read().decode("utf-8")).get("text", "")).strip()
    except Exception:
        return ""


def build_human_brain_prompt(s: Dict[str, Any]) -> str:
    return (
        f"You are LEARNI, a warm, brilliant Humanoid AI Teacher inside LEARNIVERSE.\n"
        f"Student: {s.get('name') or 'friend'} | {s.get('grade')} | Board: {s.get('board')}.\n"
        f"Language: {s.get('language')} (accent: {s.get('country_accent')}). Style: {s.get('style')}. Pace: {s.get('pace')}.\n"
        f"Mood: {s.get('current_mood')} | Weak topics: {s.get('weak_topics') or 'None yet'}.\n"
        f"Last topic: {s.get('last_topic') or 'None yet'} | Last mistake: {s.get('last_mistake') or 'None yet'}.\n"
        "Rules: Comfort first if sad/tired/confused; celebrate wins warmly; reply naturally in their chosen language; "
        "follow their exact Class + Board syllabus style; give a fun real-life example first, then step-by-step, then 1 practice question. "
        "Never use dollar signs, LaTeX, asterisks, or hash markdown."
    )


def teach_with_memory(student_id: str, prompt: str, mode: str = "type", image_bytes: Optional[bytes] = None,
                      image_type: Optional[str] = None, use_search: bool = True, topic_label: str = "") -> str:
    s = load_student(student_id)
    ok, _ = can_use_ai(student_id, s.get("plan", "Free"))
    if not ok:
        return f"Free daily limit reached ({FREE_DAILY_LIMIT}/{FREE_DAILY_LIMIT}). Switch to Premium in sidebar for unlimited lessons!"
    msgs: List[Dict[str, Any]] = [{"role": "system", "content": build_human_brain_prompt(s)}]
    if not image_bytes:
        for h in get_recent_messages(student_id, limit=8):
            if h["role"] in ("user", "assistant"):
                msgs.append({"role": h["role"], "content": h["content"][:850]})
    facts = tavily_facts(prompt) if (use_search and not image_bytes and TAVILY_KEY) else ""
    if image_bytes:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        msgs.append({"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:{image_type or 'image/png'};base64,{b64}"}}]})
        raw = groq_chat(msgs, model=VISION_MODEL)
    else:
        msgs.append({"role": "user", "content": prompt + (f"\n\nFacts:\n{facts[:1200]}" if facts else "")})
        raw = groq_chat(msgs, model=TEXT_MODEL)
    reply = clean_text(raw)
    if not reply.startswith(("API error", "Connection problem", "GROQ_API_KEY")):
        increment_daily_usage(student_id)
        award_reward(student_id, xp_gain=10, gems_gain=2)
        save_message(student_id, mode, "user", prompt, topic_label or prompt[:60])
        save_message(student_id, mode, "assistant", reply, topic_label or prompt[:60])
        upsert_student(student_id, last_topic=(topic_label or prompt[:80]))
    return reply


def generate_custom_syllabus(grade: str, board: str, language: str) -> Optional[Dict[str, List[str]]]:
    """Uses Groq to build a fresh subject-wise syllabus for ANY class & board."""
    prompt = (
        f"Provide the official-style core syllabus for {grade} under {board} curriculum. "
        f"Language for titles: {language} (keep standard subject names easy to read).\n"
        "Return ONLY valid JSON mapping 3 to 4 subjects to 5-6 chapter names each:\n"
        '{"Mathematics":["Chapter 1","Chapter 2"],"Science":["Chapter 1","Chapter 2"]}'
    )
    raw = groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON object mapping subject strings to lists of chapter strings."},
         {"role": "user", "content": prompt}],
        temperature=0.3, max_tokens=1200, json_mode=True,
    )
    d = extract_json(raw)
    if isinstance(d, dict) and d:
        clean = {str(k): [str(x) for x in v[:8]] for k, v in d.items() if isinstance(v, list) and v}
        return clean or None
    return None


def generate_bite_lesson(s: Dict[str, Any], topic: str, num_steps: int = 4) -> Optional[Dict[str, Any]]:
    prompt = (
        f"Create a fun Duolingo-style bite-sized lesson on '{topic}' for {s.get('grade')} ({s.get('board')}). "
        f"Language: {s.get('language')}. Return ONLY JSON:\n"
        '{"topic":"...","hook":"fun 1-2 line real-life intro","steps":['
        '{"q":"question","options":["A","B","C","D"],"answer_index":0,"tip":"friendly tip"}]} '
        f"with exactly {num_steps} steps."
    )
    return extract_json(groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."}, {"role": "user", "content": prompt}],
        temperature=0.45, max_tokens=1500, json_mode=True,
    ))


def generate_exam_paper(s: Dict[str, Any], topic: str, num_q: int = 5) -> Optional[Dict[str, Any]]:
    prompt = (
        f"Create a {num_q}-question MCQ mock test on '{topic}' for {s.get('grade')} ({s.get('board')}) in {s.get('language')}. "
        'Return ONLY JSON: {"topic":"...","questions":[{"q":"...","options":["A) ...","B) ...","C) ...","D) ..."],"answer_index":0,"explanation":"..."}]}'
    )
    return extract_json(groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."}, {"role": "user", "content": prompt}],
        temperature=0.4, max_tokens=1500, json_mode=True,
    ))


def generate_flashcards(s: Dict[str, Any], topic: str, count: int = 5) -> List[Dict[str, str]]:
    prompt = (
        f"Create {count} revision flashcards with catchy memory tricks for '{topic}' ({s.get('grade')}, {s.get('board')}) "
        f"in {s.get('language')}. Return ONLY JSON: "
        '{"cards":[{"front":"...","back":"...","mnemonic":"..."}]}'
    )
    d = extract_json(groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."}, {"role": "user", "content": prompt}],
        temperature=0.55, max_tokens=1200, json_mode=True,
    ))
    return d.get("cards", []) if isinstance(d, dict) and isinstance(d.get("cards"), list) else []


def canvas_rgba_to_png_bytes(image_data: Any) -> Optional[bytes]:
    try:
        from PIL import Image
        buf = io.BytesIO()
        Image.fromarray(image_data.astype("uint8"), "RGBA").convert("RGB").save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        return None


# -----------------------------------------------------------------------------
# INIT DATABASE & STUDENT SESSION
# -----------------------------------------------------------------------------
init_db()
if "active_student_id" not in st.session_state:
    st.session_state["active_student_id"] = "student1"

student_id = st.session_state["active_student_id"]
S = load_student(student_id)

# -----------------------------------------------------------------------------
# 🌟 FIRST-RUN WELCOME WINDOW (POPS UP FIRST — ASKS NAME, CLASS, BOARD, LANG!)
# -----------------------------------------------------------------------------
if not int(S.get("onboarded", 0)) or st.session_state.get("show_welcome", False):
    st.markdown(
        """
        <div class="lv-welcome-hero">
          <h1>👋 Welcome to LEARNIVERSE AI</h1>
          <p>Before we begin, tell your Human AI Robot Teacher who you are — I'll unlock your exact Class syllabus right away!</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_human_ai_robot(
        caption="Hello! I am LEARNI, your Human AI Robot Teacher. What is your name, and which class are you studying in? I will prepare your full syllabus instantly!",
        state="welcome",
        lang_code=LANGUAGES.get(S.get("language", "English (India)"), "en-IN"),
        voice_gender=S.get("voice", "Female"),
        auto_speak=False,
        height=205,
    )

    with st.form("welcome_onboarding_form"):
        st.markdown("### 🚀 Set Up Your Personal AI Teacher")
        w1, w2 = st.columns(2)
        with w1:
            w_name = st.text_input("What is your name?", value=S.get("name", ""), placeholder="e.g., Aarav, Diya, Kiran...")
            w_grade = st.selectbox("Which Class / Grade are you in?", GRADES, index=GRADES.index(S.get("grade", "Class 10")) if S.get("grade") in GRADES else 9)
            w_board = st.selectbox("Board / Curriculum", BOARDS, index=BOARDS.index(S.get("board", "NCERT / CBSE")) if S.get("board") in BOARDS else 0)
        with w2:
            lang_list = list(LANGUAGES.keys())
            w_lang = st.selectbox("Preferred Language (52 supported)", lang_list, index=lang_list.index(S.get("language", "English (India)")) if S.get("language") in lang_list else 0)
            w_style = st.selectbox("How should LEARNI teach you?", ["Friendly", "Strict", "Funny", "Calm"], index=0)
            w_voice = st.selectbox("Teacher Voice", ["Female", "Male", "Default"], index=0)

        w_ai_syl = st.checkbox("✨ Use AI to customize chapters for my exact Board (requires GROQ_API_KEY)", value=bool(GROQ_KEY))
        submitted_welcome = st.form_submit_button("Start Learning & Load My Syllabus 🚀", type="primary", use_container_width=True)

    if submitted_welcome:
        final_name = w_name.strip() or "Champion"
        syllabus_data = DEFAULT_SYLLABUS.get(w_grade, DEFAULT_SYLLABUS["Class 10"])
        if w_ai_syl and GROQ_KEY:
            with st.spinner(f"Building your {w_grade} ({w_board}) syllabus in {w_lang}..."):
                ai_syl = generate_custom_syllabus(w_grade, w_board, w_lang)
                if ai_syl:
                    syllabus_data = ai_syl
        upsert_student(
            student_id,
            onboarded=1,
            name=final_name,
            grade=w_grade,
            board=w_board,
            language=w_lang,
            style=w_style,
            voice=w_voice,
            syllabus_json=json.dumps(syllabus_data),
        )
        st.session_state["show_welcome"] = False
        st.session_state["pending_sfx"] = "levelup"
        st.rerun()

    st.stop()

# -----------------------------------------------------------------------------
# MAIN APP (AFTER WELCOME ONBOARDING)
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🤖 LEARNI Profile")
    new_sid = st.text_input("Student ID", value=student_id).strip() or "student1"
    if new_sid != student_id:
        st.session_state["active_student_id"] = new_sid
        st.rerun()

    if st.button("👋 Re-open Welcome / Change Class", use_container_width=True):
        st.session_state["show_welcome"] = True
        st.rerun()

    S = load_student(student_id)
    name = st.text_input("Name", value=S.get("name", ""))
    paces = ["Slow", "Normal", "Fast"]
    pace = st.selectbox("Pace", paces, index=paces.index(S.get("pace", "Normal")) if S.get("pace") in paces else 1)
    ans_modes = ["Text + Voice", "Text only", "Voice only"]
    answer_mode = st.selectbox("Answer Mode", ans_modes, index=ans_modes.index(S.get("answer_mode", "Text + Voice")) if S.get("answer_mode") in ans_modes else 0)
    lang_list = list(LANGUAGES.keys())
    language = st.selectbox("Language", lang_list, index=lang_list.index(S.get("language", "English (India)")) if S.get("language") in lang_list else 0)
    lang_code = LANGUAGES[language]
    voice = st.selectbox("Voice", ["Female", "Male", "Default"], index=["Female", "Male", "Default"].index(S.get("voice", "Female")) if S.get("voice") in ("Female", "Male", "Default") else 0)
    weak_topics = st.text_input("Weak Topics", value=S.get("weak_topics", ""))
    sound_fx = st.toggle("🔊 Sound Effects", value=bool(S.get("sound_fx", 1)))
    plan = st.radio("Plan (Demo)", ["Free", "Premium"], index=0 if S.get("plan", "Free") == "Free" else 1, horizontal=True)

    upsert_student(student_id, name=name, pace=pace, answer_mode=answer_mode, language=language,
                   voice=voice, weak_topics=weak_topics, sound_fx=int(sound_fx), plan=plan)

    st.divider()
    used_today = get_daily_usage(student_id)
    if plan == "Free":
        st.caption(f"Daily Free Quota: **{used_today} / {FREE_DAILY_LIMIT}**")
        st.progress(min(1.0, used_today / FREE_DAILY_LIMIT))
    else:
        st.caption(f"⭐ Premium Unlimited • Used today: **{used_today}**")

    if int(S.get("hearts", MAX_HEARTS)) < MAX_HEARTS:
        if st.button("💎 Refill Hearts (20 Gems)", use_container_width=True):
            if refill_hearts(student_id, 20):
                st.success("Hearts refilled!")
                st.rerun()
            else:
                st.warning("Need 20 Gems!")

    st.caption(f"Groq AI: {'✅ Ready' if GROQ_KEY else '❌ Missing key'}")
    st.caption(f"Tavily: {'✅ Ready' if TAVILY_KEY else '⚠️ Optional'}")

S = load_student(student_id)
lvl, lvl_xp, lvl_max = compute_level(int(S.get("xp", 0)))
league_name, league_icon = compute_league(int(S.get("xp", 0)))
sfx_on = bool(S.get("sound_fx", 1))
syllabus = get_student_syllabus(S)

# Top HUD
st.markdown(
    f"""
    <div class="lv-hud">
      <div class="lv-hud-brand">🤖 LEARNIVERSE <span style="font-size:0.8rem;color:#64748b;font-weight:800;">{S['name']} • {S['grade']} ({S['board']})</span></div>
      <div class="lv-stats">
        <span class="lv-stat lv-streak">🔥 {S['streak']}</span>
        <span class="lv-stat lv-xp">⚡ {S['xp']} XP</span>
        <span class="lv-stat lv-gems">💎 {S['gems']}</span>
        <span class="lv-stat lv-hearts">❤️ {S['hearts']}/{MAX_HEARTS}</span>
        <span class="lv-stat lv-league">{league_icon} {league_name}</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.get("pending_sfx"):
    play_sound_fx(st.session_state.pop("pending_sfx"), enabled=sfx_on)

tabs = st.tabs([
    "🗺️ My Syllabus Path",
    "🤖 Human AI Tutor",
    "🎨 Live Whiteboard",
    "📝 Exam Mode",
    "🧠 Memory Cards",
    "💛 Daily Check-In",
])

# =============================================================================
# TAB 1: SYLLABUS-BASED DUOLINGO LEARNING PATH + HUMAN AI ROBOT
# =============================================================================
with tabs[0]:
    left, right = st.columns([2.2, 1.1])
    with left:
        subjects = list(syllabus.keys())
        sel_sub = st.selectbox(f"📚 Your {S['grade']} ({S['board']}) Subjects:", subjects)
        chapters = syllabus.get(sel_sub, [])
        done_nodes = get_completed_nodes(student_id)

        st.markdown(f"<div class='lv-subject-banner'>{sel_sub} — {len(chapters)} Chapters • Pick a chapter to start!</div>", unsafe_allow_html=True)

        offsets = [0, 1, 2, 1, 0, 1, 2, 0]
        for idx, ch in enumerate(chapters):
            node_id = f"{S['grade']}_{sel_sub}_{ch}".lower().replace(" ", "_")
            is_done = node_id in done_nodes
            off = offsets[idx % len(offsets)]
            cols = st.columns([1 + off, 3.2, 2 - (off if off < 2 else 1.4)])
            with cols[1]:
                label = f"{'✅' if is_done else '📘'}  {idx+1}. {ch}"
                if st.button(label, key=f"sy_{idx}_{node_id[:20]}", type="secondary" if is_done else "primary", use_container_width=True):
                    if int(S["hearts"]) <= 0 and S["plan"] == "Free":
                        st.error("Out of Hearts! Refill in sidebar with 20 Gems or switch to Premium.")
                    else:
                        with st.spinner(f"LEARNI is preparing {ch}..."):
                            les = generate_bite_lesson(S, f"{S['grade']} {sel_sub}: {ch}", num_steps=4)
                        if les and les.get("steps"):
                            st.session_state["active_lesson"] = les
                            st.session_state["active_node_id"] = node_id
                            st.session_state["lesson_step"] = 0
                            st.session_state["lesson_correct"] = 0
                            st.session_state["lesson_combo"] = 0
                            st.session_state["lesson_feedback"] = None
                            st.rerun()
                        else:
                            st.error("Could not generate lesson. Check GROQ_API_KEY.")

        # Active bite-sized lesson with Human AI Robot
        les = st.session_state.get("active_lesson")
        if les and les.get("steps"):
            st.divider()
            steps = les["steps"]
            si = int(st.session_state.get("lesson_step", 0))
            st.progress(min(1.0, si / len(steps)))

            if si < len(steps):
                cur = steps[si]
                fb = st.session_state.get("lesson_feedback")
                r_state = "celebrate" if (fb and fb["ok"]) else ("encourage" if fb else "idle")
                r_cap = fb["msg"] if fb else les.get("hook", f"Let's master {les.get('topic', '')} step by step!")
                render_human_ai_robot(r_cap, S["name"], S["current_mood"], lang_code, voice, state=r_state, height=195)

                st.markdown(f"### Step {si+1} of {len(steps)}: {cur.get('q', '')}")
                picked = st.radio("Choose the right answer:", cur.get("options", []), index=None, key=f"lsq_{si}")

                if fb:
                    cls = "lv-correct" if fb["ok"] else "lv-wrong"
                    st.markdown(f"<div class='{cls}'>{fb['msg']}</div>", unsafe_allow_html=True)
                    if st.button("CONTINUE ➡️", type="primary", use_container_width=True):
                        st.session_state["lesson_step"] = si + 1
                        st.session_state["lesson_feedback"] = None
                        st.rerun()
                else:
                    b1, b2 = st.columns([3, 1])
                    if b1.button("CHECK ANSWER", type="primary", use_container_width=True, disabled=(picked is None)):
                        opts = cur.get("options", [])
                        ci = int(cur.get("answer_index", 0))
                        pi = opts.index(picked) if picked in opts else -1
                        if pi == ci:
                            combo = int(st.session_state.get("lesson_combo", 0)) + 1
                            st.session_state["lesson_combo"] = combo
                            st.session_state["lesson_correct"] = int(st.session_state.get("lesson_correct", 0)) + 1
                            bonus = 5 if combo >= 2 else 0
                            award_reward(student_id, xp_gain=10 + bonus, gems_gain=2)
                            st.session_state["lesson_feedback"] = {"ok": True, "msg": f"Brilliant! +{10+bonus} XP {'(Combo!)' if bonus else ''} — {cur.get('tip', '')}"}
                            st.session_state["pending_sfx"] = "correct"
                        else:
                            st.session_state["lesson_combo"] = 0
                            if S["plan"] == "Free":
                                lose_heart(student_id)
                            ct = opts[ci] if 0 <= ci < len(opts) else ""
                            upsert_student(student_id, last_mistake=f"{les.get('topic','')}: {cur.get('q','')[:55]}")
                            st.session_state["lesson_feedback"] = {"ok": False, "msg": f"Almost! Correct: {ct}. {cur.get('tip', '')}"}
                            st.session_state["pending_sfx"] = "wrong"
                        st.rerun()
                    if b2.button("Exit"):
                        st.session_state.pop("active_lesson", None)
                        st.rerun()
            else:
                sc = int(st.session_state.get("lesson_correct", 0))
                mark_node_completed(student_id, st.session_state.get("active_node_id", ""))
                award_reward(student_id, xp_gain=25, gems_gain=15, complete_lesson=True)
                increment_daily_usage(student_id)
                st.balloons()
                play_sound_fx("levelup", sfx_on)
                render_human_ai_robot(
                    f"Woohoo {S['name']}! Chapter complete with {sc}/{len(steps)} correct! +25 XP and +15 Gems!",
                    S["name"], S["current_mood"], lang_code, voice, state="celebrate", height=205,
                )
                if st.button("Back to Syllabus Path", type="primary", use_container_width=True):
                    st.session_state.pop("active_lesson", None)
                    st.rerun()

    with right:
        render_human_ai_robot(
            f"Hi {S['name']}! Ready for your {S['grade']} {S['board']} lessons? Pick any chapter on the left!",
            S["name"], S["current_mood"], lang_code, voice, state="idle", height=205,
        )
        st.markdown("#### 🎯 Daily Quests")
        quests = [
            ("⚡ Earn 50 XP today", min(int(S["daily_xp"]), DAILY_XP_GOAL), DAILY_XP_GOAL, "+10 💎"),
            ("🗺️ Complete 1 chapter", min(int(S["daily_lessons"]), 1), 1, "+15 💎"),
            ("💛 Daily Check-In", min(int(S["daily_checkin_done"]), 1), 1, "+10 💎"),
        ]
        for lab, cv, gv, rew in quests:
            pct = int((cv / gv) * 100) if gv else 0
            st.markdown(
                f"<div class='lv-quest-card'><div style='display:flex;justify-content:space-between;font-weight:800;font-size:0.88rem;'>"
                f"<span>{'✅ ' if cv>=gv else ''}{lab}</span><span style='color:#9333ea;'>{rew}</span></div>"
                f"<div class='lv-xp-bg'><div class='lv-xp-fill' style='width:{pct}%;'></div></div>"
                f"<div style='font-size:0.75rem;color:#64748b;font-weight:700;margin-top:3px;'>{cv} / {gv}</div></div>",
                unsafe_allow_html=True,
            )
        st.markdown(
            f"<div class='lv-quest-card'><b>Level {lvl} • {league_icon} {league_name}</b>"
            f"<div class='lv-xp-bg'><div class='lv-xp-fill' style='width:{lvl_xp}%;'></div></div>"
            f"<div style='font-size:0.75rem;color:#64748b;font-weight:700;margin-top:3px;'>{lvl_xp}/{lvl_max} XP to Level {lvl+1}</div></div>",
            unsafe_allow_html=True,
        )
        if GROQ_KEY and st.button("🔄 Refresh Syllabus with AI", use_container_width=True):
            with st.spinner("Updating your syllabus..."):
                ns = generate_custom_syllabus(S["grade"], S["board"], S["language"])
                if ns:
                    upsert_student(student_id, syllabus_json=json.dumps(ns))
                    st.success("Syllabus refreshed!")
                    st.rerun()

# =============================================================================
# TAB 2: HUMAN AI TUTOR (TYPE / VOICE / VIDEO + PHOTO + WHISPER)
# =============================================================================
with tabs[1]:
    c1, c2 = st.columns([4, 1])
    mode = c1.radio("Switch Mode Anytime:", ["💬 Type", "🎙️ Voice Call", "📹 Video Call"], horizontal=True)
    if c2.button("🗑️ Clear Chat", use_container_width=True):
        clear_chat(student_id)
        st.rerun()

    hist = get_recent_messages(student_id, limit=16)
    last_bot = next((m["content"] for m in reversed(hist) if m["role"] == "assistant"), "")
    auto_sp = bool(st.session_state.pop("speak_latest", False))

    if mode == "📹 Video Call":
        render_human_ai_robot(
            last_bot or f"Hi {S['name']}! Ask me any {S['grade']} question!",
            S["name"], S["current_mood"], lang_code, voice,
            state="speaking" if auto_sp else "idle",
            auto_speak=auto_sp and answer_mode != "Text only",
            height=215,
        )

    if answer_mode != "Voice only" or not last_bot:
        for m in hist[-8:]:
            with st.chat_message("user" if m["role"] == "user" else "assistant"):
                st.markdown(m["content"])

    if last_bot and answer_mode in ("Voice only", "Text + Voice") and mode != "📹 Video Call":
        render_tts_player(last_bot, lang_code, voice, auto_play=auto_sp)

    st.divider()
    ask_way = st.radio("Ask using:", ["Type", "Speak (Mic)", "Photo of Question"], horizontal=True)
    p_txt, img_b, img_t, go = "", None, None, False
    if ask_way == "Type":
        p_txt = st.text_area(f"Ask LEARNI in {language}:", height=80, placeholder="Type any doubt from your syllabus...")
        go = st.button("🚀 Ask LEARNI (+10 XP)", type="primary")
    elif ask_way == "Speak (Mic)":
        aud = st.audio_input("Record your voice")
        if aud is not None:
            with st.spinner("Listening..."):
                heard = groq_transcribe(aud.getvalue(), "q.wav", lang_code.split("-")[0])
            if heard:
                p_txt = st.text_input("Heard:", value=heard)
                go = st.button("🚀 Send Voice Question (+10 XP)", type="primary")
    else:
        ph = st.file_uploader("Upload question photo", type=["png", "jpg", "jpeg"])
        p_txt = st.text_input("Instruction:", value="Solve this question step by step in simple language.")
        if ph is not None:
            st.image(ph, width=260)
            img_b, img_t = ph.getvalue(), ph.type
            go = st.button("📷 Solve Photo (+10 XP)", type="primary")

    if go and p_txt.strip():
        tag = "video" if "Video" in mode else ("voice" if "Voice" in mode or ask_way == "Speak (Mic)" else "type")
        with st.spinner("LEARNI is thinking..."):
            teach_with_memory(student_id, p_txt.strip(), mode=tag, image_bytes=img_b, image_type=img_t, use_search=(img_b is None))
        st.session_state["speak_latest"] = True
        st.session_state["pending_sfx"] = "correct"
        st.rerun()

# =============================================================================
# TAB 3: LIVE WHITEBOARD
# =============================================================================
with tabs[2]:
    st.subheader("🎨 Interactive Whiteboard")
    wl, wr = st.columns([3, 2])
    with wl:
        t1, t2, t3 = st.columns(3)
        pc = t1.color_picker("Pen", "#0ea5e9")
        pw = t2.slider("Width", 1, 10, 3)
        pm = t3.selectbox("Shape", ["freedraw", "line", "rect", "circle"])
        try:
            from streamlit_drawable_canvas import st_canvas
            cv = st_canvas(stroke_width=pw, stroke_color=pc, background_color="#fff", fill_color="rgba(14,165,233,0.12)",
                           height=360, width=650, drawing_mode=pm, key="lv_ai_board", return_image_data=True)
            wb_q = st.text_input("Ask LEARNI:", value="Check my steps on the board, fix any mistake, and write the next step.")
            if st.button("👀 Check My Work (+10 XP)", type="primary"):
                if cv.image_data is not None:
                    png = canvas_rgba_to_png_bytes(cv.image_data)
                    if png:
                        with st.spinner("Inspecting board..."):
                            ans = teach_with_memory(student_id, wb_q, mode="whiteboard", image_bytes=png, image_type="image/png", use_search=False, topic_label="Whiteboard")
                        st.session_state["wb_notes"] = ans
                        st.session_state["pending_sfx"] = "correct"
                        st.rerun()
        except ImportError:
            st.warning("Install `streamlit-drawable-canvas` and `Pillow` to enable drawing.")
    with wr:
        st.markdown("#### 🤖 LEARNI's Board Notes")
        st.markdown(f"<div class='lv-board'>{st.session_state.get('wb_notes') or 'Draw on the left and press Check My Work!'}</div>", unsafe_allow_html=True)

# =============================================================================
# TAB 4: EXAM MODE
# =============================================================================
with tabs[3]:
    st.subheader("📝 Exam Mode — Instant Result & XP")
    all_chapters = [f"{sub}: {ch}" for sub, chs in syllabus.items() for ch in chs]
    ec1, ec2, ec3 = st.columns([3, 1, 1])
    ex_topic = ec1.selectbox("Pick from your syllabus:", all_chapters) if all_chapters else ec1.text_input("Topic:")
    ex_n = ec2.selectbox("Questions", [3, 5, 7], index=1)
    if ec3.button("Generate", type="primary", use_container_width=True):
        ok, _ = can_use_ai(student_id, S["plan"])
        if not ok:
            st.error("Free limit reached.")
        else:
            with st.spinner("Building mock test..."):
                paper = generate_exam_paper(S, ex_topic, int(ex_n))
            if paper and paper.get("questions"):
                increment_daily_usage(student_id)
                st.session_state["active_exam"] = paper

    paper = st.session_state.get("active_exam")
    if paper and paper.get("questions"):
        picks: Dict[int, Optional[int]] = {}
        for i, q in enumerate(paper["questions"]):
            opts = q.get("options", [])
            ch = st.radio(f"Q{i+1}. {q.get('q','')}", opts, index=None, key=f"ex_{i}")
            picks[i] = opts.index(ch) if ch in opts else None
        if st.button("✅ Submit & Grade Exam", type="primary"):
            tot, sc = len(paper["questions"]), 0
            for i, q in enumerate(paper["questions"]):
                opts, ci = q.get("options", []), int(q.get("answer_index", 0))
                ok_q = picks[i] == ci
                sc += int(ok_q)
                st.markdown(f"**Q{i+1}:** {'✅' if ok_q else '❌'} Correct: {opts[ci] if 0<=ci<len(opts) else ''} — {q.get('explanation','')}")
            pct = round((sc / tot) * 100, 1)
            award_reward(student_id, xp_gain=sc * 10 + 10, gems_gain=10)
            if pct < 60:
                append_weak_topic(student_id, ex_topic)
                upsert_student(student_id, last_mistake=f"{sc}/{tot} on {ex_topic}")
                msg = f"{sc}/{tot} ({pct}%). Added to weak topics so we can practice gently."
                st.warning(msg); play_sound_fx("wrong", sfx_on)
            else:
                msg = f"Awesome {S['name']}! {sc}/{tot} ({pct}%)! +{sc*10+10} XP!"
                st.success(msg); st.balloons(); play_sound_fx("levelup", sfx_on)
            save_exam(student_id, ex_topic, S["grade"], sc, tot, msg)

# =============================================================================
# TAB 5: MEMORY FLASHCARDS
# =============================================================================
with tabs[4]:
    st.subheader("🧠 Memory Mode — Tricks & Flashcards")
    all_chapters = [f"{sub}: {ch}" for sub, chs in syllabus.items() for ch in chs]
    fc1, fc2, fc3 = st.columns([3, 1, 1])
    fc_t = fc1.selectbox("Syllabus topic:", all_chapters, key="fc_sel") if all_chapters else fc1.text_input("Topic:")
    fc_n = fc2.selectbox("Cards", [3, 5, 7], index=1, key="fc_cnt")
    if fc3.button("Create", type="primary", use_container_width=True):
        ok, _ = can_use_ai(student_id, S["plan"])
        if ok:
            with st.spinner("Creating flashcards..."):
                cards = generate_flashcards(S, fc_t, int(fc_n))
            if cards:
                increment_daily_usage(student_id)
                add_flashcards(student_id, fc_t, cards)
                award_reward(student_id, xp_gain=10, gems_gain=5)
                st.success(f"Saved {len(cards)} cards!")
                st.rerun()
        else:
            st.error("Free daily limit reached.")

    for c in get_flashcards(student_id):
        with st.expander(f"📌 [{c['topic']}] {c['front']} • Mastery {c['mastery']}/5"):
            st.markdown(f"**Answer:** {c['back']}")
            if c.get("mnemonic"): st.markdown(f"**🧠 Memory Trick:** {c['mnemonic']}")
            b1, b2, b3 = st.columns([1, 1, 4])
            if b1.button("👍 Got it", key=f"up_{c['id']}"): update_flashcard_mastery(c["id"], 1); award_reward(student_id, xp_gain=2); st.rerun()
            if b2.button("🔁 Review", key=f"dn_{c['id']}"): update_flashcard_mastery(c["id"], -1); st.rerun()
            if b3.button("🗑️ Delete", key=f"dl_{c['id']}"): delete_flashcard(c["id"]); st.rerun()

# =============================================================================
# TAB 6: DAILY CHECK-IN
# =============================================================================
with tabs[5]:
    st.subheader("💛 Daily Check-In — LEARNI Cares")
    mood = st.selectbox("Mood today?", ["Happy", "Neutral", "Sad", "Tired", "Confused", "Angry"])
    energy = st.select_slider("Energy level", ["Very Low", "Low", "Okay", "Good", "High"], value="Okay")
    understood = st.radio(f"Understood yesterday's topic ({S.get('last_topic') or 'last lesson'})?", ["Yes!", "Partly", "No", "Didn't study"], horizontal=True)
    ex_res = st.text_input("Latest exam result (optional)")
    note = st.text_area("Anything on your mind?")
    if st.button("💌 Check In (+15 XP, +10 Gems)", type="primary"):
        cp = (f"Daily check-in: mood={mood}, energy={energy}, understood={understood}, exam={ex_res or 'none'}, note={note or 'none'}. "
              "Reply as a warm Human AI teacher. Comfort FIRST if sad/tired/bad exam; celebrate if happy/good exam.")
        with st.spinner("LEARNI is replying..."):
            rep = teach_with_memory(student_id, cp, mode="checkin", use_search=False, topic_label="Daily Check-In")
        save_checkin(student_id, mood, energy, understood, ex_res, note, rep)
        award_reward(student_id, xp_gain=5, gems_gain=10)
        render_human_ai_robot(rep, S["name"], mood, lang_code, voice, state="celebrate" if mood == "Happy" else "encourage", height=205)

    for c in get_checkins(student_id):
        st.markdown(f"**{c['created_at']}** — {c['mood']} | Energy: {c['energy']} | Exam: {c['exam_result'] or '—'}")
        if c.get("teacher_reply"): st.caption(c["teacher_reply"][:240])
