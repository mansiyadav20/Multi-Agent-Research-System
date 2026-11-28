import re
import time
from datetime import datetime

import streamlit as st
from pipeline import run_research_pipeline

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="InsightX | AI Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CONSTANTS
# ============================================================
STEPS = {
    "search": ("🔎", "Search Agent", "Finding recent, reliable sources"),
    "reader": ("📖", "Reader Agent", "Scraping the most relevant page"),
    "writer": ("✍️", "Writer Chain", "Drafting a structured report"),
    "critic": ("🧐", "Critic Chain", "Evaluating report quality"),
}

EXAMPLES = [
    "Latest advancements in Generative AI",
    "Future of solid-state batteries",
    "Quantum computing in 2026",
    "Impact of AI on healthcare",
]

URL_RE = re.compile(r"https?://[^\s\)\]\>\"']+")
SCORE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*/\s*10")

# ============================================================
# CSS
# ============================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif; }

.stApp { background: #F4F6FB; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }

.block-container { max-width: 1180px; padding-top: 1.5rem; padding-bottom: 3rem; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B1428 0%, #14213D 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}
[data-testid="stSidebar"] * { color: #E6EDF8 !important; }
[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    color: #fff !important;
}
[data-testid="stSidebar"] .stButton > button:hover { background: rgba(255,255,255,0.16); }
.brand { font-size: 26px; font-weight: 800; letter-spacing: -0.5px; }
.brand-sub { font-size: 11px; letter-spacing: 2px; opacity: .6; margin-top: -8px; }
.side-step { display:flex; gap:10px; align-items:flex-start; margin: 10px 0; }
.side-step .ic { font-size: 18px; }
.side-step .t { font-weight: 600; font-size: 13px; }
.side-step .d { font-size: 12px; opacity: .65; }

/* ---------- Hero ---------- */
.hero {
    position: relative; overflow: hidden;
    background: radial-gradient(1200px 400px at 90% -20%, #3B82F6 0%, transparent 60%),
                linear-gradient(120deg, #0F1D3A 0%, #1E3A8A 100%);
    border-radius: 20px; padding: 38px 40px; color: #fff;
    box-shadow: 0 20px 40px -20px rgba(30,58,138,.55);
    margin-bottom: 22px;
}
.hero .pill {
    display:inline-block; font-size: 12px; font-weight: 600; letter-spacing: 1px;
    background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25);
    padding: 5px 12px; border-radius: 999px; margin-bottom: 14px;
}
.hero h1 { font-size: 40px; font-weight: 800; letter-spacing: -1.2px; margin: 0 0 8px 0; color:#fff; }
.hero p { font-size: 16px; color: #CFE0FA; max-width: 640px; margin: 0; line-height: 1.6; }

/* ---------- Feature cards ---------- */
.feature {
    background: #fff; border: 1px solid #E5EAF3; border-radius: 16px; padding: 18px 18px 16px;
    transition: transform .2s ease, box-shadow .2s ease; height: 100%;
}
.feature:hover { transform: translateY(-3px); box-shadow: 0 14px 28px -16px rgba(15,29,58,.35); }
.feature .ic { font-size: 24px; }
.feature h4 { margin: 8px 0 4px; font-size: 15px; color: #14213D; font-weight: 700; }
.feature p { margin: 0; font-size: 13px; color: #64748B; line-height: 1.5; }

/* ---------- Section headings ---------- */
.section-title { font-size: 20px; font-weight: 700; color: #14213D; margin: 6px 0 2px; }
.section-sub { font-size: 13px; color: #64748B; margin-bottom: 10px; }

/* ---------- Inputs / buttons ---------- */
.stTextInput input {
    border-radius: 12px; border: 1.5px solid #D5DDEA; padding: 14px 16px; font-size: 15px; background:#fff;
}
.stTextInput input:focus { border-color: #2563EB; box-shadow: 0 0 0 3px rgba(37,99,235,.15); }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border-radius: 10px; font-weight: 600; padding: 10px 18px; transition: all .15s ease;
}
.stFormSubmitButton > button[kind="primary"], .stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #2563EB, #4F46E5); border: none; color: #fff;
    box-shadow: 0 8px 18px -8px rgba(37,99,235,.7);
}
.stFormSubmitButton > button[kind="primary"]:hover { filter: brightness(1.08); transform: translateY(-1px); }

/* ---------- Pipeline tracker ---------- */
.tracker { display:grid; grid-template-columns: repeat(4,1fr); gap: 12px; margin: 8px 0 4px; }
.tstep {
    background:#fff; border:1.5px solid #E5EAF3; border-radius:14px; padding:14px;
    transition: all .25s ease;
}
.tstep .top { display:flex; justify-content:space-between; align-items:center; }
.tstep .name { font-weight:700; font-size:14px; color:#14213D; }
.tstep .desc { font-size:12px; color:#64748B; margin-top:4px; }
.tstep .badge { font-size:11px; font-weight:700; padding:3px 9px; border-radius:999px; }
.tstep.waiting .badge { background:#EEF2F7; color:#64748B; }
.tstep.running { border-color:#2563EB; box-shadow:0 0 0 4px rgba(37,99,235,.12); }
.tstep.running .badge { background:#DBEAFE; color:#1D4ED8; animation: pulse 1.2s infinite; }
.tstep.done { border-color:#86EFAC; background:#F6FEF9; }
.tstep.done .badge { background:#DCFCE7; color:#15803D; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.45} }

/* ---------- Metrics ---------- */
[data-testid="stMetric"] {
    background:#fff; border:1px solid #E5EAF3; border-radius:14px; padding:14px 16px;
}
[data-testid="stMetricLabel"] p { font-size:12px; color:#64748B; font-weight:600; }
[data-testid="stMetricValue"] { font-size:26px; font-weight:800; color:#14213D; }

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid #E5EAF3; }
.stTabs [data-baseweb="tab"] { font-weight:600; font-size:14px; padding: 10px 16px; border-radius: 10px 10px 0 0; }
.stTabs [aria-selected="true"] { color:#1D4ED8; }

/* ---------- Report paper ---------- */
.paper {
    background:#fff; border:1px solid #E5EAF3; border-radius:16px; padding: 28px 34px;
    box-shadow: 0 10px 30px -22px rgba(15,29,58,.4); line-height:1.75;
}

/* ---------- Source cards ---------- */
.src {
    background:#fff; border:1px solid #E5EAF3; border-radius:12px; padding:12px 16px; margin-bottom:8px;
    display:flex; align-items:center; gap:12px;
}
.src .n { background:#EEF2FF; color:#4338CA; font-weight:700; border-radius:8px; padding:2px 9px; font-size:12px; }
.src a { color:#1D4ED8; text-decoration:none; font-size:14px; word-break:break-all; }
.src a:hover { text-decoration:underline; }
.src .dom { color:#64748B; font-size:12px; }

.footer { text-align:center; color:#94A3B8; font-size:12px; padding-top:30px; }
@media (max-width: 900px) { .tracker { grid-template-columns: repeat(2,1fr); } .hero h1 { font-size: 30px; } }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# SESSION STATE
# ============================================================
st.session_state.setdefault("state", None)
st.session_state.setdefault("topic", "")
st.session_state.setdefault("meta", {})
st.session_state.setdefault("history", [])
st.session_state.setdefault("topic_input", "")
st.session_state.setdefault("run_now", False)


# ============================================================
# HELPERS
# ============================================================
def set_example(text: str):
    st.session_state["topic_input"] = text
    st.session_state["run_now"] = True


def load_history(idx: int):
    item = st.session_state["history"][idx]
    st.session_state["state"] = item["state"]
    st.session_state["topic"] = item["topic"]
    st.session_state["meta"] = item["meta"]


def clear_all():
    st.session_state["state"] = None
    st.session_state["topic"] = ""
    st.session_state["meta"] = {}


def extract_sources(text: str):
    seen, out = set(), []
    for u in URL_RE.findall(text or ""):
        u = u.rstrip(".,;:")
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def domain(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url).split("/")[0]


def tracker_html(status: dict) -> str:
    labels = {"waiting": "WAITING", "running": "RUNNING", "done": "DONE"}
    cells = ""
    for key, (icon, name, desc) in STEPS.items():
        s = status[key]
        cells += (
            f'<div class="tstep {s}"><div class="top">'
            f'<span class="name">{icon} {name}</span>'
            f'<span class="badge">{labels[s]}</span></div>'
            f'<div class="desc">{desc}</div></div>'
        )
    return f'<div class="tracker">{cells}</div>'


# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("<div class='brand'>🔬 NEXUS</div><div class='brand-sub'>AI RESEARCH SYSTEM</div>", unsafe_allow_html=True)
    st.divider()

    st.markdown("**Pipeline**")
    for icon, name, desc in STEPS.values():
        st.markdown(
            f"<div class='side-step'><span class='ic'>{icon}</span>"
            f"<div><div class='t'>{name}</div><div class='d'>{desc}</div></div></div>",
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("**Recent research**")
    if st.session_state["history"]:
        for i in range(len(st.session_state["history"]) - 1, -1, -1):
            h = st.session_state["history"][i]
            label = h["topic"] if len(h["topic"]) <= 32 else h["topic"][:30] + "…"
            st.button(f"🕘 {label}", key=f"hist_{i}", on_click=load_history, args=(i,), use_container_width=True)
    else:
        st.caption("Your completed research will appear here.")

    st.divider()
    st.button("🗑️ Clear current results", on_click=clear_all, use_container_width=True)
    st.markdown("<div class='footer'>Built with Python & Streamlit</div>", unsafe_allow_html=True)

# ============================================================
# HERO
# ============================================================
st.markdown(
    """
<div class="hero">
  <span class="pill">MULTI-AGENT • LANGCHAIN</span>
  <h1>Turn any topic into a research report.</h1>
  <p>Specialised AI agents search the web, read the best source, write a structured report
  and critique it, all in one automated pipeline.</p>
</div>
""",
    unsafe_allow_html=True,
)

cols = st.columns(4)
feats = [
    ("🔎", "Search", "Pulls recent, reliable sources from the web."),
    ("📖", "Read", "Scrapes the most relevant page for depth."),
    ("✍️", "Write", "Produces a clean, structured report."),
    ("⭐", "Evaluate", "Scores and critiques the final output."),
]
for col, (ic, h, d) in zip(cols, feats):
    col.markdown(
        f'<div class="feature"><div class="ic">{ic}</div><h4>{h}</h4><p>{d}</p></div>',
        unsafe_allow_html=True,
    )

st.write("")

# ============================================================
# INPUT
# ============================================================
st.markdown("<div class='section-title'>💡 Start your research</div>", unsafe_allow_html=True)
st.markdown("<div class='section-sub'>Type a topic or pick a quick example.</div>", unsafe_allow_html=True)

with st.form("research_form", border=False):
    c1, c2 = st.columns([5, 1.4], vertical_alignment="bottom")
    with c1:
        st.text_input(
            "Research topic",
            key="topic_input",
            placeholder="e.g. Latest advancements in Generative AI",
            label_visibility="collapsed",
        )
    with c2:
        submitted = st.form_submit_button("🚀 Research", type="primary", use_container_width=True)

ex_cols = st.columns(len(EXAMPLES))
for i, (col, ex) in enumerate(zip(ex_cols, EXAMPLES)):
    col.button(ex, key=f"ex_{i}", on_click=set_example, args=(ex,), use_container_width=True)

# ============================================================
# RUN PIPELINE
# ============================================================
should_run = submitted or st.session_state["run_now"]
st.session_state["run_now"] = False

if should_run:
    topic = st.session_state["topic_input"].strip()
    if len(topic) < 3:
        st.warning("Please enter a research topic (at least 3 characters).")
    else:
        st.session_state["state"] = None
        st.write("")
        st.markdown("<div class='section-title'>⚙️ Pipeline progress</div>", unsafe_allow_html=True)

        tracker_box = st.empty()
        progress = st.progress(0.0, text="Starting…")
        status = {k: "waiting" for k in STEPS}
        step_times, step_start = {}, {}
        t0 = time.time()
        tracker_box.markdown(tracker_html(status), unsafe_allow_html=True)

        def on_step(step, step_status, output=None):
            if step not in status:
                return
            status[step] = step_status
            if step_status == "running":
                step_start[step] = time.time()
            else:
                step_times[step] = time.time() - step_start.get(step, time.time())
            done = sum(1 for s in status.values() if s == "done")
            name = STEPS[step][1]
            text = f"{name} running…" if step_status == "running" else f"{name} complete"
            progress.progress(done / len(STEPS), text=text)
            tracker_box.markdown(tracker_html(status), unsafe_allow_html=True)

        try:
            result = run_research_pipeline(topic, on_step=on_step)
            elapsed = time.time() - t0
            meta = {"elapsed": elapsed, "step_times": step_times, "at": datetime.now().strftime("%d %b, %H:%M")}
            st.session_state.update(state=result, topic=topic, meta=meta)
            st.session_state["history"].append({"topic": topic, "state": result, "meta": meta})
            progress.progress(1.0, text=f"Research completed in {elapsed:.1f}s")
            st.toast("Your research report is ready!", icon="🎉")
        except Exception as e:
            progress.empty()
            st.error(f"The pipeline failed: {e}")
            with st.expander("Technical details"):
                st.exception(e)

# ============================================================
# RESULTS
# ============================================================
state = st.session_state["state"]

if state:
    meta = st.session_state["meta"]
    report = str(state.get("report", "No report available."))
    rating = str(state.get("rating", "No evaluation available."))
    search_txt = str(state.get("search_results", ""))
    scraped = str(state.get("scraped_results", ""))
    sources = extract_sources(search_txt)
    score_match = SCORE_RE.search(rating)

    st.divider()
    st.markdown(f"<div class='section-title'>📊 Results: {st.session_state['topic']}</div>", unsafe_allow_html=True)
    st.write("")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Report length", f"{len(report.split()):,} words")
    m2.metric("Sources found", len(sources))
    m3.metric("Quality score", f"{score_match.group(1)}/10" if score_match else "N/A")
    m4.metric("Total time", f"{meta.get('elapsed', 0):.1f}s")

    st.write("")
    tab_report, tab_rating, tab_sources, tab_raw = st.tabs(
        ["📄 Report", "⭐ Evaluation", "🔗 Sources", "🧾 Raw data"]
    )

    with tab_report:
        st.markdown(f"<div class='paper'>\n\n{report}\n\n</div>", unsafe_allow_html=True)
        st.write("")
        d1, d2 = st.columns(2)
        safe = re.sub(r"[^a-zA-Z0-9]+", "_", st.session_state["topic"]).strip("_").lower()[:50] or "report"
        d1.download_button("⬇️ Download as Markdown", report, f"{safe}.md", "text/markdown", use_container_width=True)
        d2.download_button("⬇️ Download as Text", report, f"{safe}.txt", "text/plain", use_container_width=True)

    with tab_rating:
        if score_match:
            try:
                st.progress(min(float(score_match.group(1)) / 10, 1.0), text=f"Overall score: {score_match.group(1)}/10")
            except ValueError:
                pass
        st.markdown(f"<div class='paper'>\n\n{rating}\n\n</div>", unsafe_allow_html=True)

    with tab_sources:
        if sources:
            for i, u in enumerate(sources, 1):
                st.markdown(
                    f"<div class='src'><span class='n'>{i}</span>"
                    f"<div><a href='{u}' target='_blank'>{u}</a><div class='dom'>{domain(u)}</div></div></div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No URLs detected in the search output. See the Raw data tab.")

    with tab_raw:
        with st.expander("🔎 Search agent output", expanded=False):
            st.markdown(search_txt or "_Empty_")
        with st.expander("📖 Reader agent output", expanded=False):
            st.markdown(scraped or "_Empty_")
        times = meta.get("step_times", {})
        if times:
            st.markdown("**Step timings**")
            st.table({STEPS[k][1]: [f"{v:.1f}s"] for k, v in times.items()})
else:
    st.write("")
    st.info("👆 Enter a topic or choose an example to generate your first AI research report.")

st.markdown(
    "<div class='footer'>NEXUS AI Research System · Search • Read • Write • Evaluate</div>",
    unsafe_allow_html=True,
)