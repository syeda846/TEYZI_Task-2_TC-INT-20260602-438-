# frontend/app.py — TalentShift AI Resume Screener

import streamlit as st
import sys, os
sys.path.append(".")

st.set_page_config(
    page_title="TalentShift — AI Resume Screener",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

from backend.parser import extract_text_from_pdf
from backend.extractor import extract_all
from backend.matcher import rank_candidates
from backend.llm import (
    generate_candidate_summary,
    generate_skill_gap_analysis,
    generate_interview_questions,
    generate_recommendation
)
from vector_store.chroma_db import (
    add_candidate,
    search_candidates,
    get_candidate_count,
    clear_all_candidates
)
import tempfile

# ── SESSION STATE
for key, val in {
    "ranked_candidates": [],
    "job_description": "",
    "processed": False,
    "active_page": "dashboard"
}.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ── CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body, .stApp {
    background-color: #0A0A0A !important;
    color: #E5E5E5 !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── HIDE STREAMLIT CHROME */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding: 2rem 3rem 3rem 3rem !important;
    max-width: 1100px !important;
}

/* ── SIDEBAR */
section[data-testid="stSidebar"] {
    background: #111111 !important;
    border-right: 1px solid #1E1E1E !important;
    width: 220px !important;
    min-width: 220px !important;
}
section[data-testid="stSidebar"] > div {
    padding: 0 !important;
}

/* ── SIDEBAR RADIO (navigation) */
div[data-testid="stSidebar"] .stRadio > label {
    display: none !important;
}
div[data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
    display: flex !important;
    flex-direction: column !important;
    gap: 2px !important;
    padding: 8px 12px !important;
}
div[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"] {
    background: transparent !important;
    border-radius: 8px !important;
    padding: 10px 14px 10px 14px !important;
    cursor: pointer !important;
    width: 100% !important;
    transition: background 0.15s !important;
    display: flex !important;
    align-items: center !important;
}
div[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"]:hover {
    background: #1A1A1A !important;
}
/* hide the radio circle dot — target every possible selector */
div[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"] > div:first-child,
div[data-testid="stSidebar"] .stRadio [role="radio"],
div[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] svg,
div[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] [data-testid="stMarkdownContainer"] + div,
div[data-testid="stSidebar"] input[type="radio"] {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
    overflow: hidden !important;
    position: absolute !important;
    opacity: 0 !important;
}
div[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"] span {
    font-size: 14px !important;
    font-weight: 500 !important;
    color: #666 !important;
    font-family: 'Inter', sans-serif !important;
    margin-left: 0 !important;
    padding-left: 0 !important;
}
div[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"]:has(input:checked) {
    background: rgba(249,115,22,0.12) !important;
    border-left: 3px solid #F97316 !important;
}
div[data-testid="stSidebar"] .stRadio label[data-baseweb="radio"]:has(input:checked) span {
    color: #F97316 !important;
    font-weight: 600 !important;
}

/* ── PAGE HEADER */
.page-eyebrow {
    font-size: 11px; font-weight: 600; letter-spacing: .14em;
    text-transform: uppercase; color: #F97316; margin-bottom: 8px;
}
.page-title {
    font-size: 32px; font-weight: 800; color: #fff;
    line-height: 1.1; margin-bottom: 8px;
}
.page-title span { color: #F97316; }
.page-sub { font-size: 14px; color: #555; margin-bottom: 32px; }

/* ── METRIC CARDS */
.metrics-row {
    display: grid; grid-template-columns: repeat(4,1fr);
    gap: 14px; margin-bottom: 28px;
}
.metric-card {
    background: #111; border: 1px solid #1E1E1E;
    border-radius: 12px; padding: 20px;
}
.metric-value { font-size: 26px; font-weight: 800; line-height: 1; margin-bottom: 4px; }
.metric-value.orange { color: #F97316; }
.metric-value.green  { color: #22C55E; }
.metric-value.blue   { color: #3B82F6; }
.metric-value.purple { color: #A855F7; }
.metric-label { font-size: 12px; color: #555; font-weight: 500; }

/* ── SECTION CARD */
.section-card {
    background: #111; border: 1px solid #1E1E1E;
    border-radius: 12px; padding: 22px; margin-bottom: 18px;
}
.section-title { font-size: 14px; font-weight: 600; color: #fff; margin-bottom: 16px; }

/* ── CANDIDATE ROWS */
.candidate-row {
    display: flex; align-items: center;
    padding: 12px 0; border-bottom: 1px solid #181818; gap: 12px;
}
.candidate-row:last-child { border-bottom: none; }
.rank-badge {
    width: 34px; height: 34px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 12px; font-weight: 700; flex-shrink: 0;
}
.rank-badge.gold   { background: rgba(249,115,22,.15); color: #F97316; }
.rank-badge.silver { background: rgba(156,163,175,.15); color: #9CA3AF; }
.rank-badge.bronze { background: rgba(180,120,60,.15);  color: #B47C3C; }
.rank-badge.other  { background: #1A1A1A; color: #555; }
.candidate-info { flex: 1; min-width: 0; }
.candidate-name  { font-size: 14px; font-weight: 600; color: #fff; margin-bottom: 2px; }
.candidate-email { font-size: 12px; color: #444; }

/* ── SCORE PILLS */
.score-pill { padding: 4px 11px; border-radius: 20px; font-size: 12px; font-weight: 700; flex-shrink: 0; }
.score-high { background: rgba(34,197,94,.12);  color: #22C55E; }
.score-mid  { background: rgba(249,115,22,.12); color: #F97316; }
.score-low  { background: rgba(239,68,68,.12);  color: #EF4444; }

/* ── FIT LABELS */
.fit-label {
    font-size: 10px; font-weight: 600; letter-spacing: .06em;
    text-transform: uppercase; padding: 3px 8px; border-radius: 4px; flex-shrink: 0;
}
.fit-strong { background: rgba(34,197,94,.1);  color: #22C55E; }
.fit-good   { background: rgba(249,115,22,.1); color: #F97316; }
.fit-partial{ background: rgba(234,179,8,.1);  color: #EAB308; }
.fit-weak   { background: rgba(239,68,68,.1);  color: #EF4444; }

/* ── SKILL TAGS */
.skill-match {
    display: inline-block; background: rgba(34,197,94,.08); color: #22C55E;
    border: 1px solid rgba(34,197,94,.18); padding: 2px 9px;
    border-radius: 20px; font-size: 11px; font-weight: 500; margin: 2px;
}
.skill-miss {
    display: inline-block; background: rgba(239,68,68,.08); color: #EF4444;
    border: 1px solid rgba(239,68,68,.18); padding: 2px 9px;
    border-radius: 20px; font-size: 11px; font-weight: 500; margin: 2px;
}
.skill-tag {
    display: inline-block; background: #1A1A1A; color: #666;
    border: 1px solid #242424; padding: 2px 9px;
    border-radius: 20px; font-size: 11px; font-weight: 500; margin: 2px;
}

/* ── AI BOX */
.ai-box {
    background: #0C160C; border: 1px solid #1A321A;
    border-radius: 10px; padding: 16px; margin: 10px 0;
    font-size: 14px; line-height: 1.75; color: #9DB89D;
}

/* ── STREAMLIT BUTTONS */
.stButton > button {
    background: #F97316 !important; color: white !important;
    border: none !important; border-radius: 8px !important;
    font-weight: 600 !important; font-size: 13px !important;
    padding: 9px 20px !important; font-family: 'Inter', sans-serif !important;
}
.stButton > button:hover { opacity: .85 !important; }

/* ghost button override */
.ghost-btn .stButton > button {
    background: #1A1A1A !important; color: #888 !important;
    border: 1px solid #2A2A2A !important;
}

/* ── INPUTS */
.stTextArea textarea, .stTextInput input {
    background: #0D0D0D !important; border: 1px solid #222 !important;
    border-radius: 8px !important; color: #E5E5E5 !important;
    font-family: 'Inter', sans-serif !important; font-size: 14px !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #F97316 !important; box-shadow: 0 0 0 1px #F97316 !important;
}

/* ── FILE UPLOADER */
[data-testid="stFileUploader"] {
    background: #0D0D0D !important; border: 2px dashed #222 !important;
    border-radius: 10px !important;
}

/* ── TABS */
.stTabs [data-baseweb="tab-list"] {
    background: #111 !important; border-radius: 8px !important;
    padding: 4px !important; border: 1px solid #1E1E1E !important; gap: 2px !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important; color: #555 !important;
    border-radius: 6px !important; font-weight: 500 !important; font-size: 13px !important;
}
.stTabs [aria-selected="true"] { background: #F97316 !important; color: white !important; }
.stTabs [data-baseweb="tab-panel"] { background: transparent !important; padding: 16px 0 !important; }

/* ── EXPANDER */
.streamlit-expanderHeader {
    background: #111 !important; border: 1px solid #1E1E1E !important;
    border-radius: 8px !important; color: #E5E5E5 !important; font-weight: 500 !important;
}
.streamlit-expanderContent {
    background: #0D0D0D !important; border: 1px solid #1E1E1E !important;
    border-top: none !important; border-radius: 0 0 8px 8px !important; padding: 18px !important;
}

/* ── METRICS */
[data-testid="metric-container"] {
    background: #111 !important; border: 1px solid #1E1E1E !important;
    border-radius: 10px !important; padding: 14px !important;
}
[data-testid="stMetricValue"] { color: #F97316 !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #555 !important; font-size: 12px !important; }

.stProgress > div > div { background: #F97316 !important; border-radius: 99px !important; }
hr { border-color: #1E1E1E !important; margin: 18px 0 !important; }
</style>
""", unsafe_allow_html=True)


# ── HELPERS
def save_uploaded_file(f):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(f.read())
        return tmp.name

def sc(s):
    return "score-high" if s >= 75 else "score-mid" if s >= 50 else "score-low"

def ft(s):
    if s >= 75: return "fit-strong", "STRONG FIT"
    if s >= 55: return "fit-good",   "GOOD FIT"
    if s >= 35: return "fit-partial","PARTIAL FIT"
    return "fit-weak", "WEAK FIT"

def rk(r):
    return "gold" if r==1 else "silver" if r==2 else "bronze" if r==3 else "other"


# ── SIDEBAR NAVIGATION
with st.sidebar:
    st.markdown("""
    <div style="padding:24px 16px 16px;border-bottom:1px solid #1E1E1E;margin-bottom:8px;">
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:32px;height:32px;background:#F97316;border-radius:8px;
                        display:flex;align-items:center;justify-content:center;font-size:16px;">🎯</div>
            <div>
                <div style="font-size:15px;font-weight:700;color:#fff;">TalentShift</div>
                <div style="font-size:10px;color:#555;font-weight:500;">AI Resume Screener</div>
            </div>
        </div>
    </div>
    <div style="padding:8px 16px;font-size:10px;font-weight:600;letter-spacing:.1em;
                text-transform:uppercase;color:#444;margin-top:4px;">Navigation</div>
    """, unsafe_allow_html=True)

    page_options = ["Dashboard", "Upload", "Rankings", "Search"]
    page_map     = {
        "Dashboard": "dashboard",
        "Upload":    "upload",
        "Rankings":  "rankings",
        "Search":    "search"
    }
    reverse_map = {v: k for k, v in page_map.items()}

    current_label = reverse_map.get(st.session_state.active_page, "🏠  Dashboard")
    current_index = page_options.index(current_label)

    selected = st.radio(
        "nav",
        page_options,
        index=current_index,
        label_visibility="collapsed"
    )
    if page_map[selected] != st.session_state.active_page:
        st.session_state.active_page = page_map[selected]
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="padding:0 16px;">
        <div style="font-size:10px;font-weight:600;letter-spacing:.1em;
                    text-transform:uppercase;color:#444;margin-bottom:12px;">Database</div>
    </div>
    """, unsafe_allow_html=True)

    db_count = get_candidate_count()
    st.markdown(f"""
    <div style="margin:0 16px;padding:12px;background:#0D0D0D;border:1px solid #1A1A1A;
                border-radius:8px;text-align:center;">
        <div style="font-size:22px;font-weight:800;color:#F97316;">{db_count}</div>
        <div style="font-size:11px;color:#555;margin-top:2px;">Candidates Stored</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    with st.sidebar:
        if st.button("🗑️ Clear Database", use_container_width=True, key="clr_side"):
            clear_all_candidates()
            st.session_state.ranked_candidates = []
            st.session_state.processed = False
            st.success("Cleared!")
            st.rerun()

    st.markdown("""
    <div style="position:absolute;bottom:20px;left:0;right:0;padding:0 16px;">
        <div style="display:flex;align-items:center;gap:6px;font-size:12px;color:#444;">
            <div style="width:6px;height:6px;background:#22C55E;border-radius:50%;"></div>
            System Online
        </div>
    </div>
    """, unsafe_allow_html=True)


pg = st.session_state.active_page


# ══════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════
if pg == "dashboard":
    ranked = st.session_state.ranked_candidates

    st.markdown("""
    <div class="page-eyebrow">Command Center</div>
    <div class="page-title">Recruitment <span>Intelligence</span></div>
    <div class="page-sub">AI-powered screening &amp; candidate ranking</div>
    """, unsafe_allow_html=True)

    total     = len(ranked)
    top_score = ranked[0]["combined_score"] if ranked else 0
    strong    = len([c for c in ranked if c["combined_score"] >= 75])

    st.markdown(f"""
    <div class="metrics-row">
        <div class="metric-card">
            <div class="metric-value orange">{total if total else db_count}</div>
            <div class="metric-label">Candidates</div>
        </div>
        <div class="metric-card">
            <div class="metric-value green">{strong}</div>
            <div class="metric-label">Strong Fits</div>
        </div>
        <div class="metric-card">
            <div class="metric-value blue">{f"{top_score:.0f}%" if top_score else "—"}</div>
            <div class="metric-label">Top Score</div>
        </div>
        <div class="metric-card">
            <div class="metric-value purple">Online</div>
            <div class="metric-label">AI Status</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Recent Candidates</div>', unsafe_allow_html=True)
        if ranked:
            for c in ranked[:5]:
                fc, fl = ft(c["combined_score"])
                st.markdown(f"""
                <div class="candidate-row">
                    <div class="rank-badge {rk(c['rank'])}">#{c['rank']}</div>
                    <div class="candidate-info">
                        <div class="candidate-name">{c['name']}</div>
                        <div class="candidate-email">{c.get('email','—')}</div>
                    </div>
                    <span class="fit-label {fc}">{fl}</span>
                    <span class="score-pill {sc(c['combined_score'])}">{c['combined_score']}%</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="text-align:center;padding:36px 0;">
                <div style="font-size:32px;margin-bottom:8px;">📭</div>
                <div style="font-size:13px;color:#555;">No candidates yet</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Active Job Description</div>', unsafe_allow_html=True)
        if st.session_state.job_description:
            st.markdown(f"""
            <div style="background:#0D0D0D;border:1px solid #1A1A1A;border-radius:8px;
                        padding:12px;font-size:13px;color:#666;line-height:1.75;
                        max-height:220px;overflow-y:auto;">
                {st.session_state.job_description[:600]}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="text-align:center;padding:36px 0;">
                <div style="font-size:32px;margin-bottom:8px;">📝</div>
                <div style="font-size:13px;color:#555;">No job description yet</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# UPLOAD
# ══════════════════════════════════════════════════════════════
elif pg == "upload":

    st.markdown("""
    <div class="page-eyebrow">Resume Processing</div>
    <div class="page-title">Upload <span>Resumes</span></div>
    <div class="page-sub">Upload PDF resumes and enter job requirements to begin screening</div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">PDF Resumes</div>', unsafe_allow_html=True)
        uploaded_files = st.file_uploader(
            "Drop PDF resumes here",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )
        if uploaded_files:
            st.markdown(f"""
            <div style="margin-top:12px;padding:10px;background:#0D0D0D;
                        border:1px solid #1A1A1A;border-radius:8px;">
                <div style="font-size:12px;color:#22C55E;font-weight:600;margin-bottom:6px;">
                    ✅ {len(uploaded_files)} file(s) ready
                </div>
            """, unsafe_allow_html=True)
            for f in uploaded_files:
                st.markdown(f'<div style="font-size:12px;color:#555;padding:2px 0;">📄 {f.name}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Job Description</div>', unsafe_allow_html=True)
        job_description = st.text_area(
            "JD",
            height=250,
            placeholder="We are looking for a Junior AI Engineer with:\n- Python, FastAPI, REST APIs\n- Machine learning pipeline experience\n- NLP and text processing\n- Scikit-learn, Git\n- Streamlit experience",
            label_visibility="collapsed"
        )
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    screen_btn = st.button(
        "🚀 Screen Candidates",
        disabled=not (uploaded_files and job_description)
    )

    if screen_btn and uploaded_files and job_description:
        st.divider()
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">⚙️ Processing</div>', unsafe_allow_html=True)

        progress   = st.progress(0)
        status     = st.empty()
        candidates = []
        filenames  = []

        for i, uf in enumerate(uploaded_files):
            status.markdown(f'<div style="color:#555;font-size:13px;">Extracting: {uf.name}...</div>', unsafe_allow_html=True)
            tmp = save_uploaded_file(uf)
            try:
                raw  = extract_text_from_pdf(tmp)
                cand = extract_all(raw)
                candidates.append(cand)
                filenames.append(uf.name)
                os.unlink(tmp)
            except Exception as e:
                st.error(f"Failed: {uf.name} — {e}")
            progress.progress((i+1)/len(uploaded_files)*0.5)

        status.markdown('<div style="color:#555;font-size:13px;">Ranking candidates...</div>', unsafe_allow_html=True)
        ranked = rank_candidates(candidates, job_description)
        progress.progress(0.75)

        status.markdown('<div style="color:#555;font-size:13px;">Storing in vector database...</div>', unsafe_allow_html=True)
        for cand, fn in zip(candidates, filenames):
            add_candidate(cand, fn)
        progress.progress(1.0)

        st.session_state.ranked_candidates = ranked
        st.session_state.job_description   = job_description
        st.session_state.processed         = True

        status.markdown('<div style="color:#22C55E;font-size:13px;font-weight:600;">✅ Done!</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.success(f"✅ {len(candidates)} resume(s) screened. Go to Rankings to see results.")


# ══════════════════════════════════════════════════════════════
# RANKINGS
# ══════════════════════════════════════════════════════════════
elif pg == "rankings":

    st.markdown("""
    <div class="page-eyebrow">Candidate Evaluation</div>
    <div class="page-title">Candidate <span>Rankings</span></div>
    <div class="page-sub">Ranked by combined semantic + skill match score</div>
    """, unsafe_allow_html=True)

    if not st.session_state.processed:
        st.markdown("""
        <div style="text-align:center;padding:60px 0;">
            <div style="font-size:48px;margin-bottom:12px;">📊</div>
            <div style="font-size:18px;font-weight:700;color:#fff;margin-bottom:6px;">No results yet</div>
            <div style="font-size:13px;color:#444;">Upload and screen resumes first</div>
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    ranked = st.session_state.ranked_candidates
    jd     = st.session_state.job_description

    total  = len(ranked)
    top    = ranked[0]["combined_score"] if ranked else 0
    strong = len([c for c in ranked if c["combined_score"] >= 75])
    avg    = sum(c["combined_score"] for c in ranked)/total if total else 0

    m1, m2, m3, m4 = st.columns(4)
    with m1: st.metric("Candidates",  total)
    with m2: st.metric("Top Score",   f"{top}%")
    with m3: st.metric("Strong Fits", strong)
    with m4: st.metric("Avg Score",   f"{avg:.1f}%")

    st.divider()

    for c in ranked:
        s = c["combined_score"]
        fc, fl = ft(s)

        with st.expander(f"#{c['rank']}  {c['name']}  |  {fl}  |  {s}%", expanded=(c["rank"]==1)):
            st.markdown(f"""
            <div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap;">
                <span class="score-pill {sc(s)}">Combined: {c['combined_score']}%</span>
                <span style="background:#1A1A1A;color:#555;padding:4px 11px;border-radius:20px;font-size:12px;">Semantic: {c['semantic_score']}%</span>
                <span style="background:#1A1A1A;color:#555;padding:4px 11px;border-radius:20px;font-size:12px;">Skills: {c['skill_score']}%</span>
                <span class="fit-label {fc}">{fl}</span>
            </div>
            """, unsafe_allow_html=True)

            cc1, cc2, cc3 = st.columns(3)
            with cc1:
                st.markdown("**Contact**")
                st.markdown(f"📧 {c.get('email','—')}")
                st.markdown(f"📞 {c.get('phone','—')}")
            with cc2:
                st.markdown("**✅ Matched Skills**")
                if c["matched_skills"]:
                    st.markdown("".join([f'<span class="skill-match">{s}</span>' for s in c["matched_skills"]]), unsafe_allow_html=True)
                else:
                    st.markdown("*None*")
            with cc3:
                st.markdown("**❌ Missing Skills**")
                if c["missing_skills"]:
                    st.markdown("".join([f'<span class="skill-miss">{s}</span>' for s in c["missing_skills"]]), unsafe_allow_html=True)
                else:
                    st.markdown("*No gaps!* 🎉")

            st.markdown("<br>", unsafe_allow_html=True)
            t1, t2, t3 = st.tabs(["🤖 AI Summary", "🎯 Skill Gap", "❓ Interview Questions"])

            with t1:
                if st.button("Generate Summary", key=f"sum_{c['rank']}"):
                    with st.spinner("Generating..."):
                        r = generate_candidate_summary(c, jd, s)
                    st.markdown(f'<div class="ai-box">{r}</div>', unsafe_allow_html=True)
            with t2:
                if st.button("Analyse Gap", key=f"gap_{c['rank']}"):
                    with st.spinner("Analysing..."):
                        r = generate_skill_gap_analysis(c, c.get("matched_skills",[]), c.get("missing_skills",[]))
                    st.markdown(f'<div class="ai-box">{r}</div>', unsafe_allow_html=True)
            with t3:
                if st.button("Generate Questions", key=f"qs_{c['rank']}"):
                    with st.spinner("Generating..."):
                        r = generate_interview_questions(c, jd)
                    st.markdown(f'<div class="ai-box">{r}</div>', unsafe_allow_html=True)

    st.divider()
    if st.button("🤖 AI Overall Recommendation"):
        with st.spinner("Generating..."):
            rec = generate_recommendation(ranked, jd)
        st.markdown(f'<div class="ai-box">{rec}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# SEARCH
# ══════════════════════════════════════════════════════════════
elif pg == "search":

    st.markdown("""
    <div class="page-eyebrow">Vector Database</div>
    <div class="page-title">Search <span>Candidates</span></div>
    <div class="page-sub">Find candidates by skill, role or experience — powered by semantic vector search</div>
    """, unsafe_allow_html=True)

    count_now = get_candidate_count()
    st.markdown(f"""
    <div style="display:inline-flex;align-items:center;gap:8px;background:#111;
                border:1px solid #1E1E1E;border-radius:8px;padding:8px 14px;
                font-size:13px;color:#555;margin-bottom:24px;">
        🗄️ <strong style="color:#F97316;">{count_now}</strong>&nbsp;candidates in vector database
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Search Query</div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:13px;color:#555;margin-bottom:12px;">Semantic search finds related candidates even if they use different words than your query</div>', unsafe_allow_html=True)

    query = st.text_input(
        "Query",
        placeholder="e.g. Python NLP engineer with FastAPI and machine learning experience",
        label_visibility="collapsed"
    )
    top_k = st.slider("Max results", 1, max(2, min(10, count_now)), min(5, max(1, count_now))) if count_now > 1 else 1
    search_btn = st.button("🔍 Search", disabled=(count_now == 0))
    st.markdown('</div>', unsafe_allow_html=True)

    if count_now == 0:
        st.info("No candidates stored yet. Upload resumes first to populate the database.")

    if search_btn and query and count_now > 0:
        with st.spinner("Searching vector database..."):
            results = search_candidates(query, top_k=top_k)

        st.markdown(f"""
        <div style="font-size:13px;color:#555;margin:16px 0 12px;">
            Found <strong style="color:#F97316;">{len(results)}</strong> result(s) for:
            <em style="color:#ccc;">"{query}"</em>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        if results:
            for r in results:
                st.markdown(f"""
                <div class="candidate-row">
                    <div class="rank-badge {rk(r['rank'])}">#{r['rank']}</div>
                    <div class="candidate-info">
                        <div class="candidate-name">{r['name']}</div>
                        <div class="candidate-email">📧 {r['email']} &nbsp;·&nbsp; 📄 {r['filename']}</div>
                        <div style="margin-top:6px;">
                            {''.join([f'<span class="skill-tag">{s.strip()}</span>' for s in r['skills'].split(',') if s.strip()][:10])}
                        </div>
                    </div>
                    <span class="score-pill {sc(r['similarity'])}">{r['similarity']}% match</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align:center;padding:30px 0;color:#444;">No matching candidates found</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)