# =============================================================================
# LEARNIVERSE PRO — Duolingo-Style Gamified AI Tutor (Single-File Copy-Paste)
# Features:
#   • Duolingo-inspired Gamification: XP, Level, 🔥 Streak, ❤️ Hearts, 💎 Gems,
#     Leagues (Bronze → Diamond), Daily Quests, Web Audio chime FX & Confetti
#   • Winding Interactive Skill Path (clickable nodes that launch live lessons)
#   • Persistent SQLite Memory (never forgets profile, mood, mistakes, XP, cards)
#   • Server-Side Groq + Tavily ONLY (ZERO API keys leaked to browser JS)
#   • 52 Languages with BCP-47 speech locales + Voice/Video/Type in one classroom
#   • Photo Vision + Groq Whisper Voice Recording + Live Whiteboard AI Checker
#   • Exam Mode (auto-graded MCQ + weak-topic tracking + XP rewards)
#   • Memory Mode (AI mnemonics + flashcards + mastery review)
#   • Daily Human Check-In (empathy-first adaptation to mood, energy & exams)
#   • Free (10/day) vs Premium (Unlimited) quota bar
#
# Run:
#   pip install streamlit streamlit-drawable-canvas Pillow
#   Set GROQ_API_KEY (required) and TAVILY_API_KEY (optional) in env or secrets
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
# PAGE CONFIG & DUOLINGO-INSPIRED 3D-BUTTON UI THEME
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="LEARNIVERSE PRO",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&display=swap');
    html, body, [class*="css"] {
        font-family: 'Nunito', 'Segoe UI', system-ui, sans-serif;
    }
    .block-container {
        padding-top: 0.9rem;
        padding-bottom: 2.5rem;
        max-width: 1180px;
    }

    /* Top Duolingo-style HUD */
    .lv-hud {
        display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
        gap: 10px; background: #ffffff; border: 2px solid #e5e5e5;
        border-radius: 18px; padding: 10px 16px; margin-bottom: 14px;
        box-shadow: 0 4px 0 #e5e5e5;
    }
    .lv-hud-brand {
        font-weight: 900; font-size: 1.25rem; color: #58cc02;
        letter-spacing: -0.02em; display: flex; align-items: center; gap: 8px;
    }
    .lv-stats { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
    .lv-stat {
        display: inline-flex; align-items: center; gap: 5px;
        padding: 5px 12px; border-radius: 14px; font-weight: 800; font-size: 0.92rem;
        border: 2px solid #e5e5e5; background: #f8fafc;
    }
    .lv-streak { color: #ff9600; border-color: #ffd699; background: #fff7e6; }
    .lv-xp     { color: #1cb0f6; border-color: #b3e5fc; background: #e8f7ff; }
    .lv-gems   { color: #ce82ff; border-color: #e9c9ff; background: #f9f0ff; }
    .lv-hearts { color: #ff4b4b; border-color: #ffc2c2; background: #fff0f0; }
    .lv-league { color: #46a302; border-color: #b7eb8f; background: #f0fceb; }

    /* Tactile 3D Buttons */
    .stButton > button {
        border-radius: 14px !important;
        font-weight: 800 !important;
        border: 2px solid #d7d7d7 !important;
        box-shadow: 0 4px 0 #d7d7d7 !important;
        transition: transform 0.08s ease, box-shadow 0.08s ease !important;
    }
    .stButton > button:active {
        transform: translateY(3px) !important;
        box-shadow: 0 1px 0 #d7d7d7 !important;
    }
    .stButton > button[kind="primary"] {
        background: #58cc02 !important;
        border-color: #46a302 !important;
        box-shadow: 0 4px 0 #46a302 !important;
        color: #ffffff !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: #61dc04 !important;
    }

    /* Skill Path Cards */
    .lv-unit-banner {
        background: linear-gradient(135deg, #58cc02 0%, #46a302 100%);
        color: #fff; border-radius: 18px; padding: 14px 20px;
        margin-bottom: 14px; box-shadow: 0 5px 0 #378700;
    }
    .lv-unit-banner.blue {
        background: linear-gradient(135deg, #1cb0f6 0%, #0b84c7 100%);
        box-shadow: 0 5px 0 #076499;
    }
    .lv-unit-banner.purple {
        background: linear-gradient(135deg, #a855f7 0%, #7e22ce 100%);
        box-shadow: 0 5px 0 #5b1894;
    }
    .lv-quest-card {
        background: #ffffff; border: 2px solid #e5e5e5; border-radius: 16px;
        padding: 12px 14px; margin-bottom: 10px; box-shadow: 0 3px 0 #e5e5e5;
    }
    .lv-xp-bar-bg {
        height: 12px; background: #e5e5e5; border-radius: 999px; overflow: hidden; margin-top: 6px;
    }
    .lv-xp-bar-fill {
        height: 100%; background: linear-gradient(90deg, #58cc02, #89e219);
        border-radius: 999px; transition: width 0.4s ease;
    }
    .lv-correct {
        background: #d7ffb8; color: #3d7d00; border: 2px solid #58cc02;
        border-radius: 16px; padding: 12px 16px; font-weight: 800; margin: 10px 0;
    }
    .lv-wrong {
        background: #ffdfe0; color: #b5181b; border: 2px solid #ff4b4b;
        border-radius: 16px; padding: 12px 16px; font-weight: 800; margin: 10px 0;
    }
    .lv-board {
        background: #0f172a; color: #f8fafc; border: 4px solid #334155;
        border-radius: 16px; padding: 14px 16px; font-family: "Courier New", monospace;
        line-height: 1.65; white-space: pre-wrap;
    }
    .lv-tip {
        background: #fff7e6; border: 2px solid #ffc800; border-radius: 14px;
        padding: 10px 14px; color: #7a4f00; font-weight: 700; margin-bottom: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# CONSTANTS: 52 LANGUAGES, GRADES, PATH CURRICULUM, LEAGUES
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

GRADES = [f"Grade {i}" for i in range(1, 13)] + ["College", "Adult"]

SKILL_PATHS: Dict[str, List[Dict[str, str]]] = {
    "Grade 1–5": [
        {"id": "g15_1", "title": "Number Patterns", "icon": "🔢", "unit": "Unit 1 • Foundations"},
        {"id": "g15_2", "title": "Fractions Made Easy", "icon": "🍕", "unit": "Unit 1 • Foundations"},
        {"id": "g15_3", "title": "Parts of a Plant", "icon": "🌱", "unit": "Unit 1 • Foundations"},
        {"id": "g15_4", "title": "Water Cycle Magic", "icon": "💧", "unit": "Unit 2 • Discovery"},
        {"id": "g15_5", "title": "Story Sentences", "icon": "📖", "unit": "Unit 2 • Discovery"},
    ],
    "Grade 6–8": [
        {"id": "g68_1", "title": "Food & Nutrients", "icon": "🥗", "unit": "Unit 1 • Core Science"},
        {"id": "g68_2", "title": "Simple Equations", "icon": "⚖️", "unit": "Unit 1 • Core Science"},
        {"id": "g68_3", "title": "Force & Pressure", "icon": "⚡", "unit": "Unit 1 • Core Science"},
        {"id": "g68_4", "title": "Cell Structure", "icon": "🔬", "unit": "Unit 2 • Deeper Lab"},
        {"id": "g68_5", "title": "Algebra Expressions", "icon": "📐", "unit": "Unit 2 • Deeper Lab"},
    ],
    "Grade 9–10": [
        {"id": "g910_1", "title": "Motion & Velocity", "icon": "🚀", "unit": "Unit 1 • Board Essentials"},
        {"id": "g910_2", "title": "Light & Refraction", "icon": "🔦", "unit": "Unit 1 • Board Essentials"},
        {"id": "g910_3", "title": "Trigonometry Intro", "icon": "📐", "unit": "Unit 1 • Board Essentials"},
        {"id": "g910_4", "title": "Carbon Compounds", "icon": "🧪", "unit": "Unit 2 • Exam Mastery"},
        {"id": "g910_5", "title": "Nationalism in India", "icon": "🏛️", "unit": "Unit 2 • Exam Mastery"},
    ],
    "Grade 11–12": [
        {"id": "g1112_1", "title": "Laws of Motion", "icon": "🛰️", "unit": "Unit 1 • Mastery Track"},
        {"id": "g1112_2", "title": "Chemical Bonding", "icon": "⚛️", "unit": "Unit 1 • Mastery Track"},
        {"id": "g1112_3", "title": "Electrostatics", "icon": "⚡", "unit": "Unit 1 • Mastery Track"},
        {"id": "g1112_4", "title": "Calculus & Derivatives", "icon": "📈", "unit": "Unit 2 • JEE/NEET Prep"},
        {"id": "g1112_5", "title": "Genetics & DNA", "icon": "🧬", "unit": "Unit 2 • JEE/NEET Prep"},
    ],
    "College / Adult": [
        {"id": "ca_1", "title": "Python Foundations", "icon": "🐍", "unit": "Unit 1 • Future Skills"},
        {"id": "ca_2", "title": "Money & Compounding", "icon": "💰", "unit": "Unit 1 • Future Skills"},
        {"id": "ca_3", "title": "Data Structures", "icon": "🌳", "unit": "Unit 2 • Pro Builder"},
        {"id": "ca_4", "title": "Machine Learning 101", "icon": "🤖", "unit": "Unit 2 • Pro Builder"},
        {"id": "ca_5", "title": "Public Speaking", "icon": "🎤", "unit": "Unit 2 • Pro Builder"},
    ],
}

FREE_DAILY_LIMIT = 10
MAX_HEARTS = 5
DAILY_XP_GOAL = 50
DB_PATH = os.environ.get("LEARNIVERSE_DB", "learniverse_pro.db")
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


def grade_to_band(grade: str) -> str:
    if grade in ("College", "Adult"):
        return "College / Adult"
    try:
        num = int(grade.split()[-1])
        if num <= 5:
            return "Grade 1–5"
        if num <= 8:
            return "Grade 6–8"
        if num <= 10:
            return "Grade 9–10"
        return "Grade 11–12"
    except Exception:
        return "Grade 9–10"


def compute_league(xp: int) -> Tuple[str, str]:
    if xp >= 1500:
        return "Diamond", "💎"
    if xp >= 800:
        return "Sapphire", "🔷"
    if xp >= 400:
        return "Gold", "🥇"
    if xp >= 150:
        return "Silver", "🥈"
    return "Bronze", "🥉"


def compute_level(xp: int) -> Tuple[int, int, int]:
    """Returns (level, xp_into_level, xp_needed_for_next)."""
    level = int(math.floor(xp / 100)) + 1
    return level, xp % 100, 100


# -----------------------------------------------------------------------------
# PERSISTENT SQLITE ENGINE (GAMIFICATION + LONG-TERM HUMAN MEMORY)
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
                name TEXT DEFAULT '',
                grade TEXT DEFAULT 'Grade 10',
                language TEXT DEFAULT 'English (India)',
                country_accent TEXT DEFAULT 'India',
                style TEXT DEFAULT 'Friendly',
                voice TEXT DEFAULT 'Female',
                subjects TEXT DEFAULT '',
                weak_topics TEXT DEFAULT '',
                pace TEXT DEFAULT 'Normal',
                answer_mode TEXT DEFAULT 'Text + Voice',
                plan TEXT DEFAULT 'Free',
                last_topic TEXT DEFAULT '',
                last_mistake TEXT DEFAULT '',
                current_mood TEXT DEFAULT 'Neutral',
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
                student_id TEXT,
                mode TEXT,
                role TEXT,
                content TEXT,
                topic TEXT DEFAULT '',
                created_at TEXT
            );

            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                mood TEXT,
                energy TEXT,
                understood_yesterday TEXT,
                exam_result TEXT,
                note TEXT,
                teacher_reply TEXT,
                created_at TEXT
            );

            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                topic TEXT,
                grade TEXT,
                score INTEGER,
                total INTEGER,
                percentage REAL,
                feedback TEXT,
                created_at TEXT
            );

            CREATE TABLE IF NOT EXISTS flashcards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                topic TEXT,
                front TEXT,
                back TEXT,
                mnemonic TEXT DEFAULT '',
                mastery INTEGER DEFAULT 0,
                created_at TEXT,
                last_reviewed TEXT
            );

            CREATE TABLE IF NOT EXISTS usage_daily (
                student_id TEXT,
                usage_date TEXT,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (student_id, usage_date)
            );
            """
        )


def now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def today_str() -> str:
    return dt.date.today().isoformat()


def load_student(student_id: str) -> Dict[str, Any]:
    with db_conn() as conn:
        row = conn.execute("SELECT * FROM students WHERE student_id = ?", (student_id,)).fetchone()
    if row:
        d = dict(row)
        # Reset daily counters automatically on a new day
        if d.get("daily_xp_date") != today_str():
            d["daily_xp"] = 0
            d["daily_lessons"] = 0
            d["daily_checkin_done"] = 0
            d["daily_xp_date"] = today_str()
            upsert_student(
                student_id,
                daily_xp=0,
                daily_lessons=0,
                daily_checkin_done=0,
                daily_xp_date=today_str(),
            )
        return d
    return {
        "student_id": student_id,
        "name": "",
        "grade": "Grade 10",
        "language": "English (India)",
        "country_accent": "India",
        "style": "Friendly",
        "voice": "Female",
        "subjects": "",
        "weak_topics": "",
        "pace": "Normal",
        "answer_mode": "Text + Voice",
        "plan": "Free",
        "last_topic": "",
        "last_mistake": "",
        "current_mood": "Neutral",
        "xp": 0,
        "gems": 50,
        "hearts": MAX_HEARTS,
        "streak": 0,
        "last_study_date": "",
        "daily_xp": 0,
        "daily_xp_date": today_str(),
        "daily_lessons": 0,
        "daily_checkin_done": 0,
        "completed_nodes": "[]",
        "sound_fx": 1,
    }


def upsert_student(student_id: str, **fields: Any) -> None:
    with db_conn() as conn:
        row = conn.execute("SELECT * FROM students WHERE student_id = ?", (student_id,)).fetchone()
    existing = dict(row) if row else {
        "student_id": student_id, "name": "", "grade": "Grade 10",
        "language": "English (India)", "country_accent": "India",
        "style": "Friendly", "voice": "Female", "subjects": "",
        "weak_topics": "", "pace": "Normal", "answer_mode": "Text + Voice",
        "plan": "Free", "last_topic": "", "last_mistake": "",
        "current_mood": "Neutral", "xp": 0, "gems": 50, "hearts": MAX_HEARTS,
        "streak": 0, "last_study_date": "", "daily_xp": 0,
        "daily_xp_date": today_str(), "daily_lessons": 0,
        "daily_checkin_done": 0, "completed_nodes": "[]", "sound_fx": 1,
    }
    existing.update(fields)
    existing["student_id"] = student_id
    existing["updated_at"] = now_iso()
    cols = [
        "student_id", "name", "grade", "language", "country_accent", "style",
        "voice", "subjects", "weak_topics", "pace", "answer_mode", "plan",
        "last_topic", "last_mistake", "current_mood", "xp", "gems", "hearts",
        "streak", "last_study_date", "daily_xp", "daily_xp_date",
        "daily_lessons", "daily_checkin_done", "completed_nodes", "sound_fx",
        "updated_at",
    ]
    ph = ",".join("?" for _ in cols)
    upd = ",".join(f"{c}=excluded.{c}" for c in cols if c != "student_id")
    with db_conn() as conn:
        conn.execute(
            f"INSERT INTO students ({','.join(cols)}) VALUES ({ph}) "
            f"ON CONFLICT(student_id) DO UPDATE SET {upd}",
            [existing.get(c) for c in cols],
        )


def award_reward(student_id: str, xp_gain: int = 10, gems_gain: int = 0, complete_lesson: bool = False) -> None:
    s = load_student(student_id)
    today = today_str()
    yesterday = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    streak = int(s.get("streak", 0))
    last_date = s.get("last_study_date", "")
    if last_date != today:
        streak = (streak + 1) if last_date == yesterday else 1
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


def lose_heart(student_id: str) -> int:
    s = load_student(student_id)
    new_h = max(0, int(s.get("hearts", MAX_HEARTS)) - 1)
    upsert_student(student_id, hearts=new_h)
    return new_h


def refill_hearts(student_id: str, amount: int = MAX_HEARTS, gem_cost: int = 0) -> bool:
    s = load_student(student_id)
    if gem_cost > 0 and int(s.get("gems", 0)) < gem_cost:
        return False
    upsert_student(
        student_id,
        hearts=min(MAX_HEARTS, int(s.get("hearts", 0)) + amount),
        gems=int(s.get("gems", 0)) - gem_cost,
    )
    return True


def mark_node_completed(student_id: str, node_id: str) -> None:
    s = load_student(student_id)
    try:
        done = json.loads(s.get("completed_nodes") or "[]")
    except Exception:
        done = []
    if node_id not in done:
        done.append(node_id)
        upsert_student(student_id, completed_nodes=json.dumps(done))


def get_completed_nodes(student_id: str) -> List[str]:
    s = load_student(student_id)
    try:
        return list(json.loads(s.get("completed_nodes") or "[]"))
    except Exception:
        return []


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
        conn.execute(
            "UPDATE flashcards SET mastery=MAX(0, MIN(5, mastery+?)), last_reviewed=? WHERE id=?",
            (delta, now_iso(), card_id),
        )


def delete_flashcard(card_id: int) -> None:
    with db_conn() as conn:
        conn.execute("DELETE FROM flashcards WHERE id=?", (card_id,))


def get_daily_usage(student_id: str) -> int:
    with db_conn() as conn:
        row = conn.execute(
            "SELECT count FROM usage_daily WHERE student_id=? AND usage_date=?",
            (student_id, today_str()),
        ).fetchone()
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
    if plan == "Premium":
        return True, used
    return used < FREE_DAILY_LIMIT, used


def append_weak_topic(student_id: str, new_topic: str) -> None:
    s = load_student(student_id)
    items = [t.strip() for t in (s.get("weak_topics") or "").split(",") if t.strip()]
    if new_topic.strip() and new_topic.strip().lower() not in [t.lower() for t in items]:
        items.append(new_topic.strip())
        upsert_student(student_id, weak_topics=", ".join(items[-8:]))


# -----------------------------------------------------------------------------
# SOUND EFFECTS (WEB AUDIO API — ZERO EXTERNAL MP3 FILES NEEDED!)
# -----------------------------------------------------------------------------
def play_sound_fx(kind: str, enabled: bool = True) -> None:
    """kind: 'correct' | 'wrong' | 'levelup'"""
    if not enabled:
        return
    js_map = {
        "correct": "[[523.25,0.0,0.09],[659.25,0.08,0.12],[783.99,0.16,0.18]]",
        "wrong":   "[[240,0.0,0.14],[185,0.12,0.22]]",
        "levelup": "[[523.25,0.0,0.1],[659.25,0.09,0.1],[783.99,0.18,0.1],[1046.5,0.27,0.32]]",
    }
    notes = js_map.get(kind, js_map["correct"])
    components.html(
        f"""
        <script>
        try {{
          const ctx = new (window.AudioContext || window.webkitAudioContext)();
          const notes = {notes};
          notes.forEach(([freq, start, dur]) => {{
            const o = ctx.createOscillator();
            const g = ctx.createGain();
            o.type = '{ "sawtooth" if kind == "wrong" else "triangle" }';
            o.frequency.value = freq;
            g.gain.setValueAtTime(0.001, ctx.currentTime + start);
            g.gain.exponentialRampToValueAtTime(0.14, ctx.currentTime + start + 0.02);
            g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + start + dur);
            o.connect(g); g.connect(ctx.destination);
            o.start(ctx.currentTime + start);
            o.stop(ctx.currentTime + start + dur + 0.02);
          }});
        }} catch(e) {{}}
        </script>
        """,
        height=0,
    )


# -----------------------------------------------------------------------------
# SERVER-SIDE AI LAYER (GROQ + TAVILY + WHISPER)
# -----------------------------------------------------------------------------
def clean_text(text: str) -> str:
    text = text.replace("$", "").replace("\\", " ")
    text = re.sub(r"\*{1,3}", "", text)
    text = re.sub(r"#{1,6}\s*", "", text)
    return text.strip()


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
        payload = json.dumps({
            "api_key": TAVILY_KEY, "query": query[:300],
            "search_depth": "basic", "max_results": 3, "include_answer": True,
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://api.tavily.com/search", data=payload,
            headers={"Content-Type": "application/json"},
        )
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


def build_human_brain_prompt(s: Dict[str, Any]) -> str:
    sid = s["student_id"]
    cis = get_checkins(sid, limit=1)
    exs = get_exams(sid, limit=1)
    mood_txt = s.get("current_mood", "Neutral")
    if cis:
        mood_txt = f"{cis[0]['mood']} (energy: {cis[0]['energy']})"
    exam_txt = f"Latest exam: {exs[0]['topic']} {exs[0]['score']}/{exs[0]['total']} ({exs[0]['percentage']}%)." if exs else ""
    name = s.get("name") or "friend"
    return (
        f"You are LEARNI, a playful, encouraging, Duolingo-meets-human-mentor AI teacher.\n"
        f"Student: {name} | Grade: {s.get('grade')} | Level: {compute_level(int(s.get('xp',0)))[0]} | Streak: {s.get('streak',0)} days.\n"
        f"Language: {s.get('language')} (accent/region: {s.get('country_accent')}).\n"
        f"Teacher style: {s.get('style')} | Pace: {s.get('pace')}.\n"
        f"Mood right now: {mood_txt}. {exam_txt}\n"
        f"Weak topics: {s.get('weak_topics') or 'None yet'}.\n"
        f"Last topic: {s.get('last_topic') or 'None yet'}. Last mistake: {s.get('last_mistake') or 'None yet'}.\n"
        "Rules:\n"
        "- If sad/tired/confused or after a bad exam, comfort kindly FIRST before teaching.\n"
        "- If happy/succeeded, celebrate energetically like a great coach.\n"
        "- Reply in the student's chosen language naturally (never robotic).\n"
        "- Align school topics (Grades 1-12) to NCERT textbook clarity.\n"
        "- Give: (1) a fun real-life example first, (2) bite-sized step-by-step teaching, (3) one quick engaging check question.\n"
        "- Never use dollar signs, LaTeX, asterisks, or hash markdown. Write math in plain words."
    )


def groq_chat(
    messages: List[Dict[str, Any]],
    model: str = TEXT_MODEL,
    temperature: float = 0.65,
    max_tokens: int = 1100,
    json_mode: bool = False,
) -> str:
    if not GROQ_KEY:
        return "GROQ_API_KEY is missing. Set it in .streamlit/secrets.toml or environment variables."
    body: Dict[str, Any] = {
        "model": model, "messages": messages,
        "temperature": temperature, "max_tokens": max_tokens,
    }
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    try:
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GROQ_KEY}",
                "User-Agent": "LEARNIVERSE-PRO/2.0",
            },
        )
        with urllib.request.urlopen(req, timeout=45) as r:
            d = json.loads(r.read().decode("utf-8"))
        return str(d["choices"][0]["message"]["content"])
    except urllib.error.HTTPError as e:
        return f"API error ({e.code}): {e.read().decode('utf-8', errors='ignore')[:220]}"
    except Exception as e:
        return f"Connection problem: {e}"


def groq_transcribe(audio_bytes: bytes, filename: str = "voice.wav", lang_hint: str = "") -> str:
    if not GROQ_KEY:
        return ""
    boundary = "----LearniverseProBoundary"
    parts: List[bytes] = []

    def field(k: str, v: str) -> None:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))

    field("model", WHISPER_MODEL)
    if lang_hint and len(lang_hint) == 2:
        field("language", lang_hint)
    parts.append(
        (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
         "Content-Type: application/octet-stream\r\n\r\n").encode("utf-8")
        + audio_bytes + b"\r\n" + f"--{boundary}--\r\n".encode("utf-8")
    )
    try:
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            data=b"".join(parts),
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "Authorization": f"Bearer {GROQ_KEY}"},
        )
        with urllib.request.urlopen(req, timeout=35) as r:
            return str(json.loads(r.read().decode("utf-8")).get("text", "")).strip()
    except Exception:
        return ""


def teach_with_memory(
    student_id: str, prompt: str, mode: str = "type",
    image_bytes: Optional[bytes] = None, image_type: Optional[str] = None,
    use_search: bool = True, topic_label: str = "",
) -> str:
    s = load_student(student_id)
    allowed, _ = can_use_ai(student_id, s.get("plan", "Free"))
    if not allowed:
        return f"Free daily limit reached ({FREE_DAILY_LIMIT}/{FREE_DAILY_LIMIT}). Toggle Premium in the sidebar for unlimited learning!"
    msgs: List[Dict[str, Any]] = [{"role": "system", "content": build_human_brain_prompt(s)}]
    if not image_bytes:
        for h in get_recent_messages(student_id, limit=8):
            if h["role"] in ("user", "assistant"):
                msgs.append({"role": h["role"], "content": h["content"][:850]})
    facts = tavily_facts(prompt) if (use_search and not image_bytes and TAVILY_KEY) else ""
    if image_bytes:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        msgs.append({"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:{image_type or 'image/png'};base64,{b64}"}},
        ]})
        raw = groq_chat(msgs, model=VISION_MODEL, max_tokens=1100)
    else:
        msgs.append({"role": "user", "content": prompt + (f"\n\nFacts:\n{facts[:1200]}" if facts else "")})
        raw = groq_chat(msgs, model=TEXT_MODEL, max_tokens=1100)
    reply = clean_text(raw)
    if not reply.startswith(("API error", "Connection problem", "GROQ_API_KEY")):
        increment_daily_usage(student_id)
        award_reward(student_id, xp_gain=10, gems_gain=2)
        save_message(student_id, mode, "user", prompt, topic_label or prompt[:60])
        save_message(student_id, mode, "assistant", reply, topic_label or prompt[:60])
        upsert_student(student_id, last_topic=(topic_label or prompt[:80]))
    return reply


def generate_bite_lesson(student: Dict[str, Any], topic: str, num_steps: int = 4) -> Optional[Dict[str, Any]]:
    """Generates a Duolingo-style interactive micro-lesson (concept + quiz steps)."""
    prompt = (
        f"Create a fun, bite-sized Duolingo-style interactive lesson on '{topic}' for {student.get('grade')}.\n"
        f"Language: {student.get('language')}. Align school topics to NCERT clarity.\n"
        f"Include a short friendly intro tip AND exactly {num_steps} escalating quiz challenges.\n"
        "Return ONLY valid JSON:\n"
        '{"topic":"...","hook":"1-2 line fun real-life example","steps":['
        '{"q":"question","options":["A","B","C","D"],"answer_index":0,"tip":"short friendly explanation"}]}'
    )
    raw = groq_chat(
        [
            {"role": "system", "content": "You are a master Duolingo-style curriculum designer. Output strictly valid JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.45, max_tokens=1600, json_mode=True,
    )
    return extract_json(raw)


def generate_exam_paper(student: Dict[str, Any], topic: str, num_q: int = 5) -> Optional[Dict[str, Any]]:
    prompt = (
        f"Create a {num_q}-question MCQ mock test on '{topic}' for {student.get('grade')}. "
        f"Language: {student.get('language')}. NCERT style for school grades. Return ONLY JSON:\n"
        '{"topic":"...","questions":[{"q":"...","options":["A) ...","B) ...","C) ...","D) ..."],"answer_index":0,"explanation":"..."}]}'
    )
    raw = groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."}, {"role": "user", "content": prompt}],
        temperature=0.4, max_tokens=1600, json_mode=True,
    )
    return extract_json(raw)


def generate_flashcards(student: Dict[str, Any], topic: str, count: int = 5) -> List[Dict[str, str]]:
    prompt = (
        f"Create {count} memorable revision flashcards with catchy memory tricks for '{topic}' ({student.get('grade')}) "
        f"in {student.get('language')}. Return ONLY JSON:\n"
        '{"cards":[{"front":"...","back":"...","mnemonic":"..."}]}'
    )
    raw = groq_chat(
        [{"role": "system", "content": "Output strictly valid JSON only."}, {"role": "user", "content": prompt}],
        temperature=0.55, max_tokens=1300, json_mode=True,
    )
    d = extract_json(raw)
    return d.get("cards", []) if isinstance(d, dict) and isinstance(d.get("cards"), list) else []


# -----------------------------------------------------------------------------
# ANIMATED MASCOT / VIDEO TEACHER & LOCALE-AWARE TTS (ZERO LEAKED KEYS)
# -----------------------------------------------------------------------------
def render_tts_player(text: str, lang_code: str, voice_gender: str = "Female", auto_play: bool = False) -> None:
    if not text:
        return
    clean_t = clean_text(text)[:850]
    components.html(
        f"""
        <div style="display:flex;align-items:center;gap:8px;font-family:Nunito,Segoe UI,sans-serif;">
          <button id="p" style="border:0;border-radius:12px;padding:6px 14px;background:#1cb0f6;color:#fff;font-weight:800;cursor:pointer;box-shadow:0 3px 0 #0b84c7;">🔊 Listen</button>
          <button id="s" style="border:2px solid #e5e5e5;border-radius:12px;padding:5px 12px;background:#fff;color:#475569;font-weight:800;cursor:pointer;">Stop</button>
          <span id="st" style="font-size:12px;color:#64748b;font-weight:700;">{lang_code}</span>
        </div>
        <script>
          const txt={json.dumps(clean_t)}, loc={json.dumps(lang_code)}, gen={json.dumps(voice_gender)};
          function go(){{
            if(!('speechSynthesis' in window)) return;
            window.speechSynthesis.cancel();
            const u=new SpeechSynthesisUtterance(txt); u.lang=loc;
            const vs=speechSynthesis.getVoices(), pf=loc.split('-')[0].toLowerCase();
            const pool=vs.filter(v=>v.lang && v.lang.toLowerCase()===loc.toLowerCase());
            const pool2=pool.length?pool:vs.filter(v=>v.lang && v.lang.toLowerCase().startsWith(pf));
            const pick=(pool2.length?pool2:vs);
            u.voice=pick.find(v=>(gen==='Male'?/male|david|ravi|madhur/i:/female|aria|jenny|neerja|swara|google/i).test(v.name))||pick[0];
            u.pitch=gen==='Male'?0.92:1.08; u.rate=0.98;
            u.onstart=()=>document.getElementById('st').textContent='Speaking...';
            u.onend=()=>document.getElementById('st').textContent='Done';
            speechSynthesis.speak(u);
          }}
          document.getElementById('p').onclick=go;
          document.getElementById('s').onclick=()=>{{speechSynthesis.cancel();document.getElementById('st').textContent='Stopped';}};
          if({"true" if auto_play else "false"}) setTimeout(go, 250);
        </script>
        """,
        height=44,
    )


def render_learni_mascot(caption: str, mood: str, lang_code: str, voice_gender: str, state: str = "idle", auto_speak: bool = False) -> None:
    """Interactive Duolingo-inspired LEARNI owl-teacher avatar with state animations."""
    palettes = {
        "celebrate": ("#58cc02", "#89e219", "🎉 Amazing!"),
        "encourage": ("#ff9600", "#ffc800", "💪 You got this!"),
        "speaking":  ("#1cb0f6", "#58cc02", "🎙️ Teaching live..."),
        "idle":      ("#58cc02", "#1cb0f6", f"🦉 LEARNI • Mood: {mood}"),
    }
    c1, c2, badge = palettes.get(state, palettes["idle"])
    wing_anim = "animation: bounce 0.45s ease-in-out infinite alternate;" if state in ("celebrate", "speaking") else "animation: breathe 3s ease-in-out infinite;"
    mouth_anim = "animation: talk 0.3s ease-in-out infinite alternate;" if state == "speaking" else ""
    safe_cap = clean_text(caption or "Pick a node on the path to start your daily streak!")[:380]
    components.html(
        f"""
        <style>
          body{{margin:0;font-family:Nunito,Segoe UI,sans-serif;}}
          .wrap{{display:flex;align-items:center;gap:16px;flex-wrap:wrap;
            background:linear-gradient(135deg,#f8fafc 0%,#eef2ff 100%);
            border:2px solid #e2e8f0;border-radius:20px;padding:14px 18px;box-shadow:0 4px 0 #e2e8f0;}}
          .owl{{width:108px;height:108px;flex-shrink:0;{wing_anim}transform-origin:center bottom;}}
          .eye{{animation:blink 4.5s infinite;transform-origin:center;}}
          .beak{{ {mouth_anim} transform-origin:50% 45%;}}
          .badge{{display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:900;
            background:{c1};color:#fff;margin-bottom:6px;letter-spacing:0.03em;}}
          .bubble{{background:#fff;border:2px solid #dbeafe;border-radius:16px;padding:10px 14px;
            color:#1e293b;font-weight:700;font-size:14.5px;line-height:1.45;}}
          @keyframes breathe{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}
          @keyframes bounce{{from{{transform:translateY(0) rotate(-2deg)}}to{{transform:translateY(-8px) rotate(2deg)}}}}
          @keyframes blink{{0%,92%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(0.1)}}}}
          @keyframes talk{{from{{transform:scaleY(0.7)}}to{{transform:scaleY(1.35)}}}}
        </style>
        <div class="wrap">
          <svg class="owl" viewBox="0 0 120 120">
            <!-- Ear tufts -->
            <path d="M30 34 L22 14 L46 28 Z" fill="{c1}"/>
            <path d="M90 34 L98 14 L74 28 Z" fill="{c1}"/>
            <!-- Body -->
            <ellipse cx="60" cy="68" rx="40" ry="42" fill="{c1}"/>
            <ellipse cx="60" cy="80" rx="26" ry="26" fill="{c2}" opacity="0.45"/>
            <!-- Wings -->
            <ellipse cx="22" cy="72" rx="10" ry="22" transform="rotate(-14 22 72)" fill="#46a302"/>
            <ellipse cx="98" cy="72" rx="10" ry="22" transform="rotate(14 98 72)" fill="#46a302"/>
            <!-- Eye whites -->
            <circle cx="44" cy="52" r="15" fill="#fff"/>
            <circle cx="76" cy="52" r="15" fill="#fff"/>
            <!-- Pupils -->
            <g class="eye">
              <circle cx="45" cy="52" r="7.5" fill="#1e293b"/>
              <circle cx="75" cy="52" r="7.5" fill="#1e293b"/>
              <circle cx="47.5" cy="49.5" r="2.5" fill="#fff"/>
              <circle cx="77.5" cy="49.5" r="2.5" fill="#fff"/>
            </g>
            <!-- Beak -->
            <polygon class="beak" points="60,57 52,69 68,69" fill="#ff9600"/>
            <!-- Graduation cap -->
            <polygon points="60,8 26,22 60,34 94,22" fill="#1e1b4b"/>
            <rect x="44" y="26" width="32" height="9" rx="3" fill="#312e81"/>
            <line x1="88" y1="23" x2="88" y2="38" stroke="#ffc800" stroke-width="2.5"/>
            <circle cx="88" cy="39" r="3" fill="#ffc800"/>
            <!-- Feet -->
            <ellipse cx="47" cy="108" rx="9" ry="4.5" fill="#ff9600"/>
            <ellipse cx="73" cy="108" rx="9" ry="4.5" fill="#ff9600"/>
          </svg>
          <div style="flex:1;min-width:220px;">
            <span class="badge">{badge}</span>
            <div class="bubble" id="cb"></div>
            <button id="spk" style="margin-top:8px;border:0;border-radius:10px;padding:5px 12px;background:#1cb0f6;color:#fff;font-weight:800;cursor:pointer;font-size:12px;">🔊 Hear LEARNI</button>
          </div>
        </div>
        <script>
          const cap={json.dumps(safe_cap)}, loc={json.dumps(lang_code)}, gen={json.dumps(voice_gender)};
          document.getElementById('cb').textContent=cap;
          function sp(){{
            if(!('speechSynthesis' in window)) return;
            speechSynthesis.cancel();
            const u=new SpeechSynthesisUtterance(cap); u.lang=loc;
            const vs=speechSynthesis.getVoices(), p=loc.split('-')[0].toLowerCase();
            u.voice=vs.find(v=>v.lang && v.lang.toLowerCase().startsWith(p))||vs[0];
            u.pitch=gen==='Male'?0.94:1.12;
            speechSynthesis.speak(u);
          }}
          document.getElementById('spk').onclick=sp;
          if({"true" if auto_speak else "false"}) setTimeout(sp, 280);
        </script>
        """,
        height=155,
    )


def canvas_rgba_to_png_bytes(image_data: Any) -> Optional[bytes]:
    try:
        from PIL import Image
        img = Image.fromarray(image_data.astype("uint8"), "RGBA").convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        return None


# -----------------------------------------------------------------------------
# INIT DATABASE & SIDEBAR PROFILE
# -----------------------------------------------------------------------------
init_db()

with st.sidebar:
    st.markdown("### 🦉 Student Profile")
    student_id = st.text_input("Student ID", value="student1").strip() or "student1"
    saved = load_student(student_id)

    name = st.text_input("Your Name", value=saved.get("name", ""))
    grade = st.selectbox("Grade", GRADES, index=GRADES.index(saved.get("grade", "Grade 10")) if saved.get("grade") in GRADES else 9)
    lang_keys = list(LANGUAGES.keys())
    language = st.selectbox("Language (52 supported)", lang_keys, index=lang_keys.index(saved.get("language", "English (India)")) if saved.get("language") in lang_keys else 0)
    lang_code = LANGUAGES[language]
    country_accent = st.text_input("Country / Accent", value=saved.get("country_accent", "India"))
    styles = ["Friendly", "Strict", "Funny", "Calm"]
    style = st.selectbox("Teacher Style", styles, index=styles.index(saved.get("style", "Friendly")) if saved.get("style") in styles else 0)
    voices = ["Female", "Male", "Default"]
    voice = st.selectbox("Voice", voices, index=voices.index(saved.get("voice", "Female")) if saved.get("voice") in voices else 0)
    paces = ["Slow", "Normal", "Fast"]
    pace = st.selectbox("Pace", paces, index=paces.index(saved.get("pace", "Normal")) if saved.get("pace") in paces else 1)
    ans_modes = ["Text + Voice", "Text only", "Voice only"]
    answer_mode = st.selectbox("Answer Mode", ans_modes, index=ans_modes.index(saved.get("answer_mode", "Text + Voice")) if saved.get("answer_mode") in ans_modes else 0)
    weak_topics = st.text_input("Weak Topics", value=saved.get("weak_topics", ""))
    sound_fx = st.toggle("🔊 Sound Effects", value=bool(saved.get("sound_fx", 1)))
    plan = st.radio("Plan (Demo)", ["Free", "Premium"], index=0 if saved.get("plan", "Free") == "Free" else 1, horizontal=True)

    upsert_student(
        student_id, name=name, grade=grade, language=language,
        country_accent=country_accent, style=style, voice=voice,
        weak_topics=weak_topics, pace=pace, answer_mode=answer_mode,
        plan=plan, sound_fx=int(sound_fx),
    )

    st.divider()
    used_today = get_daily_usage(student_id)
    if plan == "Free":
        st.caption(f"Daily Free Quota: **{used_today} / {FREE_DAILY_LIMIT}**")
        st.progress(min(1.0, used_today / FREE_DAILY_LIMIT))
    else:
        st.caption(f"⭐ Premium Unlimited • Used today: **{used_today}**")

    if int(saved.get("hearts", MAX_HEARTS)) < MAX_HEARTS:
        if st.button("💎 Refill Hearts (20 Gems)", use_container_width=True):
            if refill_hearts(student_id, MAX_HEARTS, gem_cost=20):
                st.success("Hearts refilled! ❤️")
                st.rerun()
            else:
                st.warning("Need 20 Gems — complete a lesson or quiz!")

    st.caption(f"Groq AI: {'✅ Ready' if GROQ_KEY else '❌ Missing key'}")
    st.caption(f"Tavily Search: {'✅ Ready' if TAVILY_KEY else '⚠️ Optional'}")

S = load_student(student_id)
lvl, lvl_xp, lvl_max = compute_level(int(S.get("xp", 0)))
league_name, league_icon = compute_league(int(S.get("xp", 0)))
sfx_on = bool(S.get("sound_fx", 1))

# -----------------------------------------------------------------------------
# DUOLINGO-STYLE TOP GAMIFICATION HUD
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="lv-hud">
      <div class="lv-hud-brand">🦉 LEARNIVERSE <span style="font-size:0.78rem;color:#64748b;font-weight:800;">LV.{lvl} • {S['grade']}</span></div>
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

# Play queued sound effect if triggered last turn
if st.session_state.get("pending_sfx"):
    play_sound_fx(st.session_state.pop("pending_sfx"), enabled=sfx_on)

# -----------------------------------------------------------------------------
# MAIN TABS
# -----------------------------------------------------------------------------
tabs = st.tabs([
    "🗺️ Learn Path",
    "💬 Live Tutor",
    "🎨 Whiteboard",
    "📝 Exam Mode",
    "🧠 Memory Cards",
    "💛 Daily Check-In",
])

# =============================================================================
# TAB 1: DUOLINGO-STYLE INTERACTIVE SKILL PATH + DAILY QUESTS
# =============================================================================
with tabs[0]:
    col_path, col_quests = st.columns([2.2, 1.1])

    with col_path:
        band = grade_to_band(S["grade"])
        nodes = SKILL_PATHS[band]
        done_nodes = get_completed_nodes(student_id)
        banner_class = "" if "1–5" in band or "9–10" in band else ("blue" if "6–8" in band else "purple")
        st.markdown(
            f"""
            <div class="lv-unit-banner {banner_class}">
              <div style="font-size:0.82rem;font-weight:800;opacity:0.9;">{band} • {S['language']}</div>
              <div style="font-size:1.3rem;font-weight:900;">Your Interactive Learning Path</div>
              <div style="font-size:0.88rem;opacity:0.95;">Complete bite-sized lessons to earn XP, Gems, and keep your 🔥 streak alive!</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Render winding Duolingo-like node path
        offsets = [0, 1, 2, 1, 0]
        for idx, node in enumerate(nodes):
            is_done = node["id"] in done_nodes
            cols = st.columns([1 + offsets[idx], 3, 2 - (offsets[idx] if offsets[idx] < 2 else 1.5)])
            with cols[1]:
                badge = "✅ Crowned" if is_done else f"Lesson {idx+1}"
                if st.button(
                    f"{node['icon']}  {node['title']}   •   {badge}",
                    key=f"node_{node['id']}",
                    type="secondary" if is_done else "primary",
                    use_container_width=True,
                ):
                    if int(S["hearts"]) <= 0 and S["plan"] == "Free":
                        st.error("Out of Hearts! Refill in the sidebar with 20 Gems or switch to Premium.")
                    else:
                        with st.spinner(f"Building your bite-sized lesson on {node['title']}..."):
                            lesson = generate_bite_lesson(S, f"{S['grade']} {node['title']}", num_steps=4)
                        if lesson and lesson.get("steps"):
                            st.session_state["active_lesson"] = lesson
                            st.session_state["active_node_id"] = node["id"]
                            st.session_state["lesson_step"] = 0
                            st.session_state["lesson_correct"] = 0
                            st.session_state["lesson_combo"] = 0
                            st.session_state["lesson_feedback"] = None
                            st.rerun()
                        else:
                            st.error("Could not generate lesson. Check GROQ_API_KEY.")

        # Active Duolingo-style bite-sized lesson player
        lesson = st.session_state.get("active_lesson")
        if lesson and lesson.get("steps"):
            st.divider()
            steps = lesson["steps"]
            step_i = int(st.session_state.get("lesson_step", 0))
            total_s = len(steps)

            st.progress(min(1.0, step_i / total_s))
            if step_i == 0 and st.session_state.get("lesson_feedback") is None:
                render_learni_mascot(
                    lesson.get("hook", "Let's learn something awesome together!"),
                    S["current_mood"], lang_code, voice, state="idle", auto_speak=False,
                )

            if step_i < total_s:
                cur = steps[step_i]
                st.markdown(f"### Step {step_i+1} of {total_s}: {cur.get('q', '')}")
                picked = st.radio("Choose the best answer:", cur.get("options", []), index=None, key=f"ls_opt_{step_i}")

                fb = st.session_state.get("lesson_feedback")
                if fb:
                    if fb["ok"]:
                        st.markdown(f"<div class='lv-correct'>🎉 {fb['msg']}</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div class='lv-wrong'>💡 {fb['msg']}</div>", unsafe_allow_html=True)
                    if st.button("CONTINUE ➡️", type="primary", use_container_width=True):
                        st.session_state["lesson_step"] = step_i + 1
                        st.session_state["lesson_feedback"] = None
                        st.rerun()
                else:
                    c_chk, c_quit = st.columns([3, 1])
                    if c_chk.button("CHECK ANSWER", type="primary", use_container_width=True, disabled=(picked is None)):
                        opts = cur.get("options", [])
                        correct_i = int(cur.get("answer_index", 0))
                        picked_i = opts.index(picked) if picked in opts else -1
                        if picked_i == correct_i:
                            combo = int(st.session_state.get("lesson_combo", 0)) + 1
                            st.session_state["lesson_combo"] = combo
                            st.session_state["lesson_correct"] = int(st.session_state.get("lesson_correct", 0)) + 1
                            bonus = 5 if combo >= 2 else 0
                            award_reward(student_id, xp_gain=10 + bonus, gems_gain=2)
                            st.session_state["lesson_feedback"] = {
                                "ok": True,
                                "msg": f"Spot on! +{10 + bonus} XP {'(🔥 Combo Bonus!)' if bonus else ''} — {cur.get('tip', '')}",
                            }
                            st.session_state["pending_sfx"] = "correct"
                        else:
                            st.session_state["lesson_combo"] = 0
                            if S["plan"] == "Free":
                                lose_heart(student_id)
                            correct_txt = opts[correct_i] if 0 <= correct_i < len(opts) else ""
                            upsert_student(student_id, last_mistake=f"Missed on {lesson.get('topic', '')}: {cur.get('q', '')[:60]}")
                            st.session_state["lesson_feedback"] = {
                                "ok": False,
                                "msg": f"Good try! Correct answer: {correct_txt}. {cur.get('tip', '')}",
                            }
                            st.session_state["pending_sfx"] = "wrong"
                        st.rerun()
                    if c_quit.button("Exit"):
                        st.session_state.pop("active_lesson", None)
                        st.rerun()
            else:
                # Lesson complete celebration!
                score = int(st.session_state.get("lesson_correct", 0))
                mark_node_completed(student_id, st.session_state.get("active_node_id", ""))
                award_reward(student_id, xp_gain=25, gems_gain=15, complete_lesson=True)
                increment_daily_usage(student_id)
                st.balloons()
                play_sound_fx("levelup", enabled=sfx_on)
                render_learni_mascot(
                    f"Lesson complete! You got {score}/{total_s} right and earned +25 bonus XP and +15 Gems!",
                    S["current_mood"], lang_code, voice, state="celebrate", auto_speak=False,
                )
                if st.button("Back to Learning Path", type="primary", use_container_width=True):
                    st.session_state.pop("active_lesson", None)
                    st.rerun()

    # Right sidebar column: Daily Quests + Level Progress
    with col_quests:
        st.markdown("#### 🎯 Daily Quests")
        d_xp = int(S.get("daily_xp", 0))
        d_les = int(S.get("daily_lessons", 0))
        d_ci = int(S.get("daily_checkin_done", 0))

        quests = [
            ("⚡ Earn 50 XP today", min(d_xp, DAILY_XP_GOAL), DAILY_XP_GOAL, "+10 💎"),
            ("🗺️ Finish 1 Path Lesson", min(d_les, 1), 1, "+15 💎"),
            ("💛 Complete Daily Check-In", min(d_ci, 1), 1, "+10 💎"),
        ]
        for label, cur_v, goal_v, rew in quests:
            pct = int((cur_v / goal_v) * 100) if goal_v else 0
            tick = "✅" if cur_v >= goal_v else ""
            st.markdown(
                f"""
                <div class="lv-quest-card">
                  <div style="display:flex;justify-content:space-between;font-weight:800;font-size:0.9rem;">
                    <span>{tick} {label}</span><span style="color:#ce82ff;">{rew}</span>
                  </div>
                  <div class="lv-xp-bar-bg"><div class="lv-xp-bar-fill" style="width:{pct}%;"></div></div>
                  <div style="font-size:0.78rem;color:#64748b;font-weight:700;margin-top:4px;">{cur_v} / {goal_v}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="lv-quest-card">
              <div style="font-weight:900;color:#1e293b;">Level {lvl} • {league_icon} {league_name}</div>
              <div class="lv-xp-bar-bg"><div class="lv-xp-bar-fill" style="width:{lvl_xp}%;background:linear-gradient(90deg,#1cb0f6,#58cc02);"></div></div>
              <div style="font-size:0.78rem;color:#64748b;font-weight:700;margin-top:4px;">{lvl_xp} / {lvl_max} XP to Level {lvl+1}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if S.get("weak_topics"):
            st.markdown(f"<div class='lv-tip'>🔁 Focus Reminder: {S['weak_topics']}</div>", unsafe_allow_html=True)

# =============================================================================
# TAB 2: UNIFIED LIVE TUTOR (TYPE / VOICE / VIDEO + PHOTO + WHISPER)
# =============================================================================
with tabs[1]:
    m1, m2 = st.columns([4, 1])
    mode = m1.radio("Classroom Mode (same memory):", ["💬 Type", "🎙️ Voice Call", "📹 Video Call"], horizontal=True)
    if m2.button("🗑️ Clear Chat", use_container_width=True):
        clear_chat(student_id)
        st.rerun()

    hist = get_recent_messages(student_id, limit=16)
    last_bot = next((m["content"] for m in reversed(hist) if m["role"] == "assistant"), "")
    auto_sp = bool(st.session_state.pop("speak_latest", False))

    if mode == "📹 Video Call":
        render_learni_mascot(
            last_bot or "Hi! Ask me anything by typing, speaking, or uploading a photo.",
            S["current_mood"], lang_code, voice,
            state="speaking" if auto_sp else "idle",
            auto_speak=auto_sp and answer_mode != "Text only",
        )

    if answer_mode != "Voice only" or not last_bot:
        for msg in hist[-8:]:
            with st.chat_message("user" if msg["role"] == "user" else "assistant"):
                st.markdown(msg["content"])
                if msg["role"] == "assistant":
                    st.caption(f"{msg['mode']} • {msg['created_at']}")

    if last_bot and answer_mode in ("Voice only", "Text + Voice") and mode != "📹 Video Call":
        render_tts_player(last_bot, lang_code=lang_code, voice_gender=voice, auto_play=auto_sp)

    st.divider()
    ask_way = st.radio("How do you want to ask?", ["Type", "Speak (Mic)", "Photo of Question"], horizontal=True)
    prompt_txt, img_b, img_t, go_send = "", None, None, False

    if ask_way == "Type":
        prompt_txt = st.text_area(f"Ask LEARNI in {language}:", placeholder="Explain photosynthesis with a real-life kitchen example...", height=80)
        go_send = st.button("🚀 Ask LEARNI (+10 XP)", type="primary")
    elif ask_way == "Speak (Mic)":
        aud = st.audio_input("Record your voice (Groq Whisper server-side)")
        if aud is not None:
            with st.spinner("Transcribing..."):
                heard = groq_transcribe(aud.getvalue(), "q.wav", lang_code.split("-")[0])
            if heard:
                prompt_txt = st.text_input("Heard (edit if needed):", value=heard)
                go_send = st.button("🚀 Send Voice Question (+10 XP)", type="primary")
            else:
                st.warning("Could not transcribe clearly. Try speaking closer to the mic.")
    else:
        ph = st.file_uploader("Upload textbook/worksheet photo", type=["png", "jpg", "jpeg"])
        prompt_txt = st.text_input("Instruction:", value="Solve this question step by step in simple language.")
        if ph is not None:
            st.image(ph, width=280)
            img_b, img_t = ph.getvalue(), ph.type
            go_send = st.button("📷 Solve Photo (+10 XP)", type="primary")

    if go_send and prompt_txt.strip():
        tag = "video" if "Video" in mode else ("voice" if "Voice" in mode or ask_way == "Speak (Mic)" else "type")
        with st.spinner("LEARNI is thinking..."):
            teach_with_memory(student_id, prompt_txt.strip(), mode=tag, image_bytes=img_b, image_type=img_t, use_search=(img_b is None))
        st.session_state["speak_latest"] = True
        st.session_state["pending_sfx"] = "correct"
        st.rerun()

# =============================================================================
# TAB 3: LIVE WHITEBOARD (DRAW + AI VISION CHECK)
# =============================================================================
with tabs[2]:
    st.subheader("🎨 Interactive Whiteboard")
    wl, wr = st.columns([3, 2])
    with wl:
        c1, c2, c3 = st.columns(3)
        pen_color = c1.color_picker("Pen", "#2563eb")
        pen_w = c2.slider("Width", 1, 10, 3)
        pen_mode = c3.selectbox("Shape", ["freedraw", "line", "rect", "circle"])
        try:
            from streamlit_drawable_canvas import st_canvas
            canvas = st_canvas(
                stroke_width=pen_w, stroke_color=pen_color, background_color="#ffffff",
                fill_color="rgba(37,99,235,0.12)", height=360, width=660,
                drawing_mode=pen_mode, key="lv_pro_canvas", return_image_data=True,
            )
            wb_q = st.text_input("Ask LEARNI:", value="Check my whiteboard steps. Praise what is right, point out any mistake, and show the next step.")
            if st.button("👀 Check My Work (+10 XP)", type="primary"):
                if canvas.image_data is not None:
                    png = canvas_rgba_to_png_bytes(canvas.image_data)
                    if png:
                        with st.spinner("Inspecting your whiteboard..."):
                            ans = teach_with_memory(student_id, wb_q, mode="whiteboard", image_bytes=png, image_type="image/png", use_search=False, topic_label="Whiteboard")
                        st.session_state["wb_notes"] = ans
                        st.session_state["pending_sfx"] = "correct"
                        st.rerun()
        except ImportError:
            st.warning("Install `streamlit-drawable-canvas` and `Pillow` to enable the drawing board.")
    with wr:
        st.markdown("#### 🧑‍🏫 LEARNI's Board Notes")
        notes = st.session_state.get("wb_notes") or "Draw your working on the left and press 'Check My Work' for instant step-by-step feedback!"
        st.markdown(f"<div class='lv-board'>{notes}</div>", unsafe_allow_html=True)

# =============================================================================
# TAB 4: EXAM MODE (INSTANT GRADING + XP + WEAK TOPIC AUTO-MEMORY)
# =============================================================================
with tabs[3]:
    st.subheader("📝 Exam Mode — Mock Test & Instant Result")
    ec1, ec2, ec3 = st.columns([3, 1, 1])
    ex_topic = ec1.text_input("Chapter / Topic", value=S.get("last_topic") or "Class 10 Science - Light Reflection and Refraction")
    ex_n = ec2.selectbox("Questions", [3, 5, 7], index=1)
    if ec3.button("Generate", type="primary", use_container_width=True):
        ok, _ = can_use_ai(student_id, S["plan"])
        if not ok:
            st.error("Free daily limit reached! Switch to Premium in sidebar.")
        else:
            with st.spinner("Creating mock test..."):
                paper = generate_exam_paper(S, ex_topic, int(ex_n))
            if paper and paper.get("questions"):
                increment_daily_usage(student_id)
                st.session_state["active_exam"] = paper
            else:
                st.error("Could not generate test. Check GROQ_API_KEY.")

    paper = st.session_state.get("active_exam")
    if paper and paper.get("questions"):
        picks: Dict[int, Optional[int]] = {}
        for i, q in enumerate(paper["questions"]):
            opts = q.get("options", [])
            ch = st.radio(f"Q{i+1}. {q.get('q', '')}", opts, index=None, key=f"exq_{i}")
            picks[i] = opts.index(ch) if ch in opts else None
        if st.button("✅ Submit & Grade Exam", type="primary"):
            tot = len(paper["questions"])
            sc = 0
            for i, q in enumerate(paper["questions"]):
                opts = q.get("options", [])
                ci = int(q.get("answer_index", 0))
                right = picks[i] == ci
                if right:
                    sc += 1
                st.markdown(f"**Q{i+1}:** {'✅' if right else '❌'} Correct: {opts[ci] if 0 <= ci < len(opts) else ''} — {q.get('explanation', '')}")
            pct = round((sc / tot) * 100, 1)
            award_reward(student_id, xp_gain=sc * 10 + 10, gems_gain=10)
            if pct < 60:
                append_weak_topic(student_id, ex_topic)
                upsert_student(student_id, last_mistake=f"{sc}/{tot} on {ex_topic}")
                msg = f"Keep going! {sc}/{tot} ({pct}%). Added '{ex_topic}' to your weak topics for gentle practice."
                st.warning(msg)
                play_sound_fx("wrong", sfx_on)
            else:
                msg = f"Champion score! {sc}/{tot} ({pct}%)! +{sc*10+10} XP & +10 Gems!"
                st.success(msg)
                st.balloons()
                play_sound_fx("levelup", sfx_on)
            save_exam(student_id, ex_topic, S["grade"], sc, tot, msg)

    past = get_exams(student_id)
    if past:
        st.divider()
        st.markdown("#### Recent Exam Scores")
        for ex in past:
            st.markdown(f"- **{ex['topic']}** — **{ex['score']}/{ex['total']}** ({ex['percentage']}%) • *{ex['created_at']}*")

# =============================================================================
# TAB 5: MEMORY MODE (MNEMONICS + FLASHCARDS + SPACED REVIEW)
# =============================================================================
with tabs[4]:
    st.subheader("🧠 Memory Mode — Tricks & Flashcards")
    fc1, fc2, fc3 = st.columns([3, 1, 1])
    fc_t = fc1.text_input("Topic", value=S.get("last_topic") or "Class 10 Maths - Trigonometry")
    fc_n = fc2.selectbox("Cards", [3, 5, 7], index=1)
    if fc3.button("Create", type="primary", use_container_width=True):
        ok, _ = can_use_ai(student_id, S["plan"])
        if not ok:
            st.error("Free daily limit reached.")
        else:
            with st.spinner("Creating flashcards & memory tricks..."):
                cards = generate_flashcards(S, fc_t, int(fc_n))
            if cards:
                increment_daily_usage(student_id)
                add_flashcards(student_id, fc_t, cards)
                award_reward(student_id, xp_gain=10, gems_gain=5)
                st.success(f"Saved {len(cards)} flashcards! +10 XP")
                st.rerun()

    for c in get_flashcards(student_id):
        with st.expander(f"📌 [{c['topic']}]  {c['front']}   •   Mastery {c['mastery']}/5"):
            st.markdown(f"**Answer:** {c['back']}")
            if c.get("mnemonic"):
                st.markdown(f"**🧠 Memory Trick:** {c['mnemonic']}")
            b1, b2, b3 = st.columns([1, 1, 4])
            if b1.button("👍 Got it (+2 XP)", key=f"up_{c['id']}"):
                update_flashcard_mastery(c["id"], 1)
                award_reward(student_id, xp_gain=2)
                st.rerun()
            if b2.button("🔁 Review", key=f"dn_{c['id']}"):
                update_flashcard_mastery(c["id"], -1)
                st.rerun()
            if b3.button("🗑️ Delete", key=f"dl_{c['id']}"):
                delete_flashcard(c["id"])
                st.rerun()

# =============================================================================
# TAB 6: DAILY CHECK-IN (EMPATHETIC HUMAN TEACHER)
# =============================================================================
with tabs[5]:
    st.subheader("💛 Daily Check-In — LEARNI Cares")
    mood = st.selectbox("How was your day / mood?", ["Happy", "Neutral", "Sad", "Tired", "Confused", "Angry"])
    energy = st.select_slider("Energy level", ["Very Low", "Low", "Okay", "Good", "High"], value="Okay")
    understood = st.radio(
        f"Did you understand yesterday's topic ({S.get('last_topic') or 'previous lesson'})?",
        ["Yes, clearly!", "Partly", "No, confusing", "Didn't study yesterday"],
        horizontal=True,
    )
    ex_res = st.text_input("Latest exam result (optional)", placeholder="e.g., Got 19/20 in Maths or struggled in Science")
    note = st.text_area("Anything on your mind?")

    if st.button("💌 Check In With LEARNI (+15 XP, +10 Gems)", type="primary"):
        ci_p = (
            f"Daily check-in: mood={mood}, energy={energy}, understood_yesterday={understood}, "
            f"exam_result={ex_res or 'none'}, note={note or 'none'}. "
            "Respond like a warm caring mentor in their language. "
            "If bad exam or sad/tired, comfort warmly FIRST and give a gentle 3-step recovery plan. "
            "If happy or good exam, celebrate enthusiastically and give a fun next challenge."
        )
        with st.spinner("LEARNI is replying..."):
            rep = teach_with_memory(student_id, ci_p, mode="checkin", use_search=False, topic_label="Daily Check-In")
        save_checkin(student_id, mood, energy, understood, ex_res, note, rep)
        award_reward(student_id, xp_gain=5, gems_gain=10)
        render_learni_mascot(rep, mood, lang_code, voice, state="celebrate" if mood == "Happy" else "encourage", auto_speak=False)

    cis = get_checkins(student_id)
    if cis:
        st.divider()
        st.markdown("#### Check-In Memory Log")
        for c in cis:
            st.markdown(f"**{c['created_at']}** — {c['mood']} | Energy: {c['energy']} | Exam: {c['exam_result'] or '—'}")
            if c.get("teacher_reply"):
                st.caption(c["teacher_reply"][:240])
