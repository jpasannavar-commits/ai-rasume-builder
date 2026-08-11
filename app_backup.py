import streamlit as st
import os
import json
import re
import time
from dotenv import load_dotenv
import google.generativeai as genai
from fpdf import FPDF

load_dotenv()
_k = os.getenv("GOOGLE_API_KEY")
if _k:
    genai.configure(api_key=_k)

st.set_page_config(
    page_title="AI Resume Builder",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ─── Deep Ocean background ─── */
.stApp {
    background: linear-gradient(135deg,
        #020c18 0%,
        #041a2e 30%,
        #062a4a 60%,
        #031525 100%);
    min-height: 100vh;
}

header[data-testid="stHeader"] { display: none; }

/* ─── Sidebar ─── */
[data-testid="stSidebar"] {
    background: rgba(6, 100, 180, 0.07) !important;
    backdrop-filter: blur(24px);
    border-right: 1px solid rgba(56, 189, 248, 0.15);
}
[data-testid="stSidebar"] * { color: #e0f2fe !important; }

/* ─── Hero ─── */
.hero {
    background: linear-gradient(120deg,
        rgba(3, 105, 161, 0.30),
        rgba(14, 165, 233, 0.18),
        rgba(56, 189, 248, 0.10));
    border: 1px solid rgba(56, 189, 248, 0.38);
    border-radius: 24px;
    padding: 3rem 2rem;
    text-align: center;
    margin-bottom: 2rem;
    backdrop-filter: blur(16px);
    box-shadow: 0 0 80px rgba(14,165,233,0.15), inset 0 1px 0 rgba(255,255,255,0.05);
}
.hero h1 {
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(90deg, #bae6fd, #38bdf8, #0ea5e9, #0284c7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 0.5rem 0;
}
.hero p { color: #bae6fd; font-size: 1.1rem; margin: 0; opacity: 0.88; }

/* ─── Section labels ─── */
.section-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: #38bdf8;
    text-transform: uppercase;
    margin-bottom: 0.65rem;
}

/* ─── Inputs ─── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: rgba(14,165,233,0.07) !important;
    border: 1px solid rgba(56,189,248,0.25) !important;
    border-radius: 10px !important;
    color: #e0f2fe !important;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #0ea5e9 !important;
    box-shadow: 0 0 0 3px rgba(14,165,233,0.20) !important;
}
.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {
    color: rgba(186,230,253,0.35) !important;
}
label { color: #bae6fd !important; font-size: 0.85rem !important; }

/* ─── Selectbox ─── */
.stSelectbox > div > div {
    background: rgba(14,165,233,0.07) !important;
    border: 1px solid rgba(56,189,248,0.25) !important;
    border-radius: 10px !important;
    color: #e0f2fe !important;
}

/* ─── Primary buttons ─── */
.stButton > button {
    background: linear-gradient(135deg, #0369a1, #0ea5e9, #38bdf8) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    box-shadow: 0 4px 22px rgba(14,165,233,0.45) !important;
    transition: all 0.25s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 35px rgba(14,165,233,0.65) !important;
    background: linear-gradient(135deg, #075985, #0369a1, #0ea5e9) !important;
}

/* ─── Download buttons ─── */
.stDownloadButton > button {
    background: linear-gradient(135deg, #0c4a6e, #075985, #0369a1) !important;
    color: #e0f2fe !important;
    border: 1px solid rgba(56,189,248,0.30) !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 22px rgba(3,105,161,0.40) !important;
    transition: all 0.25s !important;
}
.stDownloadButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 32px rgba(3,105,161,0.60) !important;
}

/* ─── Preview card ─── */
.resume-preview {
    background: rgba(14,165,233,0.06);
    border: 1px solid rgba(56,189,248,0.18);
    border-radius: 18px;
    padding: 2rem;
    color: #e0f2fe;
    line-height: 1.8;
    white-space: pre-wrap;
    font-size: 0.9rem;
    max-height: 600px;
    overflow-y: auto;
}

/* ─── Metric tiles ─── */
.metric-tile {
    background: rgba(14,165,233,0.10);
    border: 1px solid rgba(56,189,248,0.28);
    border-radius: 16px;
    padding: 1.2rem;
    text-align: center;
}
.metric-tile h3 { color: #38bdf8; font-size: 1.8rem; margin: 0; }
.metric-tile p  { color: #bae6fd; font-size: 0.82rem; margin: 0.3rem 0 0; }

/* ─── Tabs ─── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(14,165,233,0.07);
    border-radius: 14px;
    padding: 6px;
    border: 1px solid rgba(56,189,248,0.15);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px !important;
    color: #bae6fd !important;
    font-weight: 500 !important;
    border: none !important;
    background: transparent !important;
    transition: all 0.2s !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #0369a1, #0ea5e9) !important;
    color: #fff !important;
    box-shadow: 0 2px 14px rgba(14,165,233,0.45) !important;
}

/* ─── Quota warning banner ─── */
.quota-warn {
    background: rgba(251,191,36,0.12);
    border: 1px solid rgba(251,191,36,0.35);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    color: #fde68a;
    font-size: 0.88rem;
    margin: 0.8rem 0;
}

/* ─── Suggestion cards ─── */
.suggest-card {
    background: rgba(14,165,233,0.09);
    border-left: 3px solid #0ea5e9;
    padding: 0.7rem 1rem;
    border-radius: 0 10px 10px 0;
    margin: 0.4rem 0;
    color: #e0f2fe;
    font-size: 0.88rem;
}

/* ─── Tags ─── */
.tag-green {
    background: rgba(16,185,129,0.14);
    color: #6ee7b7;
    padding: 3px 12px;
    border-radius: 20px;
    margin: 2px;
    display: inline-block;
    font-size: 0.8rem;
    border: 1px solid rgba(16,185,129,0.25);
}
.tag-blue {
    background: rgba(56,189,248,0.12);
    color: #7dd3fc;
    padding: 3px 12px;
    border-radius: 20px;
    margin: 2px;
    display: inline-block;
    font-size: 0.8rem;
    border: 1px solid rgba(56,189,248,0.25);
}

hr { border-color: rgba(56,189,248,0.18) !important; }
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb {
    background: linear-gradient(#0ea5e9, #0369a1);
    border-radius: 3px;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ─── AI helpers with 429 retry + model fallback ───────────────────────────────

# Model priority list — tries each in order until one succeeds
_MODELS = [
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-1.5-flash-8b",
]

def _ai(prompt: str, retries: int = 3) -> str:
    """
    Call Gemini with automatic retry on 429 and model fallback.
    Returns the response text, or a user-friendly error string.
    """
    key = os.getenv("GOOGLE_API_KEY")
    if not key:
        return "⚠️  No Google API key. Add GOOGLE_API_KEY to .env or enter it in the sidebar."

    genai.configure(api_key=key)

    last_error = ""
    for model_name in _MODELS:
        for attempt in range(retries):
            try:
                model = genai.GenerativeModel(model_name)
                resp = model.generate_content(prompt)
                return resp.text  # success
            except Exception as e:
                err_str = str(e)
                last_error = err_str

                # 429 quota exceeded — wait then retry / try next model
                if "429" in err_str or "quota" in err_str.lower() or "RESOURCE_EXHAUSTED" in err_str:
                    # Extract suggested retry delay if present
                    wait = 15 * (attempt + 1)
                    retry_match = re.search(r"retry after (\d+)s", err_str, re.IGNORECASE)
                    if not retry_match:
                        retry_match = re.search(r'"seconds": (\d+)', err_str)
                    if retry_match:
                        wait = int(retry_match.group(1)) + 2

                    if attempt < retries - 1:
                        # still have retries on this model
                        st.toast(
                            f"⏳ Rate limit hit on {model_name}. Retrying in {wait}s... "
                            f"(attempt {attempt+2}/{retries})",
                            icon="⏳")
                        time.sleep(wait)
                        continue
                    else:
                        # exhausted retries on this model, try next
                        st.toast(f"⏭ Switching from {model_name} to next model...", icon="🔄")
                        break
                else:
                    # Non-quota error — return immediately
                    return f"❌ AI Error: {err_str}"

    # All models exhausted
    if "429" in last_error or "quota" in last_error.lower():
        return (
            "⚠️ **AI quota exceeded** across all available models.\n\n"
            "**Solutions:**\n"
            "- Wait a few minutes and try again (free tier has per-minute limits)\n"
            "- Check your quota at https://ai.dev/rate-limit\n"
            "- Upgrade to a paid Gemini API plan for higher limits\n"
            "- Your resume form data is saved below — you can download a PDF without AI."
        )
    return f"❌ Error: {last_error}"


def generate_resume(fd: dict) -> str:
    return _ai(
        "You are an expert resume writer. Create a professional, ATS-optimised resume "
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
    if fd.get("additional"):
        lines += ["ADDITIONAL", "-"*40, fd.get("additional",""), ""]
    return "\n".join(lines)


def build_pdf(text: str, name: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_margins(18, 18, 18)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(3, 105, 161)
    pdf.cell(0, 12, name or "Resume", ln=True, align="C")
    pdf.set_draw_color(14, 165, 233)
    pdf.set_line_width(0.8)
    pdf.line(18, pdf.get_y(), 192, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(5, 20, 40)
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            pdf.ln(3)
            continue
        if s.isupper() or (s.endswith(":") and len(s) < 45):
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(3, 105, 161)
            pdf.cell(0, 7, s, ln=True)
            pdf.set_draw_color(56, 189, 248)
            pdf.set_line_width(0.3)
            pdf.line(18, pdf.get_y(), 192, pdf.get_y())
            pdf.ln(1)
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(5, 20, 40)
        elif s.startswith(("*", "-", "•")):
            pdf.set_x(22)
            pdf.multi_cell(0, 6, "• " + s.lstrip("*-• "))
        else:
            pdf.multi_cell(0, 6, s)
    return bytes(pdf.output())


# ─── Session state ────────────────────────────────────────────────────────────
for _key, _val in {
    "resume_text": "",
    "cover_letter": "",
    "ats_result": "",
    "form_data": {},
}.items():
    if _key not in st.session_state:
        st.session_state[_key] = _val


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<div style='text-align:center;padding:1rem 0;'>"
        "<span style='font-size:2.8rem;'>🌊</span>"
        "<h2 style='color:#38bdf8;margin:0.3rem 0;font-weight:800;'>AI Resume Builder</h2>"
        "<p style='color:#0369a1;font-size:0.8rem;'>Powered by Google Gemini</p>"
        "</div>", unsafe_allow_html=True)
    st.divider()

    st.markdown('<div class="section-label">🔑 API Configuration</div>', unsafe_allow_html=True)
    user_key = st.text_input("Google API Key (override .env)",
                              type="password", placeholder="AIza...", key="api_key_input")
    if user_key:
        os.environ["GOOGLE_API_KEY"] = user_key
    has_key = bool(os.getenv("GOOGLE_API_KEY"))
    st.caption("✅ API Key loaded" if has_key else "⚠️  No API Key – AI disabled")

    st.divider()
    st.markdown(
        "<div class='section-label'>⚙️ AI Model Priority</div>"
        "<ul style='color:#bae6fd;font-size:0.8rem;padding-left:1.2rem;line-height:1.8;'>"
        "<li>gemini-2.0-flash</li>"
        "<li>gemini-1.5-flash (fallback)</li>"
        "<li>gemini-1.5-flash-8b (fallback)</li>"
        "</ul>"
        "<p style='color:#64748b;font-size:0.75rem;margin-top:0.3rem;'>"
        "Auto-retries on 429 quota errors</p>", unsafe_allow_html=True)

    st.divider()
    st.markdown(
        "<div class='section-label'>📖 How it works</div>"
        "<ol style='color:#bae6fd;font-size:0.82rem;padding-left:1.2rem;line-height:2;'>"
        "<li>Fill in your details</li>"
        "<li>Click <b style='color:#38bdf8'>Generate Resume</b></li>"
        "<li>Score against a job post</li>"
        "<li>Download as PDF or TXT</li>"
        "</ol>", unsafe_allow_html=True)
    st.divider()
    st.markdown(
        "<p style='color:#0c4a6e;font-size:0.75rem;text-align:center;'>"
        "Made with 🌊 using Streamlit + Gemini</p>", unsafe_allow_html=True)


# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown(
    "<div class='hero'>"
    "<h1>🌊 AI Resume Builder</h1>"
    "<p>Craft a professional, ATS-optimised resume in seconds — powered by Google Gemini</p>"
    "</div>", unsafe_allow_html=True)


# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📝 Build Resume",
    "📊 ATS Scorer",
    "💌 Cover Letter",
    "📥 Download",
])


# ════════════════════════════ TAB 1 – BUILD ══════════════════════════════════
with tab1:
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
            industry = st.selectbox("Industry", [
                "Technology","Finance","Healthcare","Marketing",
                "Education","Engineering","Design","Sales","Operations","Other",
            ], key="industry")

        st.markdown('<div class="section-label" style="margin-top:1rem;">📝 Summary</div>', unsafe_allow_html=True)
        summary = st.text_area("Brief summary (AI will polish it)",
            placeholder="Experienced engineer with 5+ years building scalable web apps...",
            height=90, key="summary")

        st.markdown('<div class="section-label" style="margin-top:1rem;">💼 Work Experience</div>', unsafe_allow_html=True)
        experience = st.text_area("Work history",
            placeholder="Software Engineer - Acme Corp (2021-Present)\n- Built REST APIs serving 1M+ daily requests",
            height=160, key="experience")

        st.markdown('<div class="section-label" style="margin-top:1rem;">🎓 Education</div>', unsafe_allow_html=True)
        education = st.text_area("Education",
            placeholder="B.S. Computer Science - MIT (2019)\nGPA: 3.8 | Dean's List",
            height=80, key="education")

    with col_right:
        st.markdown('<div class="section-label">🛠️ Skills</div>', unsafe_allow_html=True)
        skills = st.text_area("Skills",
            placeholder="Python, JavaScript, React, AWS, Docker, PostgreSQL...",
            height=80, key="skills")

        st.markdown('<div class="section-label" style="margin-top:1rem;">🏆 Certifications</div>', unsafe_allow_html=True)
        certifications = st.text_area("Certifications & Awards",
            placeholder="AWS Certified Solutions Architect (2023)",
            height=80, key="certifications")

        st.markdown('<div class="section-label" style="margin-top:1rem;">🚀 Projects</div>', unsafe_allow_html=True)
        projects = st.text_area("Projects",
            placeholder="AI Chatbot (2024)\n- Built LLM chatbot with 95% satisfaction rate",
            height=110, key="projects")

        st.markdown('<div class="section-label" style="margin-top:1rem;">➕ Additional</div>', unsafe_allow_html=True)
        additional = st.text_area("Languages, hobbies, volunteer work",
            placeholder="Fluent in Spanish and French",
            height=70, key="additional")

        st.write("")

        # ── AI Generate ──
        if st.button("🌊 Generate with AI", key="generate_ai_btn", use_container_width=True):
            if not name or not email:
                st.error("Please fill in at least your Name and Email.")
            else:
                fd = dict(name=name,email=email,phone=phone,location=location,
                          linkedin=linkedin,website=website,target_role=target_role,
                          industry=industry,summary=summary,experience=experience,
                          education=education,skills=skills,certifications=certifications,
                          projects=projects,additional=additional)
                st.session_state["form_data"] = fd
                with st.spinner("🌊 Generating with AI (auto-retries on quota limits)..."):
                    result = generate_resume(fd)
                if "⚠️ **AI quota exceeded**" in result:
                    st.warning(result)
                    st.info("💡 Using offline mode instead — your data is saved.")
                    st.session_state["resume_text"] = build_basic_resume(fd)
                else:
                    st.session_state["resume_text"] = result
                    st.success("✅ AI Resume generated! Check the Download tab.")

        # ── Offline Generate (no API needed) ──
        if st.button("📄 Generate Without AI (Instant)", key="generate_offline_btn", use_container_width=True):
            if not name or not email:
                st.error("Please fill in at least your Name and Email.")
            else:
                fd = dict(name=name,email=email,phone=phone,location=location,
                          linkedin=linkedin,website=website,target_role=target_role,
                          industry=industry,summary=summary,experience=experience,
                          education=education,skills=skills,certifications=certifications,
                          projects=projects,additional=additional)
                st.session_state["form_data"] = fd
                st.session_state["resume_text"] = build_basic_resume(fd)
                st.success("✅ Resume built instantly! Check the Download tab.")

        if st.session_state["resume_text"]:
            st.markdown('<div class="section-label" style="margin-top:1rem;">👁️ Preview</div>',
                        unsafe_allow_html=True)
            st.markdown(
                f'<div class="resume-preview">{st.session_state["resume_text"]}</div>',
                unsafe_allow_html=True)


# ════════════════════════════ TAB 2 – ATS ════════════════════════════════════
with tab2:
    st.markdown('<div class="section-label">📊 ATS Compatibility Scorer</div>', unsafe_allow_html=True)
    st.markdown("<p style='color:#bae6fd;'>Paste a job description to score your resume and get tips.</p>",
                unsafe_allow_html=True)
    jd_ats = st.text_area("Paste the Job Description",
        placeholder="We are looking for a Senior Software Engineer with 5+ years of Python...",
        height=200, key="jd_ats")

    if st.button("🔍 Score My Resume", key="score_btn", use_container_width=True):
        if not st.session_state["resume_text"]:
            st.warning("Generate your resume in the Build Resume tab first.")
        elif not jd_ats.strip():
            st.warning("Please paste a job description.")
        else:
            with st.spinner("Analysing ATS compatibility..."):
                st.session_state["ats_result"] = score_ats(st.session_state["resume_text"], jd_ats)

    if st.session_state["ats_result"]:
        raw = st.session_state["ats_result"]
        if "⚠️ **AI quota exceeded**" in raw:
            st.warning(raw)
        else:
            try:
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                data = json.loads(match.group()) if match else {}
                score       = data.get("score", "N/A")
                matched     = data.get("matched_keywords", [])
                missing     = data.get("missing_keywords", [])
                suggestions = data.get("suggestions", [])

                try:
                    col = "#10b981" if int(score) >= 75 else "#f59e0b" if int(score) >= 50 else "#0ea5e9"
                except Exception:
                    col = "#38bdf8"

                st.markdown(
                    f"<div style='text-align:center;margin:2rem 0;'>"
                    f"<div style='font-size:5rem;font-weight:800;color:{col};"
                    f"text-shadow:0 0 40px {col}55;'>{score}"
                    f"<span style='font-size:1.5rem;color:#0c4a6e;'>/100</span></div>"
                    f"<div style='color:#bae6fd;margin-top:0.3rem;'>ATS Compatibility Score</div>"
                    f"</div>", unsafe_allow_html=True)

                kc1, kc2 = st.columns(2)
                with kc1:
                    st.markdown("**✅ Matched Keywords**")
                    for kw in (matched if isinstance(matched, list) else str(matched).split(",")):
                        st.markdown(f"<span class='tag-green'>{kw.strip()}</span>", unsafe_allow_html=True)
                with kc2:
                    st.markdown("**📌 Missing Keywords**")
                    for kw in (missing if isinstance(missing, list) else str(missing).split(",")):
                        st.markdown(f"<span class='tag-blue'>{kw.strip()}</span>", unsafe_allow_html=True)

                st.markdown("**💡 Improvement Suggestions**")
                for i, s in enumerate(
                    (suggestions if isinstance(suggestions, list) else [suggestions]), 1
                ):
                    st.markdown(
                        f"<div class='suggest-card'><strong style='color:#38bdf8;'>{i}.</strong> {s}</div>",
                        unsafe_allow_html=True)
            except Exception:
                st.markdown(f'<div class="resume-preview">{raw}</div>', unsafe_allow_html=True)


# ════════════════════════════ TAB 3 – COVER LETTER ═══════════════════════════
with tab3:
    st.markdown('<div class="section-label">💌 AI Cover Letter Generator</div>', unsafe_allow_html=True)
    st.markdown("<p style='color:#bae6fd;'>Generate a tailored cover letter for any job posting.</p>",
                unsafe_allow_html=True)
    jd_cl = st.text_area("Paste Job Description",
        placeholder="We are seeking a talented marketing manager...",
        height=200, key="jd_cl")

    if st.button("✍️ Generate Cover Letter", key="cl_btn", use_container_width=True):
        if not st.session_state["form_data"]:
            st.warning("Fill in your details and generate your resume first.")
        elif not jd_cl.strip():
            st.warning("Please paste a job description.")
        else:
            with st.spinner("Writing your cover letter..."):
                result = generate_cover(st.session_state["form_data"], jd_cl)
            if "⚠️ **AI quota exceeded**" in result:
                st.warning(result)
            else:
                st.session_state["cover_letter"] = result

    if st.session_state["cover_letter"]:
        st.markdown('<div class="section-label" style="margin-top:1rem;">📄 Your Cover Letter</div>',
                    unsafe_allow_html=True)
        st.markdown(
            f'<div class="resume-preview">{st.session_state["cover_letter"]}</div>',
            unsafe_allow_html=True)
        fname = st.session_state["form_data"].get("name","").replace(" ","_")
        st.download_button(
            "📥 Download Cover Letter (.txt)",
            st.session_state["cover_letter"].encode("utf-8"),
            file_name=f"cover_letter_{fname}.txt",
            mime="text/plain", key="dl_cl")


# ════════════════════════════ TAB 4 – DOWNLOAD ═══════════════════════════════
with tab4:
    st.markdown('<div class="section-label">📥 Download Your Resume</div>', unsafe_allow_html=True)
    if not st.session_state["resume_text"]:
        st.info("ℹ️  Generate your resume in the Build Resume tab to enable downloads.")
    else:
        st.success("✅ Your resume is ready to download!")
        name_file = st.session_state["form_data"].get("name","Resume").replace(" ","_")
        dc1, dc2 = st.columns(2)
        with dc1:
            st.markdown(
                "<div class='metric-tile'><h3>📄 PDF</h3><p>Professionally formatted PDF</p></div>",
                unsafe_allow_html=True)
            st.write("")
            try:
                pdf_bytes = build_pdf(
                    st.session_state["resume_text"],
                    st.session_state["form_data"].get("name",""))
                st.download_button(
                    "📄 Download PDF Resume", pdf_bytes,
                    file_name=f"{name_file}_Resume.pdf",
                    mime="application/pdf", key="dl_pdf", use_container_width=True)
            except Exception as e:
                st.error(f"PDF error: {e}")
        with dc2:
            st.markdown(
                "<div class='metric-tile'><h3>📝 TXT</h3><p>Plain text for copy-paste</p></div>",
                unsafe_allow_html=True)
            st.write("")
            st.download_button(
                "📝 Download Text Resume",
                st.session_state["resume_text"].encode("utf-8"),
                file_name=f"{name_file}_Resume.txt",
                mime="text/plain", key="dl_txt", use_container_width=True)
        st.markdown("---")
        st.markdown('<div class="section-label">📋 Full Resume Preview</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="resume-preview">{st.session_state["resume_text"]}</div>',
            unsafe_allow_html=True)
