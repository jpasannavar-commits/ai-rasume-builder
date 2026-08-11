import streamlit as st
import os
import json
import re
import time
from dotenv import load_dotenv
from fpdf import FPDF

# Use new google-genai SDK (not deprecated google-generativeai)
try:
    from google import genai
    from google.genai import types as genai_types
    _NEW_SDK = True
except ImportError:
    import google.generativeai as genai_old
    _NEW_SDK = False

# ─── Auto-load API key from .env ─────────────────────────────────────────────
load_dotenv()
_API_KEY = os.getenv("GOOGLE_API_KEY", "")

st.set_page_config(
    page_title="AI Resume Builder Pro",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Poppins:wght@600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp {
    background: linear-gradient(145deg, #f0f7ff 0%, #ffffff 35%, #f8fbff 65%, #eef5ff 100%);
    min-height: 100vh;
}
header[data-testid="stHeader"] { display: none; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e3a5f 0%, #0f2440 100%) !important;
    border-right: 1px solid rgba(59,130,246,0.20);
    box-shadow: 4px 0 20px rgba(0,0,0,0.08);
}
[data-testid="stSidebar"] * { color: #e2eeff !important; }
[data-testid="stSidebar"] label { color: #bdd4f5 !important; }
[data-testid="stSidebar"] .stTextInput > div > div > input {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.18) !important;
    color: #e2eeff !important; border-radius: 10px !important;
}
.hero {
    background: linear-gradient(135deg, #1e40af 0%, #2563eb 30%, #3b82f6 60%, #0ea5e9 100%);
    border-radius: 28px; padding: 3.5rem 2.5rem; text-align: center; margin-bottom: 2rem;
    box-shadow: 0 20px 60px rgba(37,99,235,0.30), inset 0 1px 0 rgba(255,255,255,0.20);
    animation: heroFadeIn 0.8s ease;
}
@keyframes heroFadeIn { from { opacity:0; transform:translateY(-20px); } to { opacity:1; transform:translateY(0); } }
.hero h1 {
    font-family: 'Poppins', sans-serif; font-size: 3.2rem; font-weight: 800; color: #ffffff;
    margin: 0 0 0.6rem 0; text-shadow: 0 2px 20px rgba(0,0,0,0.15);
}
.hero p { color: rgba(255,255,255,0.88); font-size: 1.15rem; margin: 0; }
.hero-badge {
    display: inline-block; background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.30); border-radius: 20px;
    padding: 4px 16px; font-size: 0.8rem; color: rgba(255,255,255,0.90);
    margin-bottom: 1rem; font-weight: 500; letter-spacing: 0.05em;
}
.section-label {
    font-size: 0.72rem; font-weight: 700; letter-spacing: 0.12em; color: #2563eb;
    text-transform: uppercase; margin-bottom: 0.65rem;
    padding-bottom: 0.4rem; border-bottom: 2px solid rgba(37,99,235,0.12);
}
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #ffffff !important; border: 1.5px solid #e2e8f0 !important;
    border-radius: 12px !important; color: #1e293b !important; font-size: 0.9rem !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #3b82f6 !important; box-shadow: 0 0 0 4px rgba(59,130,246,0.12) !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder { color: #94a3b8 !important; }
label { color: #374151 !important; font-size: 0.85rem !important; font-weight: 500 !important; }
.stSelectbox > div > div {
    background: #ffffff !important; border: 1.5px solid #e2e8f0 !important;
    border-radius: 12px !important; color: #1e293b !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
}
.stSelectbox > div > div > div { color: #1e293b !important; }
.stButton > button {
    background: linear-gradient(135deg, #1d4ed8, #2563eb, #3b82f6) !important;
    color: #fff !important; border: none !important; border-radius: 14px !important;
    font-weight: 700 !important; font-size: 0.95rem !important;
    box-shadow: 0 4px 20px rgba(37,99,235,0.35) !important;
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 12px 35px rgba(37,99,235,0.50) !important;
    background: linear-gradient(135deg, #1e40af, #1d4ed8, #2563eb) !important;
}
.stDownloadButton > button {
    background: linear-gradient(135deg, #ffffff, #f8faff) !important;
    color: #1d4ed8 !important; border: 2px solid #3b82f6 !important;
    border-radius: 14px !important; font-weight: 700 !important;
    box-shadow: 0 4px 15px rgba(59,130,246,0.15) !important; transition: all 0.25s !important;
}
.stDownloadButton > button:hover {
    transform: translateY(-2px) !important;
    background: linear-gradient(135deg, #eff6ff, #dbeafe) !important;
    box-shadow: 0 10px 28px rgba(59,130,246,0.30) !important;
}
.resume-preview {
    background: #ffffff; border: 1.5px solid #e2e8f0; border-radius: 20px;
    padding: 2.5rem; color: #1e293b; line-height: 1.9; white-space: pre-wrap;
    font-size: 0.9rem; max-height: 650px; overflow-y: auto;
    box-shadow: 0 4px 20px rgba(0,0,0,0.06);
}
.card {
    background: #ffffff; border: 1.5px solid #e8eef8; border-radius: 20px;
    padding: 1.5rem; box-shadow: 0 4px 20px rgba(0,0,0,0.06);
    transition: transform 0.2s, box-shadow 0.2s; margin-bottom: 1rem;
}
.card:hover { transform: translateY(-3px); box-shadow: 0 12px 35px rgba(37,99,235,0.12); border-color: #bfdbfe; }
.metric-tile {
    background: linear-gradient(135deg, #eff6ff, #dbeafe); border: 1.5px solid #bfdbfe;
    border-radius: 18px; padding: 1.5rem; text-align: center;
    box-shadow: 0 4px 15px rgba(59,130,246,0.10); transition: transform 0.2s;
}
.metric-tile:hover { transform: translateY(-3px); }
.metric-tile h3 { color: #1d4ed8; font-size: 2rem; margin: 0; font-weight: 800; }
.metric-tile p  { color: #3b82f6; font-size: 0.83rem; margin: 0.3rem 0 0; font-weight: 500; }
.stTabs [data-baseweb="tab-list"] {
    gap: 8px; background: #ffffff; border-radius: 16px; padding: 8px;
    border: 1.5px solid #e2e8f0; box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px !important; color: #64748b !important; font-weight: 600 !important;
    border: none !important; background: transparent !important;
    transition: all 0.2s !important; font-size: 0.88rem !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #1d4ed8, #3b82f6) !important;
    color: #fff !important; box-shadow: 0 4px 16px rgba(29,78,216,0.35) !important;
}
.suggest-card {
    background: linear-gradient(135deg, #eff6ff, #f8fbff);
    border-left: 4px solid #3b82f6; padding: 0.9rem 1.2rem;
    border-radius: 0 14px 14px 0; margin: 0.5rem 0; color: #1e293b;
    font-size: 0.88rem; box-shadow: 0 2px 8px rgba(59,130,246,0.08);
}
.tag-green { background:#d1fae5;color:#065f46;padding:4px 14px;border-radius:20px;margin:3px;display:inline-block;font-size:0.8rem;font-weight:600;border:1px solid #a7f3d0; }
.tag-blue  { background:#dbeafe;color:#1e40af;padding:4px 14px;border-radius:20px;margin:3px;display:inline-block;font-size:0.8rem;font-weight:600;border:1px solid #bfdbfe; }
.tag-red   { background:#fee2e2;color:#991b1b;padding:4px 14px;border-radius:20px;margin:3px;display:inline-block;font-size:0.8rem;font-weight:600;border:1px solid #fecaca; }
.tag-purple{ background:#ede9fe;color:#4c1d95;padding:4px 14px;border-radius:20px;margin:3px;display:inline-block;font-size:0.8rem;font-weight:600;border:1px solid #c4b5fd; }
hr { border-color: #e2e8f0 !important; }
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #f1f5f9; }
::-webkit-scrollbar-thumb { background: linear-gradient(#3b82f6, #1d4ed8); border-radius: 3px; }
.stProgress > div > div { background: linear-gradient(90deg, #1d4ed8, #3b82f6) !important; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ─── AI helpers ───────────────────────────────────────────────────────────────
# Confirmed working models from live API (gemini-2.5-flash is newest & free)
_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-flash-latest",
]


def _ai(prompt: str, retries: int = 3) -> str:
    """
    Call Gemini using the new google-genai SDK with automatic retry
    on rate limits and model fallback.
    """
    # Prefer key from session state (if user entered one) over .env
    key = ""
    if "api_key_input" in st.session_state and st.session_state["api_key_input"]:
        key = st.session_state["api_key_input"]
    else:
        key = os.getenv("GOOGLE_API_KEY", _API_KEY)

    if not key:
        return (
            "⚠️ No Google API key found.\n"
            "Add GOOGLE_API_KEY=your_key to the .env file, "
            "or paste your key in the sidebar."
        )

    last_error = ""

    if _NEW_SDK:
        # ── New google-genai SDK ──────────────────────────────────────────
        client = genai.Client(api_key=key)
        for model_name in _MODELS:
            for attempt in range(retries):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                    )
                    return response.text
                except Exception as e:
                    err_str = str(e)
                    last_error = err_str
                    if "429" in err_str or "quota" in err_str.lower() or "RESOURCE_EXHAUSTED" in err_str:
                        wait = 15 * (attempt + 1)
                        m = re.search(r"retry[_ ]after[: ]+(\d+)", err_str, re.IGNORECASE)
                        if m:
                            wait = int(m.group(1)) + 2
                        if attempt < retries - 1:
                            st.toast(f"⏳ Rate limit on {model_name}. Retry in {wait}s "
                                     f"({attempt+2}/{retries})", icon="⏳")
                            time.sleep(wait)
                            continue
                        else:
                            st.toast(f"⏭ Trying next model after {model_name}...", icon="🔄")
                            break
                    elif any(x in err_str for x in ["404", "not found", "NOT_FOUND", "invalid"]):
                        # Model unavailable — silently try next
                        break
                    else:
                        return f"❌ AI Error: {err_str}"
    else:
        # ── Legacy google-generativeai SDK fallback ───────────────────────
        genai_old.configure(api_key=key)  # noqa
        for model_name in _MODELS:
            for attempt in range(retries):
                try:
                    model = genai_old.GenerativeModel(model_name)  # noqa
                    resp = model.generate_content(prompt)
                    return resp.text
                except Exception as e:
                    err_str = str(e)
                    last_error = err_str
                    if "429" in err_str or "quota" in err_str.lower():
                        wait = 15 * (attempt + 1)
                        if attempt < retries - 1:
                            time.sleep(wait)
                            continue
                        break
                    elif any(x in err_str for x in ["404", "not found", "NOT_FOUND"]):
                        break
                    else:
                        return f"❌ AI Error: {err_str}"

    # All models exhausted
    if "429" in last_error or "quota" in last_error.lower() or "RESOURCE_EXHAUSTED" in last_error:
        return (
            "⚠️ **AI quota exceeded.** Free tier limit reached.\n\n"
            "**Solutions:**\n"
            "- Wait 1–2 minutes and try again\n"
            "- Check quota at https://ai.dev/rate-limit\n"
            "- Your form data is saved — use 'Generate Without AI' to get a PDF now."
        )
    return f"❌ All AI models failed. Last error: {last_error}"


def generate_resume(fd: dict, template: str = "Modern") -> str:
    style = {
        "Modern":    "clean, modern ATS-optimised layout with clear headings and concise bullet points",
        "Classic":   "traditional chronological format, formal tone, conservative",
        "Creative":  "creative and dynamic, bold achievements, action-focused language",
        "Executive": "executive-level tone, leadership focus, strategic impact emphasis",
        "Technical": "technical depth, skills-first layout, project and stack details emphasized",
    }.get(template, "clean, professional layout")
    return _ai(
        f"You are an expert resume writer. Create a {style} resume "
        "using ONLY the information below. Sections: Contact Information, Professional Summary, "
        "Work Experience, Education, Skills, Certifications, Projects. "
        "Use bullet points. Return ONLY the resume text.\n\n"
        f"Name: {fd.get('name')} | Email: {fd.get('email')} | Phone: {fd.get('phone')}\n"
        f"Location: {fd.get('location')} | LinkedIn: {fd.get('linkedin')} | Portfolio: {fd.get('website')}\n"
        f"Target Role: {fd.get('target_role')} | Industry: {fd.get('industry')}\n\n"
        f"Summary: {fd.get('summary')}\n\n"
        f"Experience:\n{fd.get('experience')}\n\n"
        f"Education:\n{fd.get('education')}\n\n"
        f"Skills: {fd.get('skills')}\n"
        f"Certifications: {fd.get('certifications')}\n\n"
        f"Projects:\n{fd.get('projects')}\n\n"
        f"Achievements:\n{fd.get('achievements')}\n\n"
        f"Additional: {fd.get('additional')}"
    )


def generate_cover(fd: dict, jd: str) -> str:
    return _ai(
        f"Write a compelling, personalised cover letter for {fd.get('name')} "
        f"applying to:\n{jd}\n\n"
        f"Skills: {fd.get('skills')}\nExperience: {fd.get('experience')}\n"
        "Return ONLY the cover letter."
    )


def score_ats(resume: str, jd: str) -> str:
    return _ai(
        "Act as an ATS expert. Analyse the resume against the job description. "
        "Return valid JSON (no markdown fences) with keys: "
        "\"score\" (integer 0-100), \"matched_keywords\" (array), "
        "\"missing_keywords\" (array), \"suggestions\" (array of 3 strings).\n\n"
        f"Resume:\n{resume}\n\nJob Description:\n{jd}"
    )


def analyze_skills_gap(fd: dict, jd: str) -> str:
    return _ai(
        "Act as a career expert. Analyze the skills gap. "
        "Return valid JSON (no markdown fences) with keys: "
        "\"existing_skills\" (array), \"missing_skills\" (array), "
        "\"quick_wins\" (array of 3), \"learning_resources\" (array of 3), "
        "\"timeline_weeks\" (integer), \"overall_fit\" (Excellent/Good/Fair/Needs Work).\n\n"
        f"Candidate Skills: {fd.get('skills')}\n"
        f"Experience: {fd.get('experience')}\n"
        f"Job Description:\n{jd}"
    )


def optimize_linkedin(fd: dict) -> str:
    return _ai(
        "You are a LinkedIn profile expert. Based on the resume data, create optimized content. "
        "Return valid JSON (no markdown fences) with keys: "
        "\"headline\" (string, max 220 chars), \"about\" (string, 300-400 words, first-person), "
        "\"featured_skills\" (array of 5), \"standout_summary\" (string).\n\n"
        f"Name: {fd.get('name')} | Role: {fd.get('target_role')} | Industry: {fd.get('industry')}\n"
        f"Skills: {fd.get('skills')}\nExperience: {fd.get('experience')}\n"
        f"Summary: {fd.get('summary')}"
    )


def generate_interview_questions(fd: dict, jd: str) -> str:
    return _ai(
        "You are an expert interviewer. Generate targeted interview questions. "
        "Return valid JSON (no markdown fences) with keys: "
        "\"behavioral\" (array of 4), \"technical\" (array of 4), "
        "\"situational\" (array of 3), \"questions_to_ask_employer\" (array of 3).\n\n"
        f"Candidate: {fd.get('name')} | Role: {fd.get('target_role')}\n"
        f"Skills: {fd.get('skills')}\nExperience: {fd.get('experience')}\n"
        f"Job Description:\n{jd}"
    )


def build_basic_resume(fd: dict) -> str:
    """Builds a plain-text resume from form data (no AI needed)."""
    lines = []
    lines.append(fd.get("name","").upper())
    lines.append(fd.get("target_role",""))
    contact = " | ".join(filter(None,[fd.get("email"),fd.get("phone"),fd.get("location")]))
    lines.append(contact)
    if fd.get("linkedin"): lines.append(fd.get("linkedin"))
    if fd.get("website"):  lines.append(fd.get("website"))
    lines.append("")
    if fd.get("summary"):
        lines += ["PROFESSIONAL SUMMARY", "-"*40, fd.get("summary",""), ""]
    if fd.get("experience"):
        lines += ["WORK EXPERIENCE", "-"*40, fd.get("experience",""), ""]
    if fd.get("education"):
        lines += ["EDUCATION", "-"*40, fd.get("education",""), ""]
    if fd.get("skills"):
        lines += ["SKILLS", "-"*40, fd.get("skills",""), ""]
    if fd.get("certifications"):
        lines += ["CERTIFICATIONS", "-"*40, fd.get("certifications",""), ""]
    if fd.get("projects"):
        lines += ["PROJECTS", "-"*40, fd.get("projects",""), ""]
    if fd.get("achievements"):
        lines += ["ACHIEVEMENTS", "-"*40, fd.get("achievements",""), ""]
    if fd.get("additional"):
        lines += ["ADDITIONAL", "-"*40, fd.get("additional",""), ""]
    return "\n".join(lines)


def _safe(text: str) -> str:
    """Encode text safely for FPDF (latin-1)."""
    return text.encode("latin-1", "replace").decode("latin-1")


def build_pdf(text: str, name: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(29, 78, 216)
    pdf.cell(0, 13, _safe(name if name else "Resume"), ln=True, align="C")
    pdf.set_draw_color(59, 130, 246)
    pdf.set_line_width(1.0)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 41, 59)
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            pdf.ln(3)
            continue
        if s.isupper() and len(s) < 50:
            pdf.ln(4)
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(29, 78, 216)
            pdf.cell(0, 8, _safe(s), ln=True)
            pdf.set_draw_color(147, 197, 253)
            pdf.set_line_width(0.4)
            pdf.line(18, pdf.get_y(), 192, pdf.get_y())
            pdf.ln(2)
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(30, 41, 59)
        elif s.startswith(("*", "-", "•")):
            pdf.set_x(24)
            pdf.multi_cell(0, 6, _safe("• " + s.lstrip("*-• ")))
        else:
            pdf.multi_cell(0, 6, _safe(s))
    return bytes(pdf.output())


# ─── Session state ────────────────────────────────────────────────────────────
for _key, _val in {
    "resume_text":    "",
    "cover_letter":   "",
    "ats_result":     "",
    "skills_gap":     "",
    "linkedin_data":  "",
    "interview_qs":   "",
    "form_data":      {},
    "resume_template": "Modern",
}.items():
    if _key not in st.session_state:
        st.session_state[_key] = _val


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<div style='text-align:center;padding:1.2rem 0;'>"
        "<span style='font-size:3rem;'>✨</span>"
        "<h2 style='color:#93c5fd;margin:0.3rem 0;font-weight:800;font-size:1.3rem;'>AI Resume Builder Pro</h2>"
        "<p style='color:#60a5fa;font-size:0.75rem;margin:0;'>Powered by Google Gemini</p>"
        "</div>", unsafe_allow_html=True)
    st.divider()
    st.markdown('<div class="section-label" style="color:#93c5fd;border-color:rgba(147,197,253,0.2);">🔑 API Configuration</div>', unsafe_allow_html=True)
    user_key = st.text_input("Google API Key (override .env)", type="password", placeholder="AIza...", key="api_key_input")
    if user_key:
        os.environ["GOOGLE_API_KEY"] = user_key
    has_key = bool(os.getenv("GOOGLE_API_KEY"))
    if has_key:
        st.markdown("<span style='color:#86efac;font-size:0.8rem;'>✅ API Key loaded</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span style='color:#fca5a5;font-size:0.8rem;'>⚠️ No API Key – AI disabled</span>", unsafe_allow_html=True)
    st.divider()
    st.markdown('<div class="section-label" style="color:#93c5fd;border-color:rgba(147,197,253,0.2);">⚡ AI Models</div>', unsafe_allow_html=True)
    st.markdown(
        "<ul style='color:#93c5fd;font-size:0.8rem;padding-left:1.2rem;line-height:2;margin:0;'>"
        "<li>gemini-2.0-flash <span style='color:#86efac;font-size:0.7rem;'>(primary)</span></li>"
        "<li>gemini-2.0-flash-lite <span style='color:#fbbf24;font-size:0.7rem;'>(fallback)</span></li>"
        "<li>gemini-1.5-flash-latest <span style='color:#fbbf24;font-size:0.7rem;'>(fallback)</span></li>"
        "<li>gemini-1.5-pro-latest <span style='color:#f87171;font-size:0.7rem;'>(fallback)</span></li>"
        "</ul>", unsafe_allow_html=True)
    st.divider()
    st.markdown('<div class="section-label" style="color:#93c5fd;border-color:rgba(147,197,253,0.2);">📖 Quick Guide</div>', unsafe_allow_html=True)
    for num, text in [("1","Fill in your details"),("2","Pick a template"),("3","Generate with AI"),("4","Score against jobs"),("5","Download PDF/TXT")]:
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:0.5rem;margin-bottom:0.4rem;'>"
            f"<span style='background:linear-gradient(135deg,#1d4ed8,#3b82f6);color:white;"
            f"border-radius:50%;width:22px;height:22px;display:inline-flex;align-items:center;"
            f"justify-content:center;font-weight:700;font-size:0.75rem;flex-shrink:0;'>{num}</span>"
            f"<span style='color:#bdd4f5;font-size:0.82rem;'>{text}</span></div>",
            unsafe_allow_html=True)
    st.divider()
    st.markdown("<p style='color:#4b6fa8;font-size:0.73rem;text-align:center;margin:0;'>Made with ✨ using Streamlit + Gemini</p>", unsafe_allow_html=True)


# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown(
    "<div class='hero'>"
    "<div class='hero-badge'>✨ Powered by Google Gemini AI</div>"
    "<h1>✨ AI Resume Builder Pro</h1>"
    "<p>Professional resumes · ATS Scorer · LinkedIn Optimizer · Skills Gap Analysis · Interview Prep</p>"
    "</div>", unsafe_allow_html=True)

s1, s2, s3, s4 = st.columns(4)
for _col, _icon, _val, _lbl in zip([s1,s2,s3,s4],["📄","🎯","💡","⚡"],["5+","ATS","AI","Free"],["Templates","Optimised","Powered","to Use"]):
    with _col:
        st.markdown(
            f"<div class='metric-tile'><h3>{_icon}</h3>"
            f"<p style='font-size:1.1rem;font-weight:800;color:#1d4ed8;margin:0.2rem 0 0;'>{_val}</p>"
            f"<p>{_lbl}</p></div>", unsafe_allow_html=True)
st.write("")

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📝 Build Resume",
    "📊 ATS Scorer",
    "💌 Cover Letter",
    "🎯 Skills Gap",
    "💼 LinkedIn",
    "📥 Download",
])


# ════════════════════════════ TAB 1 – BUILD ══════════════════════════════════
with tab1:
    st.markdown('<div class="section-label">🎨 Resume Template</div>', unsafe_allow_html=True)
    _templates = ["Modern","Classic","Creative","Executive","Technical"]
    _t_icons   = {"Modern":"🔷","Classic":"📋","Creative":"🎨","Executive":"👔","Technical":"⚙️"}
    _tcols = st.columns(len(_templates))
    for _tcol, _tmpl in zip(_tcols, _templates):
        with _tcol:
            _sel = st.session_state["resume_template"] == _tmpl
            _bdr = "border:2px solid #1d4ed8;background:#eff6ff;" if _sel else "border:2px solid #e2e8f0;"
            st.markdown(
                f"<div style='{_bdr}border-radius:16px;padding:1rem;text-align:center;transition:all 0.25s;'>"
                f"<div style='font-size:1.5rem;'>{_t_icons[_tmpl]}</div>"
                f"<div style='font-weight:700;color:#1e3a8a;font-size:0.85rem;'>{_tmpl}</div>"
                f"</div>", unsafe_allow_html=True)
            if st.button("Select", key=f"tmpl_{_tmpl}", use_container_width=True):
                st.session_state["resume_template"] = _tmpl
                st.rerun()
    st.markdown(f"<p style='color:#3b82f6;font-size:0.85rem;margin:0.5rem 0 1.5rem;'>✓ Template: <strong>{st.session_state['resume_template']}</strong></p>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        st.markdown('<div class="section-label">👤 Personal Information</div>', unsafe_allow_html=True)
        r1, r2 = st.columns(2)
        with r1:
            name     = st.text_input("Full Name *",  placeholder="Jane Doe",            key="name")
            phone    = st.text_input("Phone",         placeholder="+1 555-000-0000",      key="phone")
            linkedin = st.text_input("LinkedIn URL",  placeholder="linkedin.com/in/jane", key="linkedin")
        with r2:
            email    = st.text_input("Email *",       placeholder="jane@example.com",     key="email")
            location = st.text_input("Location",      placeholder="New York, NY",         key="location")
            website  = st.text_input("Portfolio",     placeholder="janedoe.dev",          key="website")
        st.markdown('<div class="section-label" style="margin-top:1rem;">🎯 Target Role</div>', unsafe_allow_html=True)
        t1, t2 = st.columns(2)
        with t1:
            target_role = st.text_input("Job Title", placeholder="Senior Software Engineer", key="target_role")
        with t2:
            industry = st.selectbox("Industry", ["Technology","Finance","Healthcare","Marketing","Education","Engineering","Design","Sales","Operations","Other"], key="industry")
        st.markdown('<div class="section-label" style="margin-top:1rem;">📝 Professional Summary</div>', unsafe_allow_html=True)
        summary = st.text_area("Brief summary (AI will enhance it)", placeholder="Experienced engineer with 5+ years building scalable web apps...", height=100, key="summary")
        st.markdown('<div class="section-label" style="margin-top:1rem;">💼 Work Experience</div>', unsafe_allow_html=True)
        experience = st.text_area("Work history (most recent first)", placeholder="Software Engineer - Acme Corp (2021-Present)\n- Built REST APIs serving 1M+ daily requests", height=170, key="experience")
        st.markdown('<div class="section-label" style="margin-top:1rem;">🎓 Education</div>', unsafe_allow_html=True)
        education = st.text_area("Education", placeholder="B.S. Computer Science - MIT (2019)\nGPA: 3.8 | Dean's List", height=85, key="education")

    with col_right:
        st.markdown('<div class="section-label">🛠️ Technical Skills</div>', unsafe_allow_html=True)
        skills = st.text_area("Skills (comma-separated)", placeholder="Python, JavaScript, React, AWS, Docker...", height=85, key="skills")
        st.markdown('<div class="section-label" style="margin-top:1rem;">🌐 Languages</div>', unsafe_allow_html=True)
        languages = st.text_input("Languages spoken", placeholder="English (Native), Spanish (Fluent)", key="languages")
        st.markdown('<div class="section-label" style="margin-top:1rem;">🏆 Certifications</div>', unsafe_allow_html=True)
        certifications = st.text_area("Certifications & Awards", placeholder="AWS Certified Solutions Architect (2023)", height=85, key="certifications")
        st.markdown('<div class="section-label" style="margin-top:1rem;">🚀 Projects</div>', unsafe_allow_html=True)
        projects = st.text_area("Key projects", placeholder="AI Chatbot (2024)\n- Built LLM chatbot with 95% satisfaction rate", height=110, key="projects")
        st.markdown('<div class="section-label" style="margin-top:1rem;">📊 Achievements & Metrics</div>', unsafe_allow_html=True)
        achievements = st.text_area("Quantified achievements", placeholder="Reduced load time by 60%\nIncreased revenue by $2M", height=80, key="achievements")
        st.markdown('<div class="section-label" style="margin-top:1rem;">➕ Additional</div>', unsafe_allow_html=True)
        additional_raw = st.text_area("Volunteer, hobbies, publications", placeholder="Open source contributor", height=70, key="additional")
        additional = (f"Languages: {languages}\n" if languages else "") + additional_raw
        st.write("")
        if st.button("✨ Generate with AI", key="generate_ai_btn", use_container_width=True):
            if not name or not email:
                st.error("⚠️ Please fill in at least your Name and Email.")
            else:
                fd = dict(name=name,email=email,phone=phone,location=location,
                          linkedin=linkedin,website=website,target_role=target_role,
                          industry=industry,summary=summary,experience=experience,
                          education=education,skills=skills,certifications=certifications,
                          projects=projects,achievements=achievements,additional=additional)
                st.session_state["form_data"] = fd
                with st.spinner("✨ Generating your AI-powered resume..."):
                    result = generate_resume(fd, st.session_state["resume_template"])
                if "⚠️ **AI quota exceeded**" in result:
                    st.warning(result)
                    st.info("💡 Using offline mode — your data is saved.")
                    st.session_state["resume_text"] = build_basic_resume(fd)
                elif "❌" in result:
                    st.error(result)
                else:
                    st.session_state["resume_text"] = result
                    st.success("✅ AI Resume generated! Check the Download tab.")
        if st.button("📄 Generate Without AI (Instant)", key="generate_offline_btn", use_container_width=True):
            if not name or not email:
                st.error("⚠️ Please fill in at least your Name and Email.")
            else:
                fd = dict(name=name,email=email,phone=phone,location=location,
                          linkedin=linkedin,website=website,target_role=target_role,
                          industry=industry,summary=summary,experience=experience,
                          education=education,skills=skills,certifications=certifications,
                          projects=projects,achievements=achievements,additional=additional)
                st.session_state["form_data"] = fd
                st.session_state["resume_text"] = build_basic_resume(fd)
                st.success("✅ Resume built instantly! Check the Download tab.")
        if st.session_state["resume_text"]:
            st.markdown('<div class="section-label" style="margin-top:1rem;">👁️ Preview</div>', unsafe_allow_html=True)
            _preview = st.session_state["resume_text"].replace("<","&lt;").replace(">","&gt;")
            st.markdown(f'<div class="resume-preview">{_preview}</div>', unsafe_allow_html=True)


# ════════════════════════════ TAB 2 – ATS ════════════════════════════════════
with tab2:
    st.markdown('<div class="section-label">📊 ATS Compatibility Scorer</div>', unsafe_allow_html=True)
    st.markdown("<div class='card'><p style='color:#374151;margin:0;'>Paste a job description to get an ATS score, matched keywords, and AI improvement tips.</p></div>", unsafe_allow_html=True)
    jd_ats = st.text_area("Paste the Job Description", placeholder="We are looking for a Senior Software Engineer with 5+ years of Python...", height=220, key="jd_ats")
    if st.button("🔍 Score My Resume", key="score_btn", use_container_width=True):
        if not st.session_state["resume_text"]:
            st.warning("⚠️ Generate your resume in the Build Resume tab first.")
        elif not jd_ats.strip():
            st.warning("⚠️ Please paste a job description.")
        else:
            with st.spinner("🔍 Analyzing ATS compatibility..."):
                st.session_state["ats_result"] = score_ats(st.session_state["resume_text"], jd_ats)
    if st.session_state["ats_result"]:
        raw = st.session_state["ats_result"]
        if "⚠️ **AI quota exceeded**" in raw or "❌" in raw:
            st.warning(raw)
        else:
            try:
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                data        = json.loads(match.group()) if match else {}
                score       = data.get("score", "N/A")
                matched     = data.get("matched_keywords", [])
                missing     = data.get("missing_keywords", [])
                suggestions = data.get("suggestions", [])
                try:
                    sc = int(score)
                    if   sc >= 80: score_color="#16a34a"; grade="Excellent"
                    elif sc >= 65: score_color="#2563eb"; grade="Good"
                    elif sc >= 50: score_color="#d97706"; grade="Fair"
                    else:          score_color="#dc2626"; grade="Needs Work"
                except Exception:
                    score_color="#3b82f6"; grade=""
                st.markdown(
                    f"<div style='text-align:center;margin:1.5rem 0;'>"
                    f"<div style='display:inline-flex;flex-direction:column;align-items:center;"
                    f"background:linear-gradient(135deg,#eff6ff,#dbeafe);"
                    f"border:4px solid {score_color};border-radius:50%;width:170px;height:170px;"
                    f"justify-content:center;box-shadow:0 8px 30px {score_color}33;'>"
                    f"<div style='font-size:3.5rem;font-weight:900;color:{score_color};line-height:1;'>{score}</div>"
                    f"<div style='font-size:1rem;color:#64748b;font-weight:600;'>/100</div>"
                    f"</div>"
                    f"<div style='color:{score_color};font-size:1.2rem;font-weight:700;margin-top:0.8rem;'>{grade}</div>"
                    f"<div style='color:#64748b;font-size:0.9rem;'>ATS Compatibility Score</div>"
                    f"</div>", unsafe_allow_html=True)
                try:
                    st.progress(int(score) / 100)
                except Exception:
                    pass
                kc1, kc2 = st.columns(2)
                with kc1:
                    st.markdown(
                        f"<div class='card'><strong style='color:#16a34a;'>✅ Matched ({len(matched)})</strong><br><br>" +
                        "".join(f"<span class='tag-green'>{kw.strip()}</span>" for kw in (matched if isinstance(matched, list) else str(matched).split(","))) +
                        "</div>", unsafe_allow_html=True)
                with kc2:
                    st.markdown(
                        f"<div class='card'><strong style='color:#dc2626;'>📌 Missing ({len(missing)})</strong><br><br>" +
                        "".join(f"<span class='tag-red'>{kw.strip()}</span>" for kw in (missing if isinstance(missing, list) else str(missing).split(","))) +
                        "</div>", unsafe_allow_html=True)
                st.markdown("<strong style='color:#1e293b;'>💡 AI Improvement Suggestions</strong>", unsafe_allow_html=True)
                for i, sg in enumerate((suggestions if isinstance(suggestions, list) else [suggestions]), 1):
                    st.markdown(f"<div class='suggest-card'><strong style='color:#1d4ed8;'>#{i}</strong> {sg}</div>", unsafe_allow_html=True)
            except Exception:
                safe = raw.replace("<","&lt;").replace(">","&gt;")
                st.markdown(f'<div class="resume-preview">{safe}</div>', unsafe_allow_html=True)


# ════════════════════════════ TAB 3 – COVER LETTER ═══════════════════════════
with tab3:
    st.markdown('<div class="section-label">💌 AI Cover Letter Generator</div>', unsafe_allow_html=True)
    st.markdown("<div class='card'><p style='color:#374151;margin:0;'>Generate a tailored, persuasive cover letter matching the job description and highlighting your strengths.</p></div>", unsafe_allow_html=True)
    jd_cl = st.text_area("Paste Job Description", placeholder="We are seeking a talented marketing manager with 3+ years experience...", height=220, key="jd_cl")
    if st.button("✍️ Generate Cover Letter", key="cl_btn", use_container_width=True):
        if not st.session_state["form_data"]:
            st.warning("⚠️ Fill in your details and generate your resume first.")
        elif not jd_cl.strip():
            st.warning("⚠️ Please paste a job description.")
        else:
            with st.spinner("✍️ Writing your personalised cover letter..."):
                result = generate_cover(st.session_state["form_data"], jd_cl)
            if "⚠️ **AI quota exceeded**" in result or "❌" in result:
                st.warning(result)
            else:
                st.session_state["cover_letter"] = result
    if st.session_state["cover_letter"]:
        st.markdown('<div class="section-label" style="margin-top:1rem;">📄 Your Cover Letter</div>', unsafe_allow_html=True)
        safe_cl = st.session_state["cover_letter"].replace("<","&lt;").replace(">","&gt;")
        st.markdown(f'<div class="resume-preview">{safe_cl}</div>', unsafe_allow_html=True)
        fname = st.session_state["form_data"].get("name","").replace(" ","_")
        cldl1, cldl2 = st.columns(2)
        with cldl1:
            st.download_button("📥 Download Cover Letter (.txt)", st.session_state["cover_letter"].encode("utf-8"),
                               file_name=f"cover_letter_{fname}.txt", mime="text/plain", key="dl_cl")
        with cldl2:
            try:
                cl_pdf = build_pdf(st.session_state["cover_letter"], st.session_state["form_data"].get("name",""))
                st.download_button("📄 Download Cover Letter (.pdf)", cl_pdf,
                                   file_name=f"cover_letter_{fname}.pdf", mime="application/pdf", key="dl_cl_pdf")
            except Exception as e:
                st.error(f"PDF error: {e}")


# ════════════════════════════ TAB 4 – SKILLS GAP ═════════════════════════════
with tab4:
    st.markdown('<div class="section-label">🎯 Skills Gap Analyzer</div>', unsafe_allow_html=True)
    st.markdown("<div class='card'><p style='color:#374151;margin:0;'>Find out exactly what skills you need to develop to land your dream role. AI will create a personalized learning roadmap.</p></div>", unsafe_allow_html=True)
    jd_gap = st.text_area("Paste Target Job Description", placeholder="We need a Data Scientist with TensorFlow, PyTorch, MLOps...", height=200, key="jd_gap")
    if st.button("🎯 Analyze My Skills Gap", key="gap_btn", use_container_width=True):
        if not st.session_state["form_data"]:
            st.warning("⚠️ Fill in your details in the Build Resume tab first.")
        elif not jd_gap.strip():
            st.warning("⚠️ Please paste a job description.")
        else:
            with st.spinner("🎯 Analyzing your skills gap..."):
                st.session_state["skills_gap"] = analyze_skills_gap(st.session_state["form_data"], jd_gap)
    if st.session_state["skills_gap"]:
        raw = st.session_state["skills_gap"]
        if "⚠️" in raw or "❌" in raw:
            st.warning(raw)
        else:
            try:
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                data = json.loads(match.group()) if match else {}
                existing  = data.get("existing_skills", [])
                missing_s = data.get("missing_skills", [])
                quick_w   = data.get("quick_wins", [])
                resources = data.get("learning_resources", [])
                timeline  = data.get("timeline_weeks", "?")
                fit       = data.get("overall_fit", "N/A")
                fit_color = {"Excellent":"#16a34a","Good":"#2563eb","Fair":"#d97706","Needs Work":"#dc2626"}.get(fit,"#3b82f6")
                st.markdown(
                    f"<div style='text-align:center;margin:1rem 0 1.5rem;'>"
                    f"<div style='background:linear-gradient(135deg,#eff6ff,#dbeafe);"
                    f"border:3px solid {fit_color};border-radius:20px;padding:1.5rem 2rem;"
                    f"display:inline-block;box-shadow:0 6px 25px {fit_color}22;'>"
                    f"<div style='font-size:0.8rem;color:#64748b;font-weight:600;text-transform:uppercase;letter-spacing:0.1em;'>Overall Fit</div>"
                    f"<div style='font-size:2.5rem;font-weight:900;color:{fit_color};margin:0.3rem 0;'>{fit}</div>"
                    f"<div style='color:#64748b;font-size:0.85rem;'>~{timeline} weeks to close gap</div>"
                    f"</div></div>", unsafe_allow_html=True)
                gc1, gc2 = st.columns(2)
                with gc1:
                    st.markdown(
                        f"<div class='card'><strong style='color:#16a34a;'>✅ Skills You Have ({len(existing)})</strong><br><br>" +
                        "".join(f"<span class='tag-green'>{s.strip()}</span>" for s in (existing if isinstance(existing, list) else str(existing).split(","))) +
                        "</div>", unsafe_allow_html=True)
                with gc2:
                    st.markdown(
                        f"<div class='card'><strong style='color:#dc2626;'>📚 Skills to Learn ({len(missing_s)})</strong><br><br>" +
                        "".join(f"<span class='tag-red'>{s.strip()}</span>" for s in (missing_s if isinstance(missing_s, list) else str(missing_s).split(","))) +
                        "</div>", unsafe_allow_html=True)
                if quick_w:
                    st.markdown("<strong style='color:#1e293b;'>⚡ Quick Wins</strong>", unsafe_allow_html=True)
                    for i, tip in enumerate(quick_w, 1):
                        st.markdown(f"<div class='suggest-card'><strong style='color:#d97706;'>⚡ {i}.</strong> {tip}</div>", unsafe_allow_html=True)
                if resources:
                    st.markdown("<strong style='color:#1e293b;'>📚 Recommended Learning Resources</strong>", unsafe_allow_html=True)
                    for i, res in enumerate(resources, 1):
                        st.markdown(f"<div class='suggest-card'><strong style='color:#7c3aed;'>📖 {i}.</strong> {res}</div>", unsafe_allow_html=True)
            except Exception:
                safe = raw.replace("<","&lt;").replace(">","&gt;")
                st.markdown(f'<div class="resume-preview">{safe}</div>', unsafe_allow_html=True)


# ════════════════════════════ TAB 5 – LINKEDIN ═══════════════════════════════
with tab5:
    st.markdown('<div class="section-label">💼 LinkedIn Profile Optimizer</div>', unsafe_allow_html=True)
    st.markdown("<div class='card'><p style='color:#374151;margin:0;'>Get AI-crafted LinkedIn headline, About section, and featured skills to make your profile stand out to recruiters.</p></div>", unsafe_allow_html=True)
    if st.button("💼 Optimize My LinkedIn Profile", key="li_btn", use_container_width=True):
        if not st.session_state["form_data"]:
            st.warning("⚠️ Fill in your details in the Build Resume tab first.")
        else:
            with st.spinner("💼 Crafting your LinkedIn content..."):
                st.session_state["linkedin_data"] = optimize_linkedin(st.session_state["form_data"])
    if st.session_state["linkedin_data"]:
        raw = st.session_state["linkedin_data"]
        if "⚠️" in raw or "❌" in raw:
            st.warning(raw)
        else:
            try:
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                data = json.loads(match.group()) if match else {}
                headline  = data.get("headline", "")
                about     = data.get("about", "")
                skills_li = data.get("featured_skills", [])
                standout  = data.get("standout_summary", "")
                if headline:
                    st.markdown(
                        f"<div class='card'><div style='color:#1d4ed8;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:0.5rem;'>💡 LinkedIn Headline</div>"
                        f"<div style='font-size:1.05rem;font-weight:700;color:#1e293b;'>{headline}</div></div>", unsafe_allow_html=True)
                if about:
                    st.markdown(
                        f"<div class='card'><div style='color:#1d4ed8;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:0.7rem;'>📝 About Section</div>"
                        f"<div style='color:#374151;font-size:0.9rem;line-height:1.8;white-space:pre-wrap;'>{about}</div></div>", unsafe_allow_html=True)
                if skills_li:
                    st.markdown(
                        "<div class='card'><div style='color:#1d4ed8;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:0.7rem;'>⭐ Featured Skills</div>" +
                        "".join(f"<span class='tag-purple'>{s.strip()}</span>" for s in (skills_li if isinstance(skills_li, list) else str(skills_li).split(","))) +
                        "</div>", unsafe_allow_html=True)
                if standout:
                    st.markdown(f"<div class='suggest-card'><strong style='color:#1d4ed8;'>✨ Why you stand out:</strong> {standout}</div>", unsafe_allow_html=True)
                if headline:
                    skills_str = ", ".join(skills_li if isinstance(skills_li, list) else [str(skills_li)])
                    st.download_button("📋 Download LinkedIn Content",
                        f"LINKEDIN HEADLINE:\n{headline}\n\nABOUT:\n{about}\n\nFEATURED SKILLS:\n{skills_str}",
                        file_name="linkedin_content.txt", mime="text/plain", key="dl_li")
            except Exception:
                safe = raw.replace("<","&lt;").replace(">","&gt;")
                st.markdown(f'<div class="resume-preview">{safe}</div>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown('<div class="section-label">🎤 Interview Prep Coach</div>', unsafe_allow_html=True)
    st.markdown("<div class='card'><p style='color:#374151;margin:0;'>Get AI-generated behavioral, technical, and situational interview questions tailored to you and the role.</p></div>", unsafe_allow_html=True)
    jd_iq = st.text_area("Paste Job Description for Interview Prep", placeholder="We need a Product Manager with agile, data analysis experience...", height=160, key="jd_iq")
    if st.button("🎤 Generate Interview Questions", key="iq_btn", use_container_width=True):
        if not st.session_state["form_data"]:
            st.warning("⚠️ Fill in your details in the Build Resume tab first.")
        elif not jd_iq.strip():
            st.warning("⚠️ Please paste a job description.")
        else:
            with st.spinner("🎤 Generating personalised interview questions..."):
                st.session_state["interview_qs"] = generate_interview_questions(st.session_state["form_data"], jd_iq)
    if st.session_state["interview_qs"]:
        raw = st.session_state["interview_qs"]
        if "⚠️" in raw or "❌" in raw:
            st.warning(raw)
        else:
            try:
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                data = json.loads(match.group()) if match else {}
                behavioral  = data.get("behavioral", [])
                technical   = data.get("technical", [])
                situational = data.get("situational", [])
                to_ask      = data.get("questions_to_ask_employer", [])
                iq1, iq2 = st.columns(2)
                with iq1:
                    if behavioral:
                        st.markdown(
                            "<div class='card'><strong style='color:#1d4ed8;'>🧠 Behavioral Questions</strong><br><br>" +
                            "".join(f"<div class='suggest-card' style='border-color:#1d4ed8;'><strong style='color:#1d4ed8;'>Q.</strong> {q}</div>" for q in behavioral) +
                            "</div>", unsafe_allow_html=True)
                with iq2:
                    if technical:
                        st.markdown(
                            "<div class='card'><strong style='color:#7c3aed;'>⚙️ Technical Questions</strong><br><br>" +
                            "".join(f"<div class='suggest-card' style='border-color:#7c3aed;'><strong style='color:#7c3aed;'>Q.</strong> {q}</div>" for q in technical) +
                            "</div>", unsafe_allow_html=True)
                if situational:
                    st.markdown(
                        "<div class='card'><strong style='color:#d97706;'>💼 Situational Questions</strong><br><br>" +
                        "".join(f"<div class='suggest-card' style='border-color:#d97706;'><strong style='color:#d97706;'>Q.</strong> {q}</div>" for q in situational) +
                        "</div>", unsafe_allow_html=True)
                if to_ask:
                    st.markdown(
                        "<div class='card'><strong style='color:#16a34a;'>🙋 Questions YOU Should Ask</strong><br><br>" +
                        "".join(f"<div class='suggest-card' style='border-color:#16a34a;'><strong style='color:#16a34a;'>→</strong> {q}</div>" for q in to_ask) +
                        "</div>", unsafe_allow_html=True)
            except Exception:
                safe = raw.replace("<","&lt;").replace(">","&gt;")
                st.markdown(f'<div class="resume-preview">{safe}</div>', unsafe_allow_html=True)


# ════════════════════════════ TAB 6 – DOWNLOAD ════════════════════════════════
with tab6:
    st.markdown('<div class="section-label">📥 Download Your Resume</div>', unsafe_allow_html=True)
    if not st.session_state["resume_text"]:
        st.markdown(
            "<div class='card' style='text-align:center;padding:3rem;'>"
            "<div style='font-size:4rem;margin-bottom:1rem;'>📄</div>"
            "<h3 style='color:#1e293b;'>No resume yet</h3>"
            "<p style='color:#64748b;'>Go to the Build Resume tab and generate your resume first.</p>"
            "</div>", unsafe_allow_html=True)
    else:
        st.success("✅ Your resume is ready to download!")
        name_file = st.session_state["form_data"].get("name","Resume").replace(" ","_")
        dc1, dc2, dc3 = st.columns(3)
        with dc1:
            st.markdown("<div class='metric-tile'><div style='font-size:2.5rem;'>📄</div><h3 style='font-size:1.3rem;'>PDF</h3><p>Professionally formatted</p></div>", unsafe_allow_html=True)
            st.write("")
            try:
                pdf_bytes = build_pdf(st.session_state["resume_text"], st.session_state["form_data"].get("name",""))
                st.download_button("📄 Download PDF Resume", pdf_bytes, file_name=f"{name_file}_Resume.pdf", mime="application/pdf", key="dl_pdf", use_container_width=True)
            except Exception as e:
                st.error(f"PDF error: {e}")
        with dc2:
            st.markdown("<div class='metric-tile'><div style='font-size:2.5rem;'>📝</div><h3 style='font-size:1.3rem;'>TXT</h3><p>Plain text for copy-paste</p></div>", unsafe_allow_html=True)
            st.write("")
            st.download_button("📝 Download Text Resume", st.session_state["resume_text"].encode("utf-8"), file_name=f"{name_file}_Resume.txt", mime="text/plain", key="dl_txt", use_container_width=True)
        with dc3:
            st.markdown("<div class='metric-tile'><div style='font-size:2.5rem;'>💌</div><h3 style='font-size:1.3rem;'>Cover</h3><p>Download cover letter</p></div>", unsafe_allow_html=True)
            st.write("")
            if st.session_state["cover_letter"]:
                fname = st.session_state["form_data"].get("name","").replace(" ","_")
                st.download_button("💌 Download Cover Letter", st.session_state["cover_letter"].encode("utf-8"), file_name=f"cover_letter_{fname}.txt", mime="text/plain", key="dl_cl_tab")
            else:
                st.markdown("<p style='color:#94a3b8;font-size:0.82rem;text-align:center;margin-top:0.5rem;'>Generate a cover letter first</p>", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown('<div class="section-label">📋 Full Resume Preview</div>', unsafe_allow_html=True)
        _prev = st.session_state["resume_text"].replace("<","&lt;").replace(">","&gt;")
        st.markdown(f'<div class="resume-preview">{_prev}</div>', unsafe_allow_html=True)
        st.markdown("---")
        st.markdown('<div class="section-label">📊 Resume Statistics</div>', unsafe_allow_html=True)
        rt = st.session_state["resume_text"]
        _st1, _st2, _st3 = st.columns(3)
        for _col, _val, _lbl in zip([_st1,_st2,_st3],[len(rt.split()),len(rt),len([p for p in rt.split("\n\n") if p.strip()])],["Words","Characters","Sections"]):
            with _col:
                st.markdown(f"<div class='metric-tile'><h3 style='font-size:1.8rem;'>{_val}</h3><p>{_lbl}</p></div>", unsafe_allow_html=True)
