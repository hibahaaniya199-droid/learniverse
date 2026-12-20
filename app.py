# =============================================================================
# LEARNIVERSE 3D STUDIO — Full-Body 3D Human AI Robot + Live 3D Whiteboard
# + Rotating Real-Life 3D Concept Models + Complete All-Subjects Syllabus
#
# Copy-paste into app.py and run:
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

st.set_page_config(
    page_title="LEARNIVERSE 3D AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Nunito', 'Segoe UI', system-ui, sans-serif; }
    .block-container { padding-top: 0.8rem; padding-bottom: 2.5rem; max-width: 1220px; }

    .lv-welcome {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 55%, #0d9488 100%);
        color: #f8fafc; border-radius: 24px; padding: 22px 26px; margin-bottom: 14px;
        border: 2px solid rgba(56, 189, 248, 0.35);
    }
    .lv-welcome h1 { margin: 0; font-size: 1.95rem; font-weight: 900; }
    .lv-welcome p { margin: 4px 0 0; opacity: 0.92; font-size: 1rem; }

    .lv-hud {
        display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
        gap: 10px; background: #fff; border: 2px solid #e2e8f0; border-radius: 18px;
        padding: 10px 16px; margin-bottom: 12px; box-shadow: 0 4px 0 #e2e8f0;
    }
    .lv-hud-brand { font-weight: 900; font-size: 1.18rem; color: #0f172a; }
    .lv-stats { display: flex; flex-wrap: wrap; gap: 8px; }
    .lv-stat {
        padding: 4px 11px; border-radius: 14px; font-weight: 800; font-size: 0.88rem;
        border: 2px solid #e2e8f0; background: #f8fafc;
    }
    .lv-streak { color: #ea580c; border-color: #fed7aa; background: #fff7ed; }
    .lv-xp     { color: #0284c7; border-color: #bae6fd; background: #f0f9ff; }
    .lv-gems   { color: #9333ea; border-color: #e9d5ff; background: #faf5ff; }
    .lv-hearts { color: #e11d48; border-color: #fecdd3; background: #fff1f2; }
    .lv-league { color: #16a34a; border-color: #bbf7d0; background: #f0fdf4; }

    .stButton > button {
        border-radius: 12px !important; font-weight: 800 !important;
        border: 2px solid #cbd5e1 !important; box-shadow: 0 3px 0 #cbd5e1 !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #22c55e, #16a34a) !important;
        border-color: #15803d !important; box-shadow: 0 3px 0 #15803d !important;
        color: #fff !important;
    }
    .lv-sub-head {
        background: linear-gradient(135deg, #0284c7, #1d4ed8);
        color: #fff; border-radius: 14px; padding: 10px 15px; font-weight: 900;
        margin: 12px 0 8px; box-shadow: 0 3px 0 #1e40af;
    }
    .lv-quest {
        background: #fff; border: 2px solid #e2e8f0; border-radius: 14px;
        padding: 10px 13px; margin-bottom: 8px; box-shadow: 0 3px 0 #e2e8f0;
    }
    .lv-bar-bg { height: 10px; background: #e2e8f0; border-radius: 999px; overflow: hidden; margin-top: 5px; }
    .lv-bar-fill { height: 100%; background: linear-gradient(90deg, #06b6d4, #22c55e); border-radius: 999px; }
    .lv-ok { background:#dcfce7; color:#166534; border:2px solid #22c55e; border-radius:12px; padding:10px 14px; font-weight:800; }
    .lv-no { background:#ffe4e6; color:#9f1239; border:2px solid #f43f5e; border-radius:12px; padding:10px 14px; font-weight:800; }
    .lv-board {
        background: #0f172a; color: #f1f5f9; border: 4px solid #334155;
        border-radius: 14px; padding: 12px 15px; font-family: "Courier New", monospace;
        line-height: 1.6; white-space: pre-wrap;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# 52 LANGUAGES, GRADES, BOARDS & COMPLETE SYLLABUS DATABASE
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

FULL_SYLLABUS: Dict[str, Dict[str, List[str]]] = {
    "Class 1": {
        "Maths": ["Shapes and Space", "Numbers 1 to 20", "Addition", "Subtraction", "Measurement", "Time & Money", "Patterns"],
        "English": ["Alphabet & Phonics", "Three-Letter Words", "Naming Words (Nouns)", "Action Words (Verbs)", "Rhymes & Stories"],
        "EVS": ["My Body", "My Family", "Plants Around Us", "Animals Around Us", "Good Habits & Safety"],
    },
    "Class 2": {
        "Maths": ["Counting in Groups", "Place Value", "Addition with Carry", "Subtraction", "Shapes & Patterns", "Measurement", "Time"],
        "English": ["Sentence Building", "Singular & Plural", "Opposites", "Prepositions", "Reading Stories"],
        "EVS": ["Sense Organs", "Food & Nutrition", "Water & Air", "Seasons", "Means of Transport"],
    },
    "Class 3": {
        "Maths": ["Numbers up to 1000", "Addition & Subtraction", "Multiplication Tables", "Division", "Fractions Intro", "Clock & Calendar", "Geometry Basics"],
        "English": ["Parts of Speech", "Tenses Intro", "Pronouns & Adjectives", "Punctuation", "Paragraph Writing"],
        "EVS": ["Living & Non-Living", "Parts of a Plant", "Birds & Insects", "Water Cycle", "Maps & Directions"],
    },
    "Class 4": {
        "Maths": ["Large Numbers", "Factors & Multiples", "Fractions", "Decimals", "Perimeter & Area", "Symmetry", "Data Handling"],
        "English": ["Subject & Predicate", "Verb Tenses", "Adverbs & Conjunctions", "Letter Writing", "Comprehension"],
        "EVS": ["Digestion & Teeth", "Adaptations", "States of Matter", "Force & Work", "Solar System"],
    },
    "Class 5": {
        "Maths": ["LCM & HCF", "Fractions Operations", "Decimals & Percentages", "Area & Volume", "Angles & Shapes", "Data & Graphs"],
        "English": ["Active & Passive Intro", "Direct Speech Intro", "Idioms & Vocabulary", "Essay Writing", "Comprehension"],
        "EVS": ["Skeletal System", "Photosynthesis", "Simple Machines", "Rocks & Soil", "Environment & Space"],
    },
    "Class 6": {
        "Maths": ["Knowing Our Numbers", "Whole Numbers", "Playing with Numbers", "Basic Geometry", "Integers", "Fractions", "Decimals", "Data Handling", "Mensuration", "Algebra Intro", "Ratio & Proportion"],
        "Science": ["Components of Food", "Sorting Materials", "Separation of Substances", "Getting to Know Plants", "Body Movements", "Motion & Measurement", "Light, Shadows & Reflections", "Electricity & Circuits", "Fun with Magnets", "Air Around Us"],
        "Social Studies": ["What, Where, How & When", "From Hunting to Growing", "In the Earliest Cities", "The Earth in the Solar System", "Globe: Latitudes & Longitudes", "Motions of the Earth", "Maps", "Diversity & Government"],
        "English": ["Nouns, Pronouns & Verbs", "Tenses Basics", "Unseen Passages", "Notice & Diary Writing", "Prose & Poetry"],
    },
    "Class 7": {
        "Maths": ["Integers", "Fractions & Decimals", "Data Handling", "Simple Equations", "Lines & Angles", "The Triangle & Properties", "Comparing Quantities", "Rational Numbers", "Perimeter & Area", "Algebraic Expressions", "Exponents & Powers"],
        "Science": ["Nutrition in Plants", "Nutrition in Animals", "Heat", "Acids, Bases & Salts", "Physical & Chemical Changes", "Respiration in Organisms", "Transportation in Animals & Plants", "Motion & Time", "Electric Current & Effects", "Light"],
        "Social Studies": ["Tracing Changes", "Kings & Kingdoms", "Delhi Sultans", "Mughal Empire", "Environment", "Inside Our Earth", "Air & Water", "Equality & Democracy"],
        "English": ["Tenses Mastery", "Active & Passive Voice", "Formal Letters", "Prose & Poetry"],
    },
    "Class 8": {
        "Maths": ["Rational Numbers", "Linear Equations", "Understanding Quadrilaterals", "Data Handling", "Squares & Square Roots", "Cubes & Cube Roots", "Comparing Quantities", "Algebraic Expressions", "Mensuration", "Exponents & Powers", "Factorisation"],
        "Science": ["Crop Production", "Microorganisms", "Coal & Petroleum", "Combustion & Flame", "Cell Structure", "Reproduction in Animals", "Force & Pressure", "Friction", "Sound", "Chemical Effects of Current", "Light"],
        "Social Studies": ["How, When & Where", "Trade to Territory", "Revolt of 1857", "Resources", "Agriculture", "Industries", "Indian Constitution", "Judiciary"],
        "English": ["Reported Speech", "Clauses & Modals", "Article & Story Writing", "Literature Analysis"],
    },
    "Class 9": {
        "Maths": ["Number Systems", "Polynomials", "Coordinate Geometry", "Linear Equations in Two Variables", "Lines & Angles", "Triangles", "Quadrilaterals", "Circles", "Heron's Formula", "Surface Areas & Volumes", "Statistics"],
        "Science": ["Matter in Our Surroundings", "Is Matter Around Us Pure?", "Atoms & Molecules", "Structure of the Atom", "Fundamental Unit of Life", "Tissues", "Motion", "Force & Laws of Motion", "Gravitation", "Work & Energy", "Sound"],
        "Social Studies": ["French Revolution", "Socialism in Europe", "Nazism & Rise of Hitler", "India: Size & Location", "Physical Features of India", "Drainage & Climate", "What is Democracy?", "Constitutional Design", "People as Resource"],
        "English": ["Beehive Prose & Poetry", "Grammar Gap Filling", "Descriptive Writing", "Reading Comprehension"],
    },
    "Class 10": {
        "Maths": ["Real Numbers", "Polynomials", "Pair of Linear Equations", "Quadratic Equations", "Arithmetic Progressions", "Triangles", "Coordinate Geometry", "Introduction to Trigonometry", "Applications of Trigonometry", "Circles", "Areas Related to Circles", "Surface Areas & Volumes", "Statistics", "Probability"],
        "Science": ["Chemical Reactions & Equations", "Acids, Bases & Salts", "Metals & Non-Metals", "Carbon & its Compounds", "Life Processes", "Control & Coordination", "How do Organisms Reproduce?", "Heredity", "Light: Reflection & Refraction", "Human Eye & Colourful World", "Electricity", "Magnetic Effects of Current", "Our Environment"],
        "Social Studies": ["Rise of Nationalism in Europe", "Nationalism in India", "Making of a Global World", "Resources & Development", "Forest & Wildlife", "Water Resources", "Agriculture", "Power Sharing", "Federalism", "Development", "Sectors of Economy", "Money & Credit"],
        "English": ["First Flight Prose", "First Flight Poetry", "Footprints Without Feet", "Tenses, Modals & Reported Speech", "Formal Letter & Analytical Paragraph"],
    },
    "Class 11": {
        "Physics": ["Units & Measurements", "Motion in a Straight Line", "Motion in a Plane", "Laws of Motion", "Work, Energy & Power", "Rotational Motion", "Gravitation", "Mechanical Properties", "Thermodynamics", "Oscillations & Waves"],
        "Chemistry": ["Some Basic Concepts", "Structure of Atom", "Periodic Table", "Chemical Bonding", "Thermodynamics", "Equilibrium", "Redox Reactions", "Organic Chemistry Basics", "Hydrocarbons"],
        "Mathematics": ["Sets & Functions", "Trigonometric Functions", "Complex Numbers", "Linear Inequalities", "Permutations & Combinations", "Binomial Theorem", "Sequences & Series", "Straight Lines", "Conic Sections", "Limits & Derivatives", "Probability"],
        "Biology": ["The Living World", "Biological Classification", "Plant & Animal Kingdom", "Cell: The Unit of Life", "Biomolecules", "Cell Cycle", "Photosynthesis", "Respiration", "Human Physiology"],
    },
    "Class 12": {
        "Physics": ["Electric Charges & Fields", "Electrostatic Potential", "Current Electricity", "Moving Charges & Magnetism", "Electromagnetic Induction", "Alternating Current", "Ray Optics", "Wave Optics", "Dual Nature of Radiation", "Atoms & Nuclei", "Semiconductors"],
        "Chemistry": ["Solutions", "Electrochemistry", "Chemical Kinetics", "d and f Block Elements", "Coordination Compounds", "Haloalkanes & Haloarenes", "Alcohols, Phenols & Ethers", "Aldehydes, Ketones & Acids", "Amines", "Biomolecules"],
        "Mathematics": ["Relations & Functions", "Inverse Trigonometry", "Matrices", "Determinants", "Continuity & Differentiability", "Applications of Derivatives", "Integrals", "Differential Equations", "Vector Algebra", "3D Geometry", "Probability"],
        "Biology": ["Sexual Reproduction in Plants", "Human Reproduction", "Principles of Inheritance", "Molecular Basis of Inheritance", "Evolution", "Human Health & Disease", "Biotechnology", "Ecosystem & Biodiversity"],
    },
    "College / Degree": {
        "Computer Science": ["Python & OOP", "Data Structures & Algorithms", "DBMS & SQL", "Operating Systems", "Computer Networks", "AI & Machine Learning"],
        "Aptitude & Career": ["Quantitative Aptitude", "Logical Reasoning", "Data Interpretation", "Resume & Interviews", "Technical Communication"],
        "Finance & Skills": ["Financial Literacy", "Compound Interest & Investing", "Project Management", "Statistics & Probability"],
    },
    "Adult / Self-Learner": {
        "Tech & AI": ["Python from Scratch", "AI & Prompt Engineering", "Web Development Basics", "Excel & Data Analysis"],
        "Life & Finance": ["Personal Budgeting", "Investing Basics", "Spoken English Fluency", "Productivity & Focus"],
    },
}

FREE_DAILY_LIMIT = 10
MAX_HEARTS = 5
DAILY_XP_GOAL = 50
DB_PATH = os.environ.get("LEARNIVERSE_DB", "learniverse_3d.db")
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


def detect_3d_object(topic: str) -> str:
    """Automatically selects the best real-life 3D teaching model for a topic."""
    t = (topic or "").lower()
    if any(k in t for k in ("solar", "planet", "earth", "space", "gravity", "gravitation", "universe", "orbit", "saturn", "moon")):
        return "solar"
    if any(k in t for k in ("light", "optic", "prism", "refraction", "reflection", "rainbow", "ray", "lens", "wave", "eye")):
        return "prism"
    if any(k in t for k in ("atom", "molecule", "chemical", "chemistry", "carbon", "bond", "metal", "acid", "electron", "matter")):
        return "atom"
    if any(k in t for k in ("cell", "bio", "plant", "dna", "gene", "organ", "life", "blood", "heart", "photosynthesis", "reproduct")):
        return "cell"
    if any(k in t for k in ("triang", "trig", "geom", "cube", "sphere", "cone", "volume", "area", "angle", "quadrilat", "circle", "mensur", "matrix", "vector", "3d")):
        return "geometry"
    if any(k in t for k in ("motion", "force", "electric", "magnet", "current", "circuit", "energy", "work", "sound", "friction", "pendulum", "power")):
        return "physics"
    return "globe"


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


def now_iso() -> str: return dt.datetime.now().isoformat(timespec="seconds")
def today_str() -> str: return dt.date.today().isoformat()


def default_student(sid: str) -> Dict[str, Any]:
    return {
        "student_id": sid, "onboarded": 0, "name": "", "grade": "Class 10",
        "board": "NCERT / CBSE", "language": "English (India)", "country_accent": "India",
        "style": "Friendly", "voice": "Female", "weak_topics": "", "pace": "Normal",
        "answer_mode": "Text + Voice", "plan": "Free", "last_topic": "", "last_mistake": "",
        "current_mood": "Neutral", "syllabus_json": "{}", "xp": 0, "gems": 50,
        "hearts": MAX_HEARTS, "streak": 0, "last_study_date": "", "daily_xp": 0,
        "daily_xp_date": today_str(), "daily_lessons": 0, "daily_checkin_done": 0,
        "completed_nodes": "[]", "sound_fx": 1,
    }


def load_student(sid: str) -> Dict[str, Any]:
    with db_conn() as conn:
        row = conn.execute("SELECT * FROM students WHERE student_id=?", (sid,)).fetchone()
    if not row:
        return default_student(sid)
    d = dict(row)
    if d.get("daily_xp_date") != today_str():
        d["daily_xp"], d["daily_lessons"], d["daily_checkin_done"], d["daily_xp_date"] = 0, 0, 0, today_str()
        upsert_student(sid, daily_xp=0, daily_lessons=0, daily_checkin_done=0, daily_xp_date=today_str())
    return d


def upsert_student(sid: str, **fields: Any) -> None:
    with db_conn() as conn:
        row = conn.execute("SELECT * FROM students WHERE student_id=?", (sid,)).fetchone()
    ex = dict(row) if row else default_student(sid)
    ex.update(fields)
    ex["student_id"], ex["updated_at"] = sid, now_iso()
    cols = list(default_student(sid).keys()) + ["updated_at"]
    ph = ",".join("?" for _ in cols)
    upd = ",".join(f"{c}=excluded.{c}" for c in cols if c != "student_id")
    with db_conn() as conn:
        conn.execute(f"INSERT INTO students ({','.join(cols)}) VALUES ({ph}) ON CONFLICT(student_id) DO UPDATE SET {upd}",
                     [ex.get(c) for c in cols])


def get_student_syllabus(s: Dict[str, Any]) -> Dict[str, List[str]]:
    try:
        parsed = json.loads(s.get("syllabus_json") or "{}")
        if isinstance(parsed, dict) and parsed:
            return parsed
    except Exception:
        pass
    return FULL_SYLLABUS.get(s.get("grade", "Class 10"), FULL_SYLLABUS["Class 10"])


def award_reward(sid: str, xp_gain: int = 10, gems_gain: int = 0, complete_lesson: bool = False) -> None:
    s = load_student(sid)
    today, yest = today_str(), (dt.date.today() - dt.timedelta(days=1)).isoformat()
    streak = int(s.get("streak", 0))
    if s.get("last_study_date") != today:
        streak = (streak + 1) if s.get("last_study_date") == yest else 1
    upsert_student(sid, xp=int(s.get("xp", 0)) + xp_gain, gems=int(s.get("gems", 50)) + gems_gain,
                   daily_xp=int(s.get("daily_xp", 0)) + xp_gain, daily_xp_date=today,
                   daily_lessons=int(s.get("daily_lessons", 0)) + int(complete_lesson),
                   streak=streak, last_study_date=today)


def lose_heart(sid: str) -> None:
    upsert_student(sid, hearts=max(0, int(load_student(sid).get("hearts", MAX_HEARTS)) - 1))


def refill_hearts(sid: str, cost: int = 20) -> bool:
    s = load_student(sid)
    if int(s.get("gems", 0)) < cost: return False
    upsert_student(sid, hearts=MAX_HEARTS, gems=int(s.get("gems", 0)) - cost)
    return True


def get_completed_nodes(sid: str) -> List[str]:
    try: return list(json.loads(load_student(sid).get("completed_nodes") or "[]"))
    except Exception: return []


def mark_node_completed(sid: str, node_id: str) -> None:
    done = get_completed_nodes(sid)
    if node_id and node_id not in done:
        done.append(node_id)
        upsert_student(sid, completed_nodes=json.dumps(done))


def save_message(sid: str, mode: str, role: str, content: str, topic: str = "") -> None:
    with db_conn() as conn:
        conn.execute("INSERT INTO messages (student_id, mode, role, content, topic, created_at) VALUES (?,?,?,?,?,?)",
                     (sid, mode, role, content, topic, now_iso()))


def get_recent_messages(sid: str, limit: int = 12) -> List[Dict[str, Any]]:
    with db_conn() as conn:
        rows = conn.execute("SELECT mode, role, content, topic, created_at FROM messages WHERE student_id=? ORDER BY id DESC LIMIT ?", (sid, limit)).fetchall()
    return [dict(r) for r in reversed(rows)]


def clear_chat(sid: str) -> None:
    with db_conn() as conn: conn.execute("DELETE FROM messages WHERE student_id=?", (sid,))


def save_checkin(sid: str, mood: str, energy: str, under: str, ex: str, note: str, rep: str) -> None:
    with db_conn() as conn:
        conn.execute("INSERT INTO checkins (student_id, mood, energy, understood_yesterday, exam_result, note, teacher_reply, created_at) VALUES (?,?,?,?,?,?,?,?)",
                     (sid, mood, energy, under, ex, note, rep, now_iso()))
    upsert_student(sid, current_mood=mood, daily_checkin_done=1)


def get_checkins(sid: str, limit: int = 6) -> List[Dict[str, Any]]:
    with db_conn() as conn:
        rows = conn.execute("SELECT * FROM checkins WHERE student_id=? ORDER BY id DESC LIMIT ?", (sid, limit)).fetchall()
    return [dict(r) for r in rows]


def save_exam(sid: str, topic: str, grade: str, score: int, total: int, fb: str) -> None:
    pct = round((score / total) * 100, 1) if total else 0.0
    with db_conn() as conn:
        conn.execute("INSERT INTO exams (student_id, topic, grade, score, total, percentage, feedback, created_at) VALUES (?,?,?,?,?,?,?,?)",
                     (sid, topic, grade, score, total, pct, fb, now_iso()))


def add_flashcards(sid: str, topic: str, cards: List[Dict[str, str]]) -> None:
    ts = now_iso()
    with db_conn() as conn:
        for c in cards:
            f, b, m = str(c.get("front", "")).strip(), str(c.get("back", "")).strip(), str(c.get("mnemonic", "")).strip()
            if f and b:
                conn.execute("INSERT INTO flashcards (student_id, topic, front, back, mnemonic, mastery, created_at, last_reviewed) VALUES (?,?,?,?,?,0,?,?)",
                             (sid, topic, f, b, m, ts, ts))


def get_flashcards(sid: str, limit: int = 40) -> List[Dict[str, Any]]:
    with db_conn() as conn:
        rows = conn.execute("SELECT * FROM flashcards WHERE student_id=? ORDER BY mastery ASC, id DESC LIMIT ?", (sid, limit)).fetchall()
    return [dict(r) for r in rows]


def update_flashcard_mastery(cid: int, delta: int) -> None:
    with db_conn() as conn:
        conn.execute("UPDATE flashcards SET mastery=MAX(0, MIN(5, mastery+?)), last_reviewed=? WHERE id=?", (delta, now_iso(), cid))


def delete_flashcard(cid: int) -> None:
    with db_conn() as conn: conn.execute("DELETE FROM flashcards WHERE id=?", (cid,))


def get_daily_usage(sid: str) -> int:
    with db_conn() as conn:
        row = conn.execute("SELECT count FROM usage_daily WHERE student_id=? AND usage_date=?", (sid, today_str())).fetchone()
    return int(row["count"]) if row else 0


def increment_daily_usage(sid: str) -> None:
    with db_conn() as conn:
        conn.execute("INSERT INTO usage_daily (student_id, usage_date, count) VALUES (?,?,1) ON CONFLICT(student_id, usage_date) DO UPDATE SET count=count+1",
                     (sid, today_str()))


def can_use_ai(sid: str, plan: str) -> bool:
    return True if plan == "Premium" else (get_daily_usage(sid) < FREE_DAILY_LIMIT)


def append_weak_topic(sid: str, topic: str) -> None:
    items = [t.strip() for t in (load_student(sid).get("weak_topics") or "").split(",") if t.strip()]
    if topic.strip() and topic.strip().lower() not in [t.lower() for t in items]:
        items.append(topic.strip())
        upsert_student(sid, weak_topics=", ".join(items[-8:]))


def clean_text(text: str) -> str:
    return re.sub(r"#{1,6}\s*", "", re.sub(r"\*{1,3}", "", text.replace("$", "").replace("\\", " "))).strip()


def play_sound_fx(kind: str, enabled: bool = True) -> None:
    if not enabled: return
    notes = {"correct": "[[523,0,0.08],[659,0.07,0.11],[784,0.14,0.18]]",
             "wrong": "[[230,0,0.14],[180,0.11,0.22]]",
             "levelup": "[[523,0,0.09],[659,0.08,0.09],[784,0.16,0.09],[1046,0.24,0.34]]"}.get(kind, "[[523,0,0.08]]")
    components.html(f"""<script>try{{const c=new(window.AudioContext||window.webkitAudioContext)();
    {notes}.forEach(([f,s,d])=>{{const o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.value=f;
    g.gain.setValueAtTime(0.001,c.currentTime+s);g.gain.exponentialRampToValueAtTime(0.12,c.currentTime+s+0.02);
    g.gain.exponentialRampToValueAtTime(0.001,c.currentTime+s+d);o.connect(g);g.connect(c.destination);
    o.start(c.currentTime+s);o.stop(c.currentTime+s+d+0.02);}});}}catch(e){{}}</script>""", height=0)


# -----------------------------------------------------------------------------
# 🌟 REAL-TIME 3D FULL-BODY HUMAN AI ROBOT + WHITEBOARD + MARKER + 3D OBJECTS
#    Built with pure Three.js WebGL (zero broken external GLBs, zero leaked keys!)
# -----------------------------------------------------------------------------
def render_3d_human_classroom(
    explanation_text: str,
    topic_title: str = "Ready to Learn",
    obj_mode: str = "auto",
    lang_code: str = "en-IN",
    voice_gender: str = "Female",
    student_name: str = "",
    auto_speak: bool = False,
    height: int = 560,
) -> None:
    resolved_obj = detect_3d_object(topic_title + " " + explanation_text[:120]) if obj_mode == "auto" else obj_mode
    clean_exp = clean_text(explanation_text or f"Hi {student_name or 'friend'}! I am ready with my whiteboard and marker. Ask me any question and I will explain it with a 3D model!")
    board_lines = [line.strip() for line in clean_exp.splitlines() if line.strip()][:9]
    if not board_lines:
        board_lines = [clean_exp[:200]]

    html = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: #0b1120; font-family: 'Segoe UI', system-ui, sans-serif; overflow: hidden; color: #f8fafc; }
  #wrap { position: relative; width: 100%; height: __H__px; border-radius: 20px; overflow: hidden;
          border: 2px solid #38bdf8; box-shadow: 0 12px 36px rgba(2,6,23,0.55); }
  #scene { width: 100%; height: 100%; display: block; cursor: grab; }
  #scene:active { cursor: grabbing; }
  .hud-top {
    position: absolute; top: 12px; left: 14px; right: 14px; display: flex; justify-content: space-between;
    align-items: center; pointer-events: none; z-index: 5;
  }
  .pill {
    background: rgba(15, 23, 42, 0.82); backdrop-filter: blur(8px);
    border: 1px solid rgba(56, 189, 248, 0.55); border-radius: 999px;
    padding: 5px 14px; font-size: 12px; font-weight: 800; color: #e0f2fe;
  }
  .controls {
    position: absolute; bottom: 12px; left: 14px; right: 14px; display: flex; flex-wrap: wrap;
    gap: 8px; align-items: center; justify-content: space-between; z-index: 6;
  }
  .btn-grp { display: flex; gap: 8px; align-items: center; }
  button {
    border: 0; border-radius: 999px; padding: 9px 18px; font-weight: 800; font-size: 13px;
    cursor: pointer; transition: transform 0.08s ease;
  }
  button:active { transform: scale(0.96); }
  #btnSpeak { background: linear-gradient(135deg, #22c55e, #06b6d4); color: #020617; }
  #btnStop  { background: rgba(30,41,59,0.9); color: #f8fafc; border: 1px solid #475569; }
  #btnWrite { background: rgba(56,189,248,0.2); color: #bae6fd; border: 1px solid #38bdf8; }
  .cap {
    flex: 1; min-width: 220px; background: rgba(15,23,42,0.86); color: #f8fafc;
    border: 1px solid rgba(148,163,184,0.35); border-radius: 14px; padding: 8px 14px;
    font-size: 12.5px; font-weight: 600; max-height: 54px; overflow-y: auto;
  }
</style>
</head>
<body>
<div id="wrap">
  <canvas id="scene"></canvas>
  <div class="hud-top">
    <span class="pill">🤖 LEARNI 3D • FULL-BODY HUMAN AI TEACHER</span>
    <span class="pill" id="objBadge">3D MODEL: __OBJLABEL__</span>
  </div>
  <div class="controls">
    <div class="btn-grp">
      <button id="btnSpeak">🔊 Explain & Speak</button>
      <button id="btnWrite">✍️ Rewrite Board</button>
      <button id="btnStop">Stop</button>
    </div>
    <div class="cap" id="capBox">Drag to rotate the 3D classroom!</div>
  </div>
</div>

<script type="importmap">
{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}
</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const SPEAK_TEXT = __TEXT__;
const BOARD_TITLE = __TITLE__;
const BOARD_LINES = __LINES__;
const LOCALE = __LOCALE__;
const GENDER = __GENDER__;
const OBJ_MODE = __OBJMODE__;
const AUTO_SPEAK = __AUTOSPEAK__;

const canvas = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f172a);
scene.fog = new THREE.Fog(0x0f172a, 10, 24);

const camera = new THREE.PerspectiveCamera(40, 1.8, 0.1, 100);
camera.position.set(0.3, 1.85, 5.4);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0.05, 1.25, 0);
controls.enableDamping = true;
controls.minDistance = 2.6;
controls.maxDistance = 9.5;
controls.maxPolarAngle = Math.PI / 2.02;

// Studio lighting
scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x1e293b, 1.55));
const keyLight = new THREE.DirectionalLight(0xffffff, 2.2);
keyLight.position.set(3.5, 6, 4.5);
keyLight.castShadow = true;
scene.add(keyLight);
const rimLight = new THREE.DirectionalLight(0x38bdf8, 1.1);
rimLight.position.set(-4, 3, -3);
scene.add(rimLight);

// Classroom Floor & Back Wall
const floor = new THREE.Mesh(
  new THREE.CircleGeometry(9, 48),
  new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.72, metalness: 0.15 })
);
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

const backWall = new THREE.Mesh(
  new THREE.BoxGeometry(12, 5.2, 0.2),
  new THREE.MeshStandardMaterial({ color: 0x172554, roughness: 0.85 })
);
backWall.position.set(0, 2.6, -2.1);
backWall.receiveShadow = true;
scene.add(backWall);

// Subtle neon floor ring under the robot
const ring = new THREE.Mesh(
  new THREE.RingGeometry(0.68, 0.78, 48),
  new THREE.MeshBasicMaterial({ color: 0x38bdf8, side: THREE.DoubleSide })
);
ring.rotation.x = -Math.PI / 2;
ring.position.set(-1.35, 0.01, 0.1);
scene.add(ring);

// ---------------------------------------------------------------------------
// 3D WHITEBOARD (WITH LIVE HANDWRITING CANVAS TEXTURE)
// ---------------------------------------------------------------------------
const boardCanvas = document.createElement('canvas');
boardCanvas.width = 1024;
boardCanvas.height = 640;
const bctx = boardCanvas.getContext('2d');
const boardTex = new THREE.CanvasTexture(boardCanvas);

function wrapText(ctx, text, maxW) {
  const words = text.split(' ');
  const out = [];
  let line = '';
  for (const w of words) {
    const test = line ? line + ' ' + w : w;
    if (ctx.measureText(test).width > maxW && line) { out.push(line); line = w; }
    else line = test;
  }
  if (line) out.push(line);
  return out;
}

let writeProgress = 1.0;
function drawBoard(progress) {
  bctx.fillStyle = '#f8fafc';
  bctx.fillRect(0, 0, 1024, 640);
  // Subtle grid lines
  bctx.strokeStyle = '#e2e8f0';
  bctx.lineWidth = 1;
  for (let x = 0; x < 1024; x += 64) { bctx.beginPath(); bctx.moveTo(x, 0); bctx.lineTo(x, 640); bctx.stroke(); }
  for (let y = 0; y < 640; y += 64) { bctx.beginPath(); bctx.moveTo(0, y); bctx.lineTo(1024, y); bctx.stroke(); }
  // Title bar
  bctx.fillStyle = '#0f172a';
  bctx.fillRect(0, 0, 1024, 92);
  bctx.fillStyle = '#38bdf8';
  bctx.font = 'bold 40px Segoe UI, Arial';
  bctx.fillText('📘 ' + BOARD_TITLE.slice(0, 38), 36, 60);

  // Body lines revealed smoothly
  bctx.fillStyle = '#1e293b';
  bctx.font = 'bold 31px Segoe UI, Arial';
  const wrapped = [];
  for (const l of BOARD_LINES) {
    for (const wl of wrapText(bctx, l, 940)) wrapped.push(wl);
  }
  const all = wrapped.slice(0, 11);
  const totalChars = all.reduce((a, b) => a + b.length, 0) || 1;
  let remain = Math.floor(totalChars * progress);
  let y = 148;
  for (let i = 0; i < all.length; i++) {
    if (remain <= 0) break;
    const part = all[i].slice(0, remain);
    bctx.fillStyle = i === 0 ? '#0284c7' : '#0f172a';
    bctx.fillText(part, 42, y);
    remain -= all[i].length;
    y += 44;
  }
  boardTex.needsUpdate = true;
}
drawBoard(1.0);

const wbGroup = new THREE.Group();
wbGroup.position.set(0.65, 1.72, -1.25);
const wbFrame = new THREE.Mesh(
  new THREE.BoxGeometry(3.45, 2.2, 0.08),
  new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.4, metalness: 0.65 })
);
wbFrame.castShadow = true;
wbGroup.add(wbFrame);
const wbSurface = new THREE.Mesh(
  new THREE.PlaneGeometry(3.25, 2.02),
  new THREE.MeshStandardMaterial({ map: boardTex, roughness: 0.32 })
);
wbSurface.position.z = 0.045;
wbGroup.add(wbSurface);
// Marker tray
const tray = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.07, 0.16), new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.6 }));
tray.position.set(0, -1.12, 0.09);
wbGroup.add(tray);
scene.add(wbGroup);

// ---------------------------------------------------------------------------
// FULL-BODY 3D HUMAN AI ROBOT (HEAD, EYES, NOSE, SMILE, ARMS, MARKER, LEGS!)
// ---------------------------------------------------------------------------
const skinMat  = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.28, metalness: 0.35 });
const suitMat  = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45, metalness: 0.5 });
const accentMat= new THREE.MeshStandardMaterial({ color: 0x06b6d4, emissive: 0x0891b2, emissiveIntensity: 0.8, roughness: 0.2 });
const eyeMat   = new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0ea5e9, emissiveIntensity: 1.4 });
const darkMat  = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.35 });

const robot = new THREE.Group();
robot.position.set(-1.35, 0, 0.1);
robot.rotation.y = 0.32;

// Legs (Left & Right with Thighs, Knees, Shins, Shoes)
function makeLeg(x) {
  const g = new THREE.Group();
  g.position.set(x, 0.92, 0);
  const thigh = new THREE.Mesh(new THREE.CapsuleGeometry(0.11, 0.3, 8, 16), suitMat);
  thigh.position.y = -0.22; thigh.castShadow = true; g.add(thigh);
  const knee = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), accentMat);
  knee.position.y = -0.45; g.add(knee);
  const shin = new THREE.Mesh(new THREE.CapsuleGeometry(0.095, 0.28, 8, 16), skinMat);
  shin.position.y = -0.68; shin.castShadow = true; g.add(shin);
  const shoe = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.1, 0.32), darkMat);
  shoe.position.set(0, -0.87, 0.06); shoe.castShadow = true; g.add(shoe);
  return g;
}
robot.add(makeLeg(-0.16));
robot.add(makeLeg(0.16));

// Pelvis & Torso
const pelvis = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.2, 0.18, 20), suitMat);
pelvis.position.y = 0.96; robot.add(pelvis);

const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.29, 0.42, 10, 20), skinMat);
torso.scale.set(1.05, 1.0, 0.68);
torso.position.y = 1.38; torso.castShadow = true; robot.add(torso);

// Jacket collar & glowing AI heart core
const core = new THREE.Mesh(new THREE.CylinderGeometry(0.095, 0.095, 0.04, 24), eyeMat);
core.rotation.x = Math.PI / 2; core.position.set(0, 1.44, 0.205); robot.add(core);

// Neck
const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.1, 0.18, 16), suitMat);
neck.position.y = 1.76; robot.add(neck);

// Head Group (Eyes, Eyebrows, Sculpted Nose, Warm Smile, Ears)
const headGroup = new THREE.Group();
headGroup.position.set(0, 2.02, 0);

const head = new THREE.Mesh(new THREE.SphereGeometry(0.255, 28, 24), skinMat);
head.scale.set(0.92, 1.06, 0.95); head.castShadow = true; headGroup.add(head);

// Visor / subtle face frame
const hairCap = new THREE.Mesh(
  new THREE.SphereGeometry(0.262, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.46),
  suitMat
);
hairCap.scale.set(0.95, 1.06, 0.98); headGroup.add(hairCap);

// Ears / AI audio pods
[-0.24, 0.24].forEach(ex => {
  const ear = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.07, 14), accentMat);
  ear.rotation.z = Math.PI / 2; ear.position.set(ex, 0.0, 0.0); headGroup.add(ear);
});

// Expressive Glowing Human Eyes (blink in loop)
const eyeL = new THREE.Mesh(new THREE.SphereGeometry(0.044, 16, 12), eyeMat);
eyeL.position.set(-0.088, 0.045, 0.215); headGroup.add(eyeL);
const eyeR = eyeL.clone();
eyeR.position.x = 0.088; headGroup.add(eyeR);
const pupilL = new THREE.Mesh(new THREE.SphereGeometry(0.018, 12, 10), new THREE.MeshBasicMaterial({ color: 0xffffff }));
pupilL.position.set(-0.088, 0.052, 0.252); headGroup.add(pupilL);
const pupilR = pupilL.clone(); pupilR.position.x = 0.088; headGroup.add(pupilR);

// Sculpted Nose
const nose = new THREE.Mesh(new THREE.ConeGeometry(0.032, 0.085, 12), skinMat);
nose.rotation.x = Math.PI * 0.46; nose.position.set(0, -0.02, 0.245); headGroup.add(nose);

// Warm Smiling Mouth (opens while speaking!)
const smile = new THREE.Mesh(
  new THREE.TorusGeometry(0.072, 0.016, 10, 20, Math.PI),
  new THREE.MeshStandardMaterial({ color: 0x22c55e, emissive: 0x16a34a, emissiveIntensity: 0.9 })
);
smile.rotation.z = Math.PI;
smile.position.set(0, -0.075, 0.22);
headGroup.add(smile);

robot.add(headGroup);

// Left Arm (relaxed friendly gesture)
const armL = new THREE.Group();
armL.position.set(-0.37, 1.62, 0);
const upperL = new THREE.Mesh(new THREE.CapsuleGeometry(0.072, 0.28, 8, 14), suitMat);
upperL.position.y = -0.18; armL.add(upperL);
const handL = new THREE.Mesh(new THREE.SphereGeometry(0.075, 14, 12), skinMat);
handL.position.y = -0.46; armL.add(handL);
armL.rotation.z = -0.16;
robot.add(armL);

// Right Arm holding a GLOWING MARKER (writes on the whiteboard!)
const armR = new THREE.Group();
armR.position.set(0.37, 1.62, 0);
const upperR = new THREE.Mesh(new THREE.CapsuleGeometry(0.072, 0.28, 8, 14), suitMat);
upperR.position.y = -0.18; upperR.castShadow = true; armR.add(upperR);
const forearmR = new THREE.Group();
forearmR.position.set(0, -0.34, 0);
const lowerR = new THREE.Mesh(new THREE.CapsuleGeometry(0.064, 0.25, 8, 14), skinMat);
lowerR.position.y = -0.15; forearmR.add(lowerR);
const handR = new THREE.Mesh(new THREE.SphereGeometry(0.075, 14, 12), skinMat);
handR.position.y = -0.32; forearmR.add(handR);

// MARKER in the robot's hand!
const marker = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.28, 12), new THREE.MeshStandardMaterial({ color: 0x0ea5e9, metalness: 0.4 }));
marker.rotation.x = Math.PI / 2;
marker.position.set(0, -0.32, 0.14);
const tip = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.07, 12), new THREE.MeshBasicMaterial({ color: 0x22c55e }));
tip.rotation.x = Math.PI / 2;
tip.position.set(0, -0.32, 0.30);
forearmR.add(marker); forearmR.add(tip);

armR.add(forearmR);
armR.rotation.x = -0.75;
armR.rotation.z = 0.22;
forearmR.rotation.x = -0.55;
robot.add(armR);

scene.add(robot);

// ---------------------------------------------------------------------------
// REAL-LIFE 3D TEACHING OBJECTS (FLOATING ON HOLOGRAM PEDESTAL)
// ---------------------------------------------------------------------------
const pedestal = new THREE.Mesh(
  new THREE.CylinderGeometry(0.55, 0.65, 0.16, 32),
  new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.7, roughness: 0.25 })
);
pedestal.position.set(2.15, 0.08, 0.55);
scene.add(pedestal);
const pedGlow = new THREE.Mesh(
  new THREE.RingGeometry(0.45, 0.54, 32),
  new THREE.MeshBasicMaterial({ color: 0x22c55e, side: THREE.DoubleSide })
);
pedGlow.rotation.x = -Math.PI / 2; pedGlow.position.set(2.15, 0.17, 0.55); scene.add(pedGlow);

const objGroup = new THREE.Group();
objGroup.position.set(2.15, 1.15, 0.55);

if (OBJ_MODE === 'solar') {
  const sun = new THREE.Mesh(new THREE.SphereGeometry(0.24, 24, 20), new THREE.MeshBasicMaterial({ color: 0xfacc15 }));
  objGroup.add(sun);
  const earth = new THREE.Mesh(new THREE.SphereGeometry(0.1, 20, 16), new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.4 }));
  earth.position.x = 0.52; objGroup.add(earth);
  const saturn = new THREE.Mesh(new THREE.SphereGeometry(0.13, 20, 16), new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.5 }));
  saturn.position.set(-0.56, 0.12, 0.25);
  const sRing = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.025, 8, 32), new THREE.MeshBasicMaterial({ color: 0xfde68a }));
  sRing.rotation.x = 1.1; saturn.add(sRing); objGroup.add(saturn);
} else if (OBJ_MODE === 'prism') {
  const prism = new THREE.Mesh(
    new THREE.ConeGeometry(0.42, 0.65, 3),
    new THREE.MeshPhysicalMaterial({ color: 0xe0f2fe, transparent: true, opacity: 0.62, roughness: 0.08, metalness: 0.1 })
  );
  objGroup.add(prism);
  const colors = [0xef4444, 0xf97316, 0xfacc15, 0x22c55e, 0x0ea5e9, 0x8b5cf6];
  colors.forEach((col, i) => {
    const ray = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.72, 8), new THREE.MeshBasicMaterial({ color: col }));
    ray.rotation.z = -1.25 - i * 0.08; ray.position.set(0.45, -0.05 - i * 0.06, 0);
    objGroup.add(ray);
  });
} else if (OBJ_MODE === 'atom') {
  const nuc = new THREE.Mesh(new THREE.SphereGeometry(0.16, 20, 16), new THREE.MeshStandardMaterial({ color: 0xf43f5e, emissive: 0xbe123c, emissiveIntensity: 0.6 }));
  objGroup.add(nuc);
  [0, 1.05, 2.1].forEach((rot, idx) => {
    const orb = new THREE.Mesh(new THREE.TorusGeometry(0.48, 0.014, 10, 40), new THREE.MeshBasicMaterial({ color: 0x38bdf8 }));
    orb.rotation.set(rot, idx * 0.9, 0.4);
    const elec = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 10), new THREE.MeshBasicMaterial({ color: 0x22c55e }));
    elec.position.set(0.48, 0, 0); orb.add(elec); objGroup.add(orb);
  });
} else if (OBJ_MODE === 'cell') {
  const mem = new THREE.Mesh(new THREE.SphereGeometry(0.44, 24, 20), new THREE.MeshStandardMaterial({ color: 0x22c55e, transparent: true, opacity: 0.42 }));
  objGroup.add(mem);
  const nuc = new THREE.Mesh(new THREE.SphereGeometry(0.16, 18, 16), new THREE.MeshStandardMaterial({ color: 0xa855f7 }));
  objGroup.add(nuc);
  for (let i = 0; i < 6; i++) {
    const org = new THREE.Mesh(new THREE.CapsuleGeometry(0.04, 0.08, 6, 10), new THREE.MeshStandardMaterial({ color: 0xf59e0b }));
    org.position.set(Math.cos(i) * 0.27, Math.sin(i * 1.7) * 0.22, Math.sin(i) * 0.25);
    objGroup.add(org);
  }
} else if (OBJ_MODE === 'geometry') {
  const cube = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), new THREE.MeshStandardMaterial({ color: 0x0ea5e9, wireframe: false, transparent: true, opacity: 0.85 }));
  cube.position.x = -0.22; objGroup.add(cube);
  const pyr = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.5, 4), new THREE.MeshStandardMaterial({ color: 0x22c55e }));
  pyr.position.x = 0.28; objGroup.add(pyr);
} else if (OBJ_MODE === 'physics') {
  const magnet = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.075, 14, 28, Math.PI * 1.35), new THREE.MeshStandardMaterial({ color: 0xef4444 }));
  objGroup.add(magnet);
  const wave = new THREE.Mesh(new THREE.TorusGeometry(0.48, 0.015, 8, 40), new THREE.MeshBasicMaterial({ color: 0x38bdf8 }));
  wave.rotation.x = Math.PI / 2; objGroup.add(wave);
} else {
  const globe = new THREE.Mesh(new THREE.SphereGeometry(0.38, 28, 22), new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.35, metalness: 0.2 }));
  objGroup.add(globe);
  const wire = new THREE.Mesh(new THREE.SphereGeometry(0.41, 12, 10), new THREE.MeshBasicMaterial({ color: 0x38bdf8, wireframe: true }));
  objGroup.add(wire);
}
scene.add(objGroup);

// ---------------------------------------------------------------------------
// SPEECH + WRITING + ANIMATION LOOP
// ---------------------------------------------------------------------------
let isTalking = false;
let isWriting = false;

function speakLesson() {
  if (!('speechSynthesis' in window)) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(SPEAK_TEXT.slice(0, 900));
  u.lang = LOCALE;
  const vs = speechSynthesis.getVoices(), p = LOCALE.split('-')[0].toLowerCase();
  const match = vs.find(v => v.lang && v.lang.toLowerCase() === LOCALE.toLowerCase())
             || vs.find(v => v.lang && v.lang.toLowerCase().startsWith(p))
             || vs[0];
  if (match) u.voice = match;
  u.pitch = GENDER === 'Male' ? 0.92 : 1.08;
  u.rate = 0.98;
  u.onstart = () => { isTalking = true; isWriting = true; writeProgress = 0.02; document.getElementById('capBox').textContent = SPEAK_TEXT.slice(0, 220); };
  u.onend = () => { isTalking = false; isWriting = false; drawBoard(1.0); };
  u.onerror = () => { isTalking = false; isWriting = false; };
  speechSynthesis.speak(u);
}

document.getElementById('btnSpeak').onclick = speakLesson;
document.getElementById('btnStop').onclick = () => { speechSynthesis.cancel(); isTalking = false; isWriting = false; };
document.getElementById('btnWrite').onclick = () => { isWriting = true; writeProgress = 0.02; };
if (AUTO_SPEAK) setTimeout(speakLesson, 350);

function resize() {
  const w = canvas.parentElement.clientWidth || 800;
  const h = canvas.parentElement.clientHeight || __H__;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize); resize();

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const t = clock.elapsedTime;
  controls.update();

  // Rotate real-life 3D teaching object gently
  objGroup.rotation.y = t * 0.65;
  objGroup.position.y = 1.15 + Math.sin(t * 2.0) * 0.09;

  // Natural blinking
  const blink = (t % 4.5 > 4.35) ? 0.12 : 1.0;
  eyeL.scale.y = blink; eyeR.scale.y = blink;

  // Smile / talking mouth movement
  if (isTalking) {
    smile.scale.y = 1.0 + Math.abs(Math.sin(t * 14)) * 0.9;
    headGroup.rotation.y = 0.18 + Math.sin(t * 2.2) * 0.14;
  } else {
    smile.scale.y = 1.0;
    headGroup.rotation.y = 0.12 + Math.sin(t * 0.8) * 0.06;
  }

  // Robot marker arm writes smoothly across whiteboard!
  if (isWriting) {
    writeProgress = Math.min(1.0, writeProgress + 0.0045);
    drawBoard(writeProgress);
    armR.rotation.x = -1.25 + Math.sin(t * 9) * 0.18;
    armR.rotation.z = 0.35 + Math.cos(t * 6) * 0.22;
    if (writeProgress >= 1.0 && !isTalking) isWriting = false;
  } else {
    armR.rotation.x = -0.68 + Math.sin(t * 1.4) * 0.08;
    armR.rotation.z = 0.22 + Math.cos(t * 1.2) * 0.05;
  }

  renderer.render(scene, camera);
});
</script>
</body>
</html>
"""
    filled = (
        html.replace("__H__", str(height))
            .replace("__OBJLABEL__", resolved_obj.upper())
            .replace("__TEXT__", json.dumps(clean_exp))
            .replace("__TITLE__", json.dumps(topic_title))
            .replace("__LINES__", json.dumps(board_lines))
            .replace("__LOCALE__", json.dumps(lang_code))
            .replace("__GENDER__", json.dumps(voice_gender))
            .replace("__OBJMODE__", json.dumps(resolved_obj))
            .replace("__AUTOSPEAK__", "true" if auto_speak else "false")
    )
    components.html(filled, height=height + 8)


# -----------------------------------------------------------------------------
# SERVER-SIDE AI LAYER (GROQ + TAVILY + WHISPER)
# -----------------------------------------------------------------------------
def extract_json(raw: str) -> Optional[Dict[str, Any]]:
    try: return json.loads(raw)
    except Exception:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            try: return json.loads(m.group(0))
            except Exception: return None
    return None


def tavily_facts(query: str) -> str:
    if not TAVILY_KEY or not query.strip(): return ""
    try:
        payload = json.dumps({"api_key": TAVILY_KEY, "query": query[:300], "search_depth": "basic", "max_results": 3, "include_answer": True}).encode("utf-8")
        req = urllib.request.Request("https://api.tavily.com/search", data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=12) as r:
            d = json.loads(r.read().decode("utf-8"))
        out = [str(d["answer"])] if d.get("answer") else []
        for it in d.get("results", [])[:2]:
            if it.get("content"): out.append(str(it["content"])[:400])
        return " ".join(out).strip()
    except Exception: return ""


def groq_chat(messages: List[Dict[str, Any]], model: str = TEXT_MODEL, temperature: float = 0.65, max_tokens: int = 1100, json_mode: bool = False) -> str:
    if not GROQ_KEY: return "GROQ_API_KEY is missing. Set it in .streamlit/secrets.toml or environment variables."
    body: Dict[str, Any] = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    if json_mode: body["response_format"] = {"type": "json_object"}
    try:
        req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {GROQ_KEY}", "User-Agent": "LEARNIVERSE-3D/4.0"})
        with urllib.request.urlopen(req, timeout=45) as r:
            return str(json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"])
    except urllib.error.HTTPError as e: return f"API error ({e.code}): {e.read().decode('utf-8', errors='ignore')[:220]}"
    except Exception as e: return f"Connection problem: {e}"


def groq_transcribe(audio_bytes: bytes, filename: str = "voice.wav", lang_hint: str = "") -> str:
    if not GROQ_KEY: return ""
    boundary = "----Learniverse3DBoundary"
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="model"\r\n\r\n{WHISPER_MODEL}\r\n'.encode("utf-8")]
    if lang_hint and len(lang_hint) == 2:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="language"\r\n\r\n{lang_hint}\r\n'.encode("utf-8"))
    parts.append((f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode("utf-8") + audio_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8"))
    try:
        req = urllib.request.Request("https://api.groq.com/openai/v1/audio/transcriptions", data=b"".join(parts),
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "Authorization": f"Bearer {GROQ_KEY}"})
        with urllib.request.urlopen(req, timeout=35) as r:
            return str(json.loads(r.read().decode("utf-8")).get("text", "")).strip()
    except Exception: return ""


def build_prompt(s: Dict[str, Any]) -> str:
    return (
        f"You are LEARNI, a warm, smiling 3D Human AI Robot teacher standing beside a whiteboard with a marker and a 3D model.\n"
        f"Student: {s.get('name') or 'friend'} | {s.get('grade')} | Board: {s.get('board')}.\n"
        f"Language: {s.get('language')} | Style: {s.get('style')} | Pace: {s.get('pace')} | Mood: {s.get('current_mood')}.\n"
        f"Weak topics: {s.get('weak_topics') or 'None yet'} | Last topic: {s.get('last_topic') or 'None yet'}.\n"
        "Rules: Comfort first if sad/tired; celebrate wins; write concise whiteboard-friendly lines (1 line per step); "
        "always start with a real-life example, then step-by-step explanation, then 1 practice question. "
        "Never use dollar signs, LaTeX, asterisks, or hash markdown."
    )


def teach_with_memory(sid: str, prompt: str, mode: str = "type", image_bytes: Optional[bytes] = None,
                      image_type: Optional[str] = None, use_search: bool = True, topic_label: str = "") -> str:
    s = load_student(sid)
    if not can_use_ai(sid, s.get("plan", "Free")):
        return f"Free daily limit reached ({FREE_DAILY_LIMIT}/{FREE_DAILY_LIMIT}). Switch to Premium in sidebar."
    msgs: List[Dict[str, Any]] = [{"role": "system", "content": build_prompt(s)}]
    if not image_bytes:
        for h in get_recent_messages(sid, limit=8):
            if h["role"] in ("user", "assistant"): msgs.append({"role": h["role"], "content": h["content"][:850]})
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
        increment_daily_usage(sid)
        award_reward(sid, xp_gain=10, gems_gain=2)
        save_message(sid, mode, "user", prompt, topic_label or prompt[:60])
        save_message(sid, mode, "assistant", reply, topic_label or prompt[:60])
        upsert_student(sid, last_topic=(topic_label or prompt[:80]))
    return reply


def generate_custom_syllabus(grade: str, board: str, language: str) -> Optional[Dict[str, List[str]]]:
    raw = groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON object mapping subject names to lists of chapter titles."},
         {"role": "user", "content": f"Complete core syllabus for {grade}, {board} curriculum, titles in {language}. Return 4 subjects with 6-8 chapters each."}],
        temperature=0.3, max_tokens=1400, json_mode=True,
    )
    d = extract_json(raw)
    return {str(k): [str(x) for x in v[:10]] for k, v in d.items() if isinstance(v, list) and v} if isinstance(d, dict) and d else None


def generate_bite_lesson(s: Dict[str, Any], topic: str, num_steps: int = 4) -> Optional[Dict[str, Any]]:
    raw = groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."},
         {"role": "user", "content": f"Duolingo-style lesson for '{topic}' ({s['grade']}, {s['board']}, {s['language']}). "
          f"JSON: {{\"topic\":\"...\",\"hook\":\"real-life example\",\"steps\":[{{\"q\":\"...\",\"options\":[\"A\",\"B\",\"C\",\"D\"],\"answer_index\":0,\"tip\":\"...\"}}]}} with {num_steps} steps."}],
        temperature=0.45, max_tokens=1500, json_mode=True,
    )
    return extract_json(raw)


def generate_exam_paper(s: Dict[str, Any], topic: str, num_q: int = 5) -> Optional[Dict[str, Any]]:
    raw = groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."},
         {"role": "user", "content": f"{num_q}-question MCQ mock test on '{topic}' ({s['grade']}, {s['board']}, {s['language']}). "
          'JSON: {"topic":"...","questions":[{"q":"...","options":["A) ...","B) ...","C) ...","D) ..."],"answer_index":0,"explanation":"..."}]}'}],
        temperature=0.4, max_tokens=1500, json_mode=True,
    )
    return extract_json(raw)


def generate_flashcards(s: Dict[str, Any], topic: str, count: int = 5) -> List[Dict[str, str]]:
    d = extract_json(groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."},
         {"role": "user", "content": f"{count} flashcards with catchy mnemonics for '{topic}' ({s['grade']}, {s['language']}). "
          'JSON: {"cards":[{"front":"...","back":"...","mnemonic":"..."}]}'}],
        temperature=0.55, max_tokens=1200, json_mode=True,
    ))
    return d.get("cards", []) if isinstance(d, dict) and isinstance(d.get("cards"), list) else []


def canvas_rgba_to_png_bytes(image_data: Any) -> Optional[bytes]:
    try:
        from PIL import Image
        buf = io.BytesIO()
        Image.fromarray(image_data.astype("uint8"), "RGBA").convert("RGB").save(buf, format="PNG")
        return buf.getvalue()
    except Exception: return None


# -----------------------------------------------------------------------------
# INIT & FIRST-RUN WELCOME ONBOARDING WINDOW
# -----------------------------------------------------------------------------
init_db()
if "active_student_id" not in st.session_state:
    st.session_state["active_student_id"] = "student1"
student_id = st.session_state["active_student_id"]
S = load_student(student_id)

if not int(S.get("onboarded", 0)) or st.session_state.get("show_welcome", False):
    st.markdown(
        """<div class="lv-welcome">
        <h1>👋 Welcome to LEARNIVERSE 3D AI</h1>
        <p>Meet your Full-Body 3D Human AI Robot Teacher — with eyes, nose, smiling lips, hands, marker, whiteboard, and live 3D objects!</p>
        </div>""", unsafe_allow_html=True,
    )
    render_3d_human_classroom(
        explanation_text="Hello! I am LEARNI, your 3D Human AI Teacher.\nI have my whiteboard, marker, and 3D models ready!\nTell me your name, class, and board below to load your full syllabus!",
        topic_title="Welcome to LEARNIVERSE 3D",
        obj_mode="solar",
        lang_code=LANGUAGES.get(S.get("language", "English (India)"), "en-IN"),
        voice_gender=S.get("voice", "Female"),
        auto_speak=False,
        height=420,
    )
    with st.form("welcome_form"):
        st.markdown("### 🚀 Tell Me About You to Unlock Your Complete Syllabus")
        w1, w2 = st.columns(2)
        with w1:
            w_name = st.text_input("Your Name", value=S.get("name", ""), placeholder="e.g., Aarav, Diya, Kiran")
            w_grade = st.selectbox("Your Class / Grade", GRADES, index=GRADES.index(S.get("grade", "Class 10")) if S.get("grade") in GRADES else 9)
            w_board = st.selectbox("Board / Curriculum", BOARDS, index=BOARDS.index(S.get("board", "NCERT / CBSE")) if S.get("board") in BOARDS else 0)
        with w2:
            langs = list(LANGUAGES.keys())
            w_lang = st.selectbox("Language (52 supported)", langs, index=langs.index(S.get("language", "English (India)")) if S.get("language") in langs else 0)
            w_style = st.selectbox("Teacher Style", ["Friendly", "Strict", "Funny", "Calm"], index=0)
            w_voice = st.selectbox("Voice", ["Female", "Male", "Default"], index=0)
        w_ai = st.checkbox("✨ Customize full syllabus with AI (requires GROQ_API_KEY)", value=bool(GROQ_KEY))
        go_w = st.form_submit_button("Start & Load My Complete Syllabus 🚀", type="primary", use_container_width=True)

    if go_w:
        syl = FULL_SYLLABUS.get(w_grade, FULL_SYLLABUS["Class 10"])
        if w_ai and GROQ_KEY:
            with st.spinner(f"Loading complete {w_grade} ({w_board}) syllabus..."):
                ai_syl = generate_custom_syllabus(w_grade, w_board, w_lang)
                if ai_syl: syl = ai_syl
        upsert_student(student_id, onboarded=1, name=w_name.strip() or "Champion", grade=w_grade,
                       board=w_board, language=w_lang, style=w_style, voice=w_voice, syllabus_json=json.dumps(syl))
        st.session_state["show_welcome"] = False
        st.session_state["pending_sfx"] = "levelup"
        st.rerun()
    st.stop()

# -----------------------------------------------------------------------------
# SIDEBAR & TOP HUD
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🤖 LEARNI 3D Profile")
    new_sid = st.text_input("Student ID", value=student_id).strip() or "student1"
    if new_sid != student_id:
        st.session_state["active_student_id"] = new_sid
        st.rerun()
    if st.button("👋 Re-open Welcome / Change Class", use_container_width=True):
        st.session_state["show_welcome"] = True
        st.rerun()

    S = load_student(student_id)
    name = st.text_input("Name", value=S.get("name", ""))
    pace = st.selectbox("Pace", ["Slow", "Normal", "Fast"], index=["Slow", "Normal", "Fast"].index(S.get("pace", "Normal")) if S.get("pace") in ("Slow", "Normal", "Fast") else 1)
    langs = list(LANGUAGES.keys())
    language = st.selectbox("Language", langs, index=langs.index(S.get("language", "English (India)")) if S.get("language") in langs else 0)
    lang_code = LANGUAGES[language]
    voice = st.selectbox("Voice", ["Female", "Male", "Default"], index=["Female", "Male", "Default"].index(S.get("voice", "Female")) if S.get("voice") in ("Female", "Male", "Default") else 0)
    weak_topics = st.text_input("Weak Topics", value=S.get("weak_topics", ""))
    sound_fx = st.toggle("🔊 Sound FX", value=bool(S.get("sound_fx", 1)))
    plan = st.radio("Plan (Demo)", ["Free", "Premium"], index=0 if S.get("plan", "Free") == "Free" else 1, horizontal=True)
    upsert_student(student_id, name=name, pace=pace, language=language, voice=voice, weak_topics=weak_topics, sound_fx=int(sound_fx), plan=plan)

    st.divider()
    used_today = get_daily_usage(student_id)
    if plan == "Free":
        st.caption(f"Free Quota Today: **{used_today}/{FREE_DAILY_LIMIT}**")
        st.progress(min(1.0, used_today / FREE_DAILY_LIMIT))
    else:
        st.caption(f"⭐ Premium Unlimited • Used: **{used_today}**")
    if int(S.get("hearts", MAX_HEARTS)) < MAX_HEARTS and st.button("💎 Refill Hearts (20 Gems)", use_container_width=True):
        if refill_hearts(student_id, 20): st.rerun()
        else: st.warning("Need 20 Gems!")
    st.caption(f"Groq: {'✅' if GROQ_KEY else '❌ Missing'} | Tavily: {'✅' if TAVILY_KEY else '⚠️ Optional'}")

S = load_student(student_id)
lvl, lvl_xp, lvl_max = compute_level(int(S.get("xp", 0)))
league_name, league_icon = compute_league(int(S.get("xp", 0)))
sfx_on = bool(S.get("sound_fx", 1))
syllabus = get_student_syllabus(S)

st.markdown(
    f"""<div class="lv-hud">
      <div class="lv-hud-brand">🤖 LEARNIVERSE 3D <span style="font-size:0.8rem;color:#64748b;">{S['name']} • {S['grade']} ({S['board']})</span></div>
      <div class="lv-stats">
        <span class="lv-stat lv-streak">🔥 {S['streak']}</span>
        <span class="lv-stat lv-xp">⚡ {S['xp']} XP</span>
        <span class="lv-stat lv-gems">💎 {S['gems']}</span>
        <span class="lv-stat lv-hearts">❤️ {S['hearts']}/{MAX_HEARTS}</span>
        <span class="lv-stat lv-league">{league_icon} {league_name}</span>
      </div>
    </div>""", unsafe_allow_html=True,
)
if st.session_state.get("pending_sfx"):
    play_sound_fx(st.session_state.pop("pending_sfx"), sfx_on)

tabs = st.tabs([
    "📚 Complete Syllabus",
    "📹 3D Video Call Studio",
    "🎨 Draw Whiteboard",
    "📝 Exam Mode",
    "🧠 Memory Cards",
    "💛 Daily Check-In",
])

# =============================================================================
# TAB 1: COMPLETE ALL-SUBJECTS SYLLABUS (EVERY SUBJECT & CHAPTER VISIBLE!)
# =============================================================================
with tabs[0]:
    total_ch = sum(len(v) for v in syllabus.values())
    done_nodes = get_completed_nodes(student_id)
    st.markdown(f"### 📚 Complete {S['grade']} ({S['board']}) Syllabus — {len(syllabus)} Subjects, {total_ch} Chapters")
    st.caption("Click **3D Teach** to open the chapter in the 3D Video Call Studio with the Human AI Robot, whiteboard, and 3D model — or **Quiz** for a Duolingo-style XP lesson.")

    if GROQ_KEY and st.button("🔄 Regenerate Full Syllabus with AI"):
        with st.spinner("Refreshing full syllabus..."):
            ns = generate_custom_syllabus(S["grade"], S["board"], S["language"])
            if ns:
                upsert_student(student_id, syllabus_json=json.dumps(ns))
                st.rerun()

    for sub, chapters in syllabus.items():
        done_in_sub = sum(1 for ch in chapters if f"{S['grade']}_{sub}_{ch}".lower().replace(" ", "_") in done_nodes)
        st.markdown(f"<div class='lv-sub-head'>{sub} — {done_in_sub}/{len(chapters)} Chapters Completed</div>", unsafe_allow_html=True)
        for idx, ch in enumerate(chapters):
            nid = f"{S['grade']}_{sub}_{ch}".lower().replace(" ", "_")
            c_txt, c_3d, c_qz = st.columns([4, 1.3, 1.3])
            c_txt.markdown(f"**{'✅' if nid in done_nodes else '📘'} {idx+1}. {ch}**")
            if c_3d.button("📹 3D Teach", key=f"t3d_{sub}_{idx}", use_container_width=True):
                with st.spinner(f"Preparing 3D lesson for {ch}..."):
                    ans = teach_with_memory(
                        student_id,
                        f"Teach {S['grade']} {sub} chapter '{ch}' clearly for the whiteboard. "
                        "Give short crisp lines: real-life example first, then 3-4 step-by-step points, then 1 quick question.",
                        mode="video", topic_label=f"{sub}: {ch}",
                    )
                st.session_state["studio_topic"] = f"{sub}: {ch}"
                st.session_state["studio_text"] = ans
                st.session_state["studio_autospeak"] = True
                st.success(f"Loaded '{ch}'! Click the **📹 3D Video Call Studio** tab to watch LEARNI explain it on the 3D whiteboard!")
            if c_qz.button("⚡ Quiz", key=f"qz_{sub}_{idx}", type="secondary" if nid in done_nodes else "primary", use_container_width=True):
                with st.spinner(f"Building Duolingo-style quiz for {ch}..."):
                    les = generate_bite_lesson(S, f"{S['grade']} {sub}: {ch}", num_steps=4)
                if les and les.get("steps"):
                    st.session_state["active_lesson"] = les
                    st.session_state["active_node_id"] = nid
                    st.session_state["ls_step"] = 0
                    st.session_state["ls_ok"] = 0
                    st.session_state["ls_fb"] = None
                    st.rerun()

    # Inline Duolingo-style lesson runner
    les = st.session_state.get("active_lesson")
    if les and les.get("steps"):
        st.divider()
        steps = les["steps"]
        si = int(st.session_state.get("ls_step", 0))
        st.progress(min(1.0, si / len(steps)))
        if si < len(steps):
            cur = steps[si]
            st.markdown(f"### Step {si+1}/{len(steps)}: {cur.get('q','')}")
            pick = st.radio("Pick answer:", cur.get("options", []), index=None, key=f"lsr_{si}")
            fb = st.session_state.get("ls_fb")
            if fb:
                st.markdown(f"<div class='{'lv-ok' if fb['ok'] else 'lv-no'}'>{fb['msg']}</div>", unsafe_allow_html=True)
                if st.button("CONTINUE ➡️", type="primary"):
                    st.session_state["ls_step"] = si + 1
                    st.session_state["ls_fb"] = None
                    st.rerun()
            elif st.button("CHECK ANSWER", type="primary", disabled=(pick is None)):
                opts, ci = cur.get("options", []), int(cur.get("answer_index", 0))
                if (opts.index(pick) if pick in opts else -1) == ci:
                    st.session_state["ls_ok"] = int(st.session_state.get("ls_ok", 0)) + 1
                    award_reward(student_id, xp_gain=10, gems_gain=2)
                    st.session_state["ls_fb"] = {"ok": True, "msg": f"🎉 Correct! +10 XP — {cur.get('tip','')}"}
                    st.session_state["pending_sfx"] = "correct"
                else:
                    if S["plan"] == "Free": lose_heart(student_id)
                    st.session_state["ls_fb"] = {"ok": False, "msg": f"💡 Correct: {opts[ci] if 0<=ci<len(opts) else ''}. {cur.get('tip','')}"}
                    st.session_state["pending_sfx"] = "wrong"
                st.rerun()
        else:
            mark_node_completed(student_id, st.session_state.get("active_node_id", ""))
            award_reward(student_id, xp_gain=25, gems_gain=15, complete_lesson=True)
            st.balloons()
            play_sound_fx("levelup", sfx_on)
            st.success(f"🏆 Chapter complete! {st.session_state.get('ls_ok',0)}/{len(steps)} correct • +25 XP • +15 Gems!")
            if st.button("Close Lesson", type="primary"):
                st.session_state.pop("active_lesson", None)
                st.rerun()

# =============================================================================
# TAB 2: 3D VIDEO CALL STUDIO (FULL-BODY ROBOT + WHITEBOARD + 3D OBJECTS)
# =============================================================================
with tabs[1]:
    top_l, top_r = st.columns([3, 1.5])
    with top_l:
        st.markdown("### 📹 Live 3D Video Call Studio")
    with top_r:
        obj_choice = st.selectbox(
            "3D Teaching Object:",
            ["auto", "solar", "prism", "atom", "cell", "geometry", "physics", "globe"],
            help="Auto picks a matching 3D object based on your topic!",
        )

    topic_show = st.session_state.get("studio_topic") or S.get("last_topic") or f"{S['grade']} Interactive Lesson"
    text_show = st.session_state.get("studio_text") or (
        f"Hello {S['name']}! I am LEARNI, smiling and ready with my marker!\n"
        f"Ask me any {S['grade']} question below.\n"
        "I will write the steps on this whiteboard and show a 3D model!"
    )
    auto_sp = bool(st.session_state.pop("studio_autospeak", False))

    render_3d_human_classroom(
        explanation_text=text_show,
        topic_title=topic_show,
        obj_mode=obj_choice,
        lang_code=lang_code,
        voice_gender=voice,
        student_name=S["name"],
        auto_speak=auto_sp,
        height=540,
    )

    ask_way = st.radio("Ask LEARNI using:", ["Type", "Speak (Mic)", "Photo of Question"], horizontal=True)
    p_txt, img_b, img_t, go = "", None, None, False
    if ask_way == "Type":
        p_txt = st.text_input(f"Ask in {language} (LEARNI writes it on the 3D whiteboard!):", placeholder="e.g., Explain refraction through a glass prism...")
        go = st.button("🚀 Explain on 3D Whiteboard (+10 XP)", type="primary")
    elif ask_way == "Speak (Mic)":
        aud = st.audio_input("Record your voice")
        if aud is not None:
            with st.spinner("Transcribing..."):
                heard = groq_transcribe(aud.getvalue(), "q.wav", lang_code.split("-")[0])
            if heard:
                p_txt = st.text_input("Heard:", value=heard)
                go = st.button("🚀 Send Voice Question", type="primary")
    else:
        ph = st.file_uploader("Upload question photo", type=["png", "jpg", "jpeg"])
        p_txt = st.text_input("Instruction:", value="Explain this question in short clear whiteboard lines.")
        if ph is not None:
            img_b, img_t = ph.getvalue(), ph.type
            go = st.button("📷 Solve Photo on 3D Whiteboard", type="primary")

    if go and p_txt.strip():
        with st.spinner("LEARNI is writing on the 3D whiteboard..."):
            ans = teach_with_memory(student_id, p_txt.strip(), mode="video", image_bytes=img_b, image_type=img_t, use_search=(img_b is None))
        st.session_state["studio_topic"] = p_txt.strip()[:42]
        st.session_state["studio_text"] = ans
        st.session_state["studio_autospeak"] = True
        st.session_state["pending_sfx"] = "correct"
        st.rerun()

# =============================================================================
# TAB 3: INTERACTIVE DRAWING WHITEBOARD
# =============================================================================
with tabs[2]:
    st.subheader("🎨 Student Drawing Whiteboard")
    wl, wr = st.columns([3, 2])
    with wl:
        c1, c2, c3 = st.columns(3)
        pc, pw, pm = c1.color_picker("Pen", "#0ea5e9"), c2.slider("Width", 1, 10, 3), c3.selectbox("Shape", ["freedraw", "line", "rect", "circle"])
        try:
            from streamlit_drawable_canvas import st_canvas
            cv = st_canvas(stroke_width=pw, stroke_color=pc, background_color="#fff", fill_color="rgba(14,165,233,0.12)",
                           height=360, width=650, drawing_mode=pm, key="lv_draw", return_image_data=True)
            wb_q = st.text_input("Ask LEARNI:", value="Check my steps on this board and write the correction.")
            if st.button("👀 Check My Work", type="primary"):
                png = canvas_rgba_to_png_bytes(cv.image_data) if cv.image_data is not None else None
                if png:
                    with st.spinner("Checking..."):
                        ans = teach_with_memory(student_id, wb_q, mode="whiteboard", image_bytes=png, image_type="image/png", use_search=False, topic_label="Whiteboard")
                    st.session_state["wb_notes"] = ans
                    st.rerun()
        except ImportError:
            st.warning("Install `streamlit-drawable-canvas` and `Pillow`.")
    with wr:
        st.markdown("#### 🤖 LEARNI's Feedback")
        st.markdown(f"<div class='lv-board'>{st.session_state.get('wb_notes') or 'Draw your working and press Check My Work!'}</div>", unsafe_allow_html=True)

# =============================================================================
# TAB 4: EXAM MODE
# =============================================================================
with tabs[3]:
    st.subheader("📝 Exam Mode — Instant Result & XP")
    all_ch = [f"{sub}: {ch}" for sub, chs in syllabus.items() for ch in chs]
    ec1, ec2, ec3 = st.columns([3, 1, 1])
    ex_topic = ec1.selectbox("Choose chapter:", all_ch)
    ex_n = ec2.selectbox("Questions", [3, 5, 7], index=1)
    if ec3.button("Generate", type="primary", use_container_width=True):
        if can_use_ai(student_id, S["plan"]):
            with st.spinner("Creating mock test..."):
                paper = generate_exam_paper(S, ex_topic, int(ex_n))
            if paper and paper.get("questions"):
                increment_daily_usage(student_id)
                st.session_state["active_exam"] = paper
        else:
            st.error("Free daily limit reached.")

    paper = st.session_state.get("active_exam")
    if paper and paper.get("questions"):
        picks = {}
        for i, q in enumerate(paper["questions"]):
            opts = q.get("options", [])
            ch = st.radio(f"Q{i+1}. {q.get('q','')}", opts, index=None, key=f"ex_{i}")
            picks[i] = opts.index(ch) if ch in opts else None
        if st.button("✅ Submit Exam", type="primary"):
            tot, sc = len(paper["questions"]), 0
            for i, q in enumerate(paper["questions"]):
                opts, ci = q.get("options", []), int(q.get("answer_index", 0))
                ok_q = picks[i] == ci; sc += int(ok_q)
                st.markdown(f"**Q{i+1}:** {'✅' if ok_q else '❌'} Correct: {opts[ci] if 0<=ci<len(opts) else ''} — {q.get('explanation','')}")
            pct = round((sc / tot) * 100, 1)
            award_reward(student_id, xp_gain=sc * 10 + 10, gems_gain=10)
            if pct < 60:
                append_weak_topic(student_id, ex_topic)
                st.warning(f"{sc}/{tot} ({pct}%). Added to weak topics!"); play_sound_fx("wrong", sfx_on)
            else:
                st.success(f"Awesome! {sc}/{tot} ({pct}%)!"); st.balloons(); play_sound_fx("levelup", sfx_on)
            save_exam(student_id, ex_topic, S["grade"], sc, tot, f"{sc}/{tot}")

# =============================================================================
# TAB 5: MEMORY FLASHCARDS
# =============================================================================
with tabs[4]:
    st.subheader("🧠 Memory Cards & Tricks")
    all_ch = [f"{sub}: {ch}" for sub, chs in syllabus.items() for ch in chs]
    fc1, fc2, fc3 = st.columns([3, 1, 1])
    fc_t = fc1.selectbox("Chapter:", all_ch, key="fc_s")
    fc_n = fc2.selectbox("Cards", [3, 5, 7], index=1, key="fc_n")
    if fc3.button("Create", type="primary", use_container_width=True):
        if can_use_ai(student_id, S["plan"]):
            with st.spinner("Creating flashcards..."):
                cards = generate_flashcards(S, fc_t, int(fc_n))
            if cards:
                increment_daily_usage(student_id); add_flashcards(student_id, fc_t, cards)
                award_reward(student_id, xp_gain=10, gems_gain=5); st.rerun()
    for c in get_flashcards(student_id):
        with st.expander(f"📌 [{c['topic']}] {c['front']} • Mastery {c['mastery']}/5"):
            st.markdown(f"**Answer:** {c['back']}")
            if c.get("mnemonic"): st.markdown(f"**Memory Trick:** {c['mnemonic']}")
            b1, b2, b3 = st.columns([1, 1, 4])
            if b1.button("👍 Got it", key=f"u_{c['id']}"): update_flashcard_mastery(c["id"], 1); award_reward(student_id, xp_gain=2); st.rerun()
            if b2.button("🔁 Review", key=f"d_{c['id']}"): update_flashcard_mastery(c["id"], -1); st.rerun()
            if b3.button("🗑️ Delete", key=f"x_{c['id']}"): delete_flashcard(c["id"]); st.rerun()

# =============================================================================
# TAB 6: DAILY CHECK-IN
# =============================================================================
with tabs[5]:
    st.subheader("💛 Daily Check-In")
    mood = st.selectbox("Mood?", ["Happy", "Neutral", "Sad", "Tired", "Confused", "Angry"])
    energy = st.select_slider("Energy", ["Very Low", "Low", "Okay", "Good", "High"], value="Okay")
    under = st.radio("Understood yesterday?", ["Yes!", "Partly", "No", "Didn't study"], horizontal=True)
    ex_res = st.text_input("Latest exam result (optional)")
    note = st.text_area("Anything on your mind?")
    if st.button("💌 Check In", type="primary"):
        rep = teach_with_memory(student_id, f"Check-in: mood={mood}, energy={energy}, understood={under}, exam={ex_res}, note={note}. Comfort warmly if sad/tired/bad exam; celebrate if happy.", mode="checkin", use_search=False, topic_label="Check-In")
        save_checkin(student_id, mood, energy, under, ex_res, note, rep)
        st.session_state["studio_topic"] = "Daily Check-In"
        st.session_state["studio_text"] = rep
        st.success(rep)
    for c in get_checkins(student_id):
        st.markdown(f"**{c['created_at']}** — {c['mood']} | Energy: {c['energy']} | Exam: {c['exam_result'] or '—'}")
