from __future__ import annotations

import html
import os
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config("TalentOS · AI Resume Intelligence", "◈", "wide", "expanded")
API_BASE = os.getenv("ATS_API_URL", "http://127.0.0.1:8000").rstrip("/")
AUTH_USER, AUTH_PASS = os.getenv("ATS_ADMIN_USERNAME", "admin"), os.getenv("ATS_ADMIN_PASSWORD", "admin123")

st.markdown("""<style>
:root{--ink:#eef4ff;--muted:#91a0b8;--line:rgba(151,171,205,.18);--cyan:#61e7e8;--violet:#9e8cff}.stApp{background:radial-gradient(circle at 75% -10%,#263e72 0,transparent 32%),radial-gradient(circle at 5% 12%,#25334b 0,transparent 27%),#080d18;color:var(--ink)}.block-container{max-width:1500px;padding:3rem 2.6rem 4rem}section[data-testid="stSidebar"]{background:linear-gradient(180deg,#0f192c,#080e1a);border-right:1px solid var(--line)}[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(27,40,67,.92),rgba(11,19,35,.98));border:1px solid rgba(129,140,248,.2);border-radius:16px;padding:1.15rem;box-shadow:0 14px 32px rgba(0,0,0,.15)}[data-testid="stMetricLabel"]{color:#9dacbf;font-size:.76rem;letter-spacing:.07em;text-transform:uppercase}[data-testid="stMetricValue"]{color:var(--ink);font-weight:750}.eyebrow{color:#5eead4;font-size:.73rem;font-weight:750;letter-spacing:.17em;text-transform:uppercase;margin-bottom:.5rem}.page-title{font-size:clamp(2.25rem,4vw,3.5rem);line-height:1.04;font-weight:800;letter-spacing:-.055em;margin:0;max-width:880px}.page-copy{color:#aab7ca;font-size:1.05rem;line-height:1.7;margin:.65rem 0 2rem;max-width:730px}.brand{padding:.9rem .55rem 1.75rem}.brand-mark{display:inline-grid;place-items:center;width:31px;height:31px;border-radius:9px;background:linear-gradient(135deg,#5eead4,#818cf8);color:#07101f;font-size:1rem;margin-bottom:.45rem}.brand-name{font-size:1.28rem;font-weight:750;letter-spacing:-.04em}.brand-sub{color:var(--muted);font-size:.78rem}.status{display:inline-block;color:#a5f3ca;background:rgba(34,197,94,.1);border:1px solid rgba(74,222,128,.22);border-radius:999px;padding:.32rem .7rem;font-size:.74rem;font-weight:650}.status.offline{color:#fbbf24;background:rgba(245,158,11,.1);border-color:rgba(245,158,11,.25)}.hero{position:relative;overflow:hidden;background:linear-gradient(115deg,rgba(37,57,103,.88),rgba(22,20,61,.86),rgba(13,52,65,.78));border:1px solid rgba(129,140,248,.28);border-radius:22px;padding:2.45rem;margin:0 0 1.55rem;box-shadow:0 22px 56px rgba(0,0,0,.18)}.hero h2{font-size:2rem;line-height:1.13;letter-spacing:-.045em;margin:.35rem 0 .7rem;max-width:680px}.hero p{color:#c0cbda;max-width:680px;line-height:1.65;margin:0}.section-title{font-weight:750;font-size:1.15rem;margin:2.15rem 0 .7rem}.result-hero{background:linear-gradient(120deg,rgba(18,76,81,.75),rgba(52,33,102,.75));border:1px solid rgba(111,231,232,.28);border-radius:20px;padding:1.7rem}.score{color:#fff;font-size:3.5rem;font-weight:800;letter-spacing:-.07em;line-height:1}.score small{color:#aebbd0;font-size:1.15rem;letter-spacing:0}.muted{color:var(--muted)}.recommendation{background:rgba(99,102,241,.1);border-left:2px solid var(--violet);border-radius:0 10px 10px 0;padding:.9rem 1rem;margin:.62rem 0;color:#d5deed;line-height:1.55}.skill{display:inline-block;padding:.38rem .65rem;margin:.18rem .2rem .18rem 0;border-radius:8px;background:rgba(96,165,250,.11);border:1px solid rgba(96,165,250,.22);color:#c9e0ff;font-size:.79rem}.skill.gap{background:rgba(251,113,133,.1);border-color:rgba(251,113,133,.22);color:#fecdd3}.skill.good{background:rgba(74,222,128,.1);border-color:rgba(74,222,128,.2);color:#bbf7d0}.login{max-width:460px;margin:9vh auto;background:rgba(17,24,39,.78);padding:2.25rem;border:1px solid var(--line);border-radius:22px}.login h1{letter-spacing:-.055em;margin:.35rem 0}.login p{color:var(--muted)}div[data-baseweb="input"]>div,div[data-baseweb="textarea"]>div{background:#101827!important;border-color:#2a3b58!important;border-radius:11px!important}div[data-baseweb="input"]>div:focus-within,div[data-baseweb="textarea"]>div:focus-within{border-color:#5eead4!important;box-shadow:0 0 0 3px rgba(94,234,212,.1)!important}[data-testid="stFileUploader"]{background:linear-gradient(145deg,rgba(21,33,55,.96),rgba(13,21,37,.96));border:1px dashed rgba(129,140,248,.48);border-radius:14px;padding:.8rem}.stButton button{border:0;border-radius:10px;font-weight:700;min-height:2.75rem;background:linear-gradient(100deg,#4f46e5,#7c3aed);box-shadow:0 9px 22px rgba(79,70,229,.28)}.auth-wordmark{display:flex;align-items:center;gap:10px;color:#f8fafc;font-size:1.05rem;font-weight:750;letter-spacing:-.03em;margin:0 0 2rem}.auth-glyph{display:inline-grid;place-items:center;width:32px;height:32px;border-radius:10px;background:linear-gradient(135deg,#5eead4,#818cf8);color:#0b1120;font-size:1.15rem}.auth-hero{min-height:500px;padding:3.2rem;border-radius:26px;border:1px solid rgba(148,163,184,.18);background:linear-gradient(145deg,rgba(31,45,76,.82),rgba(11,18,34,.96) 60%),radial-gradient(circle at 82% 10%,rgba(94,234,212,.17),transparent 26%);box-shadow:0 28px 80px rgba(0,0,0,.24)}.auth-hero h1{font-size:clamp(2.45rem,4.2vw,4.35rem);line-height:1.02;letter-spacing:-.065em;max-width:650px;margin:1.05rem 0 1.2rem}.auth-hero p{max-width:540px;color:#b8c4d6;font-size:1.08rem;line-height:1.7}.auth-points{display:flex;gap:.55rem;flex-wrap:wrap;margin-top:2.4rem}.auth-points span{padding:.42rem .65rem;border:1px solid rgba(148,163,184,.18);background:rgba(255,255,255,.04);border-radius:999px;color:#dbeafe;font-size:.78rem}.auth-form-title{padding:3rem 0 1rem}.auth-form-title h2{font-size:1.8rem;letter-spacing:-.04em;margin:0 0 .55rem}.auth-form-title p{color:#9aa9c0;line-height:1.55;margin:0}.auth-trust{display:flex;align-items:center;gap:.55rem;color:#8fa0ba;font-size:.78rem;margin-top:1.25rem}.auth-trust b{color:#5eead4}@media(max-width:800px){.block-container{padding:1.5rem 1rem 3rem}.auth-hero{min-height:auto;padding:2rem}.auth-hero h1{font-size:2.6rem}}</style>""", unsafe_allow_html=True)

def get(path: str, **kwargs: Any) -> dict[str, Any] | None:
    try:
        reply = requests.get(f"{API_BASE}{path}", timeout=12, **kwargs)
        return reply.json() if reply.ok else None
    except (requests.RequestException, ValueError): return None

def rerun() -> None:
    """Support Streamlit 1.20 as well as newer releases."""
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()

def heading(eyebrow: str, title: str, copy: str) -> None:
    st.markdown(f'<div class="eyebrow">{html.escape(eyebrow)}</div><h1 class="page-title">{html.escape(title)}</h1><p class="page-copy">{html.escape(copy)}</p>', unsafe_allow_html=True)

def chips(items: list[str], kind: str = "") -> None:
    st.markdown("".join(f'<span class="skill {kind}">{html.escape(str(i))}</span>' for i in items) or '<span class="muted">No recognized skills.</span>', unsafe_allow_html=True)

def label(score: float) -> str:
    return "Excellent alignment" if score >= 85 else "Strong alignment" if score >= 70 else "Promising alignment" if score >= 55 else "Needs evidence" if score >= 40 else "Early-stage alignment"

def login() -> None:
    st.markdown('<div class="auth-wordmark"><span class="auth-glyph">◇</span> TalentOS <span style="color:#5eead4;font-size:.72rem;font-weight:700;letter-spacing:.12em"> / RECRUITING INTELLIGENCE</span></div>', unsafe_allow_html=True)
    story, access = st.columns([1.35, .8], gap="large")
    with story:
        st.markdown('''
        <section class="auth-hero">
          <div class="eyebrow">Decision intelligence for hiring teams</div>
          <h1>Hiring signals you can explain.</h1>
          <p>Review each candidate through transparent skills evidence, contextual role fit, and comparable profiles—not opaque keyword scoring.</p>
          <div class="auth-points">
            <span>Evidence-led matching</span>
            <span>Role-fit analytics</span>
            <span>Private workspace</span>
          </div>
        </section>
        ''', unsafe_allow_html=True)
    with access:
        st.markdown('<div class="auth-form-title"><div class="eyebrow">Workspace access</div><h2>Welcome back</h2><p>Sign in to continue to your talent intelligence workspace.</p></div>', unsafe_allow_html=True)
        user = st.text_input("Work email or username", placeholder="name@company.com")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        if st.button("Continue to workspace", type="primary", use_container_width=True):
            if user == AUTH_USER and password == AUTH_PASS:
                st.session_state.logged_in, st.session_state.user = True, user
                rerun()
            st.error("Those credentials do not match.")
        st.markdown('<div class="auth-trust"><b>●</b> Secure local development workspace</div>', unsafe_allow_html=True)
        st.caption("Demo credentials are configured through environment variables.")

def sidebar(health: dict[str, Any] | None) -> None:
    ready = bool(health and health.get("engine_loaded"))
    st.sidebar.markdown('<div class="brand"><span class="brand-mark">◈</span><div class="brand-name">TalentOS</div><div class="brand-sub">AI resume intelligence</div></div>', unsafe_allow_html=True)
    st.sidebar.markdown(f'<span class="status {"" if ready else "offline"}">● {"AI engine online" if ready else "AI engine starting"}</span>', unsafe_allow_html=True)
    pages = ["Command center", "Evaluate candidate", "Talent landscape", "Analysis history", "Workspace"]
    st.session_state.page = st.sidebar.radio("Workspace", pages, index=pages.index(st.session_state.page), label_visibility="collapsed")
    st.sidebar.markdown("---"); st.sidebar.caption(f"Signed in as **{st.session_state.user}**")
    if st.sidebar.button("Sign out", use_container_width=True): st.session_state.logged_in = False; st.session_state.analysis = None; rerun()

def radar(result: dict[str, Any]) -> go.Figure:
    values = [float(result.get(k, 0)) for k in ("compatibility_score", "skill_coverage", "semantic_score")]
    labels = ["Overall", "Skill evidence", "Semantic fit"]
    fig = go.Figure(go.Scatterpolar(r=values + values[:1], theta=labels + labels[:1], fill="toself", line={"color":"#61e7e8","width":3}, fillcolor="rgba(97,231,232,.18)"))
    fig.update_layout(height=310, margin={"l":35,"r":35,"t":25,"b":25}, paper_bgcolor="rgba(0,0,0,0)", font={"color":"#cbd5e1"}, polar={"bgcolor":"rgba(17,24,39,.35)","radialaxis":{"range":[0,100],"showticklabels":False,"gridcolor":"rgba(148,163,184,.2)"},"angularaxis":{"gridcolor":"rgba(148,163,184,.18)"}}, showlegend=False)
    return fig

def dashboard(stats: dict[str, Any], health: dict[str, Any] | None) -> None:
    heading("Decision workspace", "Screen candidates with confidence, not keyword noise.", "A calm, evidence-first workspace for recruiting teams. Start a role evaluation or inspect the profile landscape.")
    st.markdown('<div class="hero"><div class="eyebrow">AI-assisted workflow</div><h2>From resume upload to a defensible hiring signal.</h2><p>TalentOS separates technical evidence from semantic fit, then shows what is missing and where similar candidate profiles sit in your indexed talent pool.</p></div>', unsafe_allow_html=True)
    a,b,c,d = st.columns(4); a.metric("Evaluations",stats.get("analyses",0)); b.metric("Average alignment",f"{stats.get('average_score',0):.1f}%"); c.metric("Skills evidenced",stats.get("matched_skills",0)); d.metric("Model status","Ready" if health and health.get("engine_loaded") else "Starting")
    st.markdown('<div class="section-title">Your next step</div>', unsafe_allow_html=True)
    left,right=st.columns([2,1]); left.info("Evaluate a candidate against a complete job description. Results include transparent score components, missing skills, and similar-profile retrieval.")
    if right.button("Open evaluator →",type="primary",use_container_width=True): st.session_state.page="Evaluate candidate"; rerun()
    if st.session_state.analysis:
        result=st.session_state.analysis; st.markdown('<div class="section-title">Latest evaluation</div>',unsafe_allow_html=True); x,y,z=st.columns(3); x.metric("Candidate",result.get("filename","Resume"));y.metric("Alignment",f"{float(result.get('compatibility_score',0)):.0f}%");z.metric("Role cluster",result.get("predicted_domain","General"))

def evaluate() -> None:
    heading("Candidate evaluation", "Turn a resume into an evidence-backed hiring brief.", "Upload a text-based PDF, add the full job description, and set the number of comparable indexed profiles to retrieve.")
    left,right=st.columns([1,1.35],gap="large")
    with left:
        st.markdown('<div class="section-title">1 · Candidate resume</div>',unsafe_allow_html=True); file=st.file_uploader("PDF resume",type=["pdf"],label_visibility="collapsed");st.caption("Text-based PDF · maximum 10 MB")
        if file: st.success(f"Ready: {file.name} · {file.size / 1024:.1f} KB")
    with right:
        st.markdown('<div class="section-title">2 · Target role</div>',unsafe_allow_html=True); description=st.text_area("Job description",height=240,placeholder="Paste the complete role description, required skills, responsibilities, and outcomes…",label_visibility="collapsed")
    top_k=st.slider("Comparable profiles to retrieve",1,10,5)
    if st.button("Run candidate evaluation",type="primary"):
        if not file: st.warning("Upload a PDF resume to continue.")
        elif len(description.strip())<80: st.warning("Add a complete job description of at least 80 characters.")
        else:
            with st.spinner("Extracting evidence, calculating semantic fit, and mapping comparable profiles…"):
                try:
                    response=requests.post(f"{API_BASE}/match-resume",files={"resume":(file.name,file.getvalue(),"application/pdf")},data={"job_description":description.strip(),"top_k":str(top_k),"username":st.session_state.user},timeout=240); payload=response.json()
                    if response.ok: st.session_state.analysis=payload;rerun()
                    st.error(payload.get("detail","The evaluation could not be completed."))
                except (requests.RequestException,ValueError): st.error("The AI service is unavailable. Confirm that the API is running on port 8000.")
    if st.session_state.analysis: render_result(st.session_state.analysis)

def render_result(result: dict[str, Any]) -> None:
    score=float(result.get("compatibility_score",0));st.markdown("---");st.markdown('<div class="section-title">Evaluation brief</div>',unsafe_allow_html=True);left,right=st.columns([1.05,.95],gap="large")
    with left:
        st.markdown(f'<div class="result-hero"><div class="eyebrow">Overall alignment</div><div class="score">{score:.0f}<small>/100</small></div><p class="muted">{label(score)} · {html.escape(result.get("predicted_domain","General"))}</p></div>',unsafe_allow_html=True);a,b,c=st.columns(3);a.metric("Skills",f"{float(result.get('skill_coverage',0)):.0f}%");b.metric("Semantic fit",f"{float(result.get('semantic_score',0)):.0f}%");c.metric("Matched",len(result.get("matched_skills",[])))
    with right: st.plotly_chart(radar(result),use_container_width=True,config={"displayModeBar":False})
    a,b=st.columns(2,gap="large")
    with a: st.markdown('<div class="section-title">Evidence found</div>',unsafe_allow_html=True);chips(result.get("matched_skills",[]),"good");st.markdown('<div class="section-title">Candidate skills detected</div>',unsafe_allow_html=True);chips(result.get("resume_skills",[]))
    with b:
        st.markdown('<div class="section-title">Gaps to validate</div>',unsafe_allow_html=True);chips(result.get("missing_skills",[]),"gap");feedback=result.get("feedback",{}) or {};st.markdown('<div class="section-title">Recommended follow-up</div>',unsafe_allow_html=True);st.caption(feedback.get("summary","Use the evidence above to guide a structured interview."))
        for item in feedback.get("recommendations",[]):st.markdown(f'<div class="recommendation">{html.escape(str(item))}</div>',unsafe_allow_html=True)
    ai_brief = feedback.get("ai_brief")
    evidence = feedback.get("retrieved_evidence", [])
    st.markdown('<div class="section-title">Grounded AI assessment</div>',unsafe_allow_html=True)
    if ai_brief:
        st.success(f'Local Ollama RAG analysis · {ai_brief.get("model", "configured model")}')
        first, second = st.columns(2, gap="large")
        with first:
            st.markdown("#### Evidence highlights")
            for item in ai_brief.get("evidence_highlights", []):
                st.markdown(f"- {item}")
            st.markdown("#### Interview questions")
            for question in ai_brief.get("interview_questions", []):
                st.markdown(f"- {question}")
        with second:
            st.markdown("#### Suggested next steps")
            for item in ai_brief.get("next_steps", []):
                st.markdown(f"- {item}")
            st.caption("Generated from retrieved resume evidence and role requirements. Review before making decisions.")
    else:
        model = (feedback.get("ollama") or {}).get("model", "qwen2.5:7b")
        st.info(f"Rules-based feedback is active. To enable local RAG analysis, start Ollama and run: ollama pull {model}")
    if evidence:
        with st.expander("View retrieved resume evidence"):
            for item in evidence:
                st.markdown(f'> {item.get("text", "")}')
    ranked=result.get("ranked_resumes",[])
    if ranked:
        st.markdown('<div class="section-title">Comparable indexed profiles</div>',unsafe_allow_html=True);table=pd.DataFrame(ranked).rename(columns={"resume_id":"Profile ID","similarity_score":"Similarity","rank":"Rank"});table["Similarity"]=table["Similarity"].map(lambda v:f"{float(v)*100:.1f}%");st.dataframe(table,use_container_width=True)

def landscape() -> None:
    heading("Talent landscape", "Explore the real shape of your indexed talent pool.", "Each point is an anonymized indexed profile. Spatial proximity uses the same embedding representation used for comparable-profile retrieval.")
    data=get("/insights/talent-landscape")
    if not data or not data.get("items"): st.info("The landscape will be available when the AI engine has finished loading.");return
    df=pd.DataFrame(data["items"]);selected={x.get("resume_id") for x in (st.session_state.analysis or {}).get("ranked_resumes",[])};df["selection"]=df.resume_id.isin(selected);fig=go.Figure()
    for cluster in sorted(df.cluster.unique()):
        group=df[df.cluster==cluster];fig.add_trace(go.Scatter3d(x=group.x,y=group.y,z=group.z,mode="markers",name=f"Cluster {cluster}",text=[f"Profile {v}" for v in group.resume_id],hovertemplate="%{text}<extra></extra>",marker={"size":5,"opacity":.72}))
    focus=df[df.selection]
    if not focus.empty: fig.add_trace(go.Scatter3d(x=focus.x,y=focus.y,z=focus.z,mode="markers",name="Latest matches",text=[f"Matched profile {v}" for v in focus.resume_id],hovertemplate="%{text}<extra></extra>",marker={"size":10,"symbol":"diamond","color":"#61e7e8"}))
    fig.update_layout(height=650,margin={"l":0,"r":0,"t":25,"b":0},paper_bgcolor="rgba(0,0,0,0)",font={"color":"#cbd5e1"},legend={"orientation":"h"},scene={"xaxis":{"title":"Embedding dimension 1","backgroundcolor":"rgba(0,0,0,0)","gridcolor":"rgba(148,163,184,.18)"},"yaxis":{"title":"Embedding dimension 2","backgroundcolor":"rgba(0,0,0,0)","gridcolor":"rgba(148,163,184,.18)"},"zaxis":{"title":"Embedding dimension 3","backgroundcolor":"rgba(0,0,0,0)","gridcolor":"rgba(148,163,184,.18)"},"bgcolor":"rgba(0,0,0,0)"})
    st.plotly_chart(fig,use_container_width=True)
    st.caption(f"{data.get('total_profiles',len(df))} indexed profiles · {data.get('clusters',0)} automatically identified groups")

def history() -> None:
    heading("Analysis history", "A traceable record of your past screening work.", "Review completed evaluations, their score components, and the inferred profile group.");items=(get("/history",params={"username":st.session_state.user,"limit":100}) or {}).get("items",[])
    if not items:st.info("No evaluations have been saved for this workspace yet.");return
    df=pd.DataFrame(items).rename(columns={"created_at":"Created","filename":"Resume","compatibility_score":"Alignment","skill_coverage":"Skill evidence","semantic_score":"Semantic fit","predicted_domain":"Profile group","matched_count":"Matched","missing_count":"Gaps"});st.dataframe(df[["Created","Resume","Alignment","Skill evidence","Semantic fit","Profile group","Matched","Gaps"]],use_container_width=True)

def workspace() -> None:
    heading("Workspace", "Operational settings and safeguards.", "This environment is configured for local development. Production deployment should replace demo identity layers and protect candidate data end to end.");a,b=st.columns(2)
    with a:st.subheader("Current connection");st.code(API_BASE,language=None);st.caption("The Streamlit interface sends analysis requests to this API.")
    with b:st.subheader("Production checklist");st.markdown("- Replace demo authentication with SSO\n- Serve UI and API only over HTTPS\n- Add role-based access, audit logs, and retention controls\n- Move local SQLite history to managed PostgreSQL\n- Evaluate models for role and demographic bias")

for key,value in {"logged_in":False,"user":"","page":"Command center","analysis":None}.items():st.session_state.setdefault(key,value)
if not st.session_state.logged_in: login();st.stop()
health=get("/health");stats=get("/stats") or {"analyses":0,"average_score":0,"matched_skills":0};sidebar(health)
if st.session_state.page=="Command center":dashboard(stats,health)
elif st.session_state.page=="Evaluate candidate":evaluate()
elif st.session_state.page=="Talent landscape":landscape()
elif st.session_state.page=="Analysis history":history()
else:workspace()
