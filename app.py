"""Streamlit UI for the HIS Admissions AI Assistant.

Run:  streamlit run app.py
"""
from __future__ import annotations

import streamlit as st

from assistant import config, llm
from assistant.agents import SPECIALISTS
from assistant.coordinator import OUT_OF_SCOPE, Coordinator
from assistant.escalation import list_tickets, resolve
from assistant.ingest import build_index
from assistant.language import EN, LANGUAGE_NAMES, UR

st.set_page_config(page_title="HIS Admissions Assistant", page_icon="🏛️", layout="wide")

# ---- HIS brand theme: deep teal / amber, card-style chat, distinct from the default theme ----
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu&display=swap');
:root { --his-teal: #0f4c4c; --his-amber: #d98e04; --his-cream: #fbf8f1; }
.stApp { background: var(--his-cream); }
section[data-testid="stSidebar"] { background: var(--his-teal); }
section[data-testid="stSidebar"] * { color: #eef5f3 !important; }
section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] { color: #0f4c4c !important; }
section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] * { color: #0f4c4c !important; }
/* Streamlit's default inline-code chip has a light background; without an explicit background
   override here, the !important white text rule above makes it invisible against it. */
section[data-testid="stSidebar"] code { background: rgba(255,255,255,.14) !important; }
section[data-testid="stSidebar"] .his-id { display: inline-block; font-family: Menlo, monospace;
    font-size: 0.82em; background: rgba(255,255,255,.14); padding: 1px 6px; border-radius: 4px;
    margin-top: 2px; color: #eef5f3 !important; }
.his-banner { background: linear-gradient(120deg, var(--his-teal), #1b6b6b); color: #fff;
              border-radius: 14px; padding: 22px 28px; margin-bottom: 14px; }
.his-banner h1 { margin: 0; font-size: 1.7rem; color: #fff; }
.his-banner p { margin: 6px 0 0; color: #d7ece9; font-size: 0.92rem; }
.his-pill { display:inline-block; background: var(--his-amber); color:#2a1a00; font-weight:700;
            padding: 2px 10px; border-radius: 999px; font-size: 0.72rem; margin-right:6px; }
.urdu { direction: rtl; text-align: right; font-family: 'Noto Nastaliq Urdu', 'Jameel Noori Nastaleeq', serif;
        font-size: 1.15rem; line-height: 2.3; }
.badge { display:inline-block; padding:2px 8px; border-radius:10px; font-size:0.78rem; margin-right:4px;
         border:1px solid rgba(15,76,76,.35); background:#eef5f3; color:#0f4c4c; }
div[data-testid="stChatMessage"] { border-radius: 14px; border: 1px solid #e4dcc9; }
</style>
""", unsafe_allow_html=True)

AGENT_NAMES = {k: s.name for k, s in SPECIALISTS.items()} | {OUT_OF_SCOPE: "Out of scope"}
STATUS_LABEL = {"answered": "✅ Answered and validated", "not_found": "🔎 Not in documents → escalated",
                "escalated": "⚠️ Failed validation → escalated", "out_of_scope": "🚫 Out of scope"}

EXAMPLES_BY_LANG = {
    "English": ["What is the tuition fee for BS Computer Science?",
                "What are the eligibility requirements for PhD?",
                "When is the HIS-EA held and what are the passing marks?",
                "Can I get a refund if I withdraw in the second week?"],
    "اردو": ["بی ایس کمپیوٹر سائنس کی فیس کتنی ہے؟",
             "داخلہ ٹیسٹ میں کتنے سوالات ہوتے ہیں؟",
             "ہاسٹل کی سہولت کے بارے میں بتائیں"],
    "Roman Urdu": ["BCom Hons ke liye eligibility kya hai?",
                   "mujhe need based financial aid kaise milegi?",
                   "undergraduate apply karne ki last date kya hai?"],
}


@st.cache_resource(show_spinner="Loading the HIS knowledge base into Qdrant…")
def get_coordinator() -> Coordinator:
    return Coordinator()


# ---------------- sidebar ----------------
with st.sidebar:
    st.markdown("### 🏛️ Horizon Institute")
    st.caption(config.PROJECT)
    st.markdown("#### 👥 Developed by")
    for name, sid in config.TEAM:
        st.markdown(f"**{name}**  \n<span class='his-id'>{sid}</span>", unsafe_allow_html=True)
    st.divider()
    st.markdown("#### ⚙️ Model settings")
    models = llm.list_models()
    if not models:
        st.error(f"Ollama is not reachable at {config.OLLAMA_URL}. Run `ollama serve`.")
        st.stop()
    chat_models = [m for m in models if "embed" not in m]
    config.CHAT_MODEL = st.selectbox(
        "Answering / routing model", chat_models,
        index=chat_models.index(config.CHAT_MODEL) if config.CHAT_MODEL in chat_models else 0)
    config.TRANSLATE_MODEL = st.selectbox(
        "Translation model (Urdu / Roman Urdu)", chat_models,
        index=chat_models.index(config.TRANSLATE_MODEL) if config.TRANSLATE_MODEL in chat_models else 0)
    show_trace = st.toggle("Show agent trace", value=True)

    coord = get_coordinator()
    meta = coord.store.meta
    st.divider()
    st.markdown("#### 📚 Knowledge base")
    c1, c2 = st.columns(2)
    c1.metric("Documents", meta.get("documents", "–"))
    c2.metric("Chunks", meta.get("chunks", "–"))
    st.caption(f"{meta.get('embed_model')} · built {meta.get('built_at')}")
    if st.button("🔄 Rebuild index", use_container_width=True):
        with st.spinner("Re-ingesting documents…"):
            build_index(verbose=False)
            get_coordinator.clear()
        st.rerun()

    st.divider()
    st.markdown("#### 💬 Try an example")
    lang_choice = st.radio("Language", list(EXAMPLES_BY_LANG), horizontal=True, label_visibility="collapsed")
    for q in EXAMPLES_BY_LANG[lang_choice]:
        if st.button(q, key=f"ex-{q}", use_container_width=True):
            st.session_state.pending = q


def render_text(text: str, lang: str) -> None:
    if lang == UR:
        st.markdown(f'<div class="urdu">{text}</div>', unsafe_allow_html=True)
    else:
        st.markdown(text)


def render_response(r: dict) -> None:
    render_text(r["answer"], r["language"])
    if r["language"] != EN and r["status"] == "answered":
        with st.expander("Verified English answer (source of truth)"):
            st.markdown(r["answer_en"])
            if r["translation_missing_numbers"]:
                st.warning(f"The translation dropped these figures: {r['translation_missing_numbers']}. "
                           "Rely on the English answer.")
    if r["sources"] and r["status"] == "answered":
        with st.expander(f"📄 Sources ({len(r['sources'])})"):
            for s in r["sources"]:
                st.markdown(f"**[{s['number']}] {s['title']} › {s['section']}**  \n"
                            f"`{s['source']}` · similarity {s['similarity']:.2f}")
                st.caption(s["text"][:400] + ("…" if len(s["text"]) > 400 else ""))
    if show_trace:
        with st.expander("🧭 Agent trace"):
            st.markdown(
                f"<span class='badge'>Language: {LANGUAGE_NAMES[r['language']]}</span>"
                f"<span class='badge'>{STATUS_LABEL.get(r['status'], r['status'])}</span>"
                f"<span class='badge'>Total {r['timings'].get('total', 0)} s</span>",
                unsafe_allow_html=True)
            st.markdown(f"**Query understood as:** {r['english_query']}")
            st.markdown(f"**Coordinator routed to:** {', '.join(AGENT_NAMES[a] for a in r['agents'])} "
                        f"(via {r['route_method']}: {r['route_reason']})")
            if r["validation"]:
                v = r["validation"]
                st.markdown(f"**Validation:** {'passed' if v['passed'] else 'failed'} · cited {v['cited']}"
                            + (f" · issues: {v['issues']}" if v["issues"] else ""))
            if r["ticket"]:
                st.markdown(f"**Escalation ticket:** `{r['ticket']}`")
            st.json(r["timings"], expanded=False)


# ---------------- main ----------------
tab_chat, tab_staff = st.tabs(["🎓 Ask Admissions", "🧑‍💼 Staff review queue"])

with tab_chat:
    st.markdown(f"""
    <div class="his-banner">
      <span class="his-pill">HIS Admissions AI</span>
      <h1>Horizon Institute of Sciences — Admissions Assistant</h1>
      <p>Ask in <b>English</b>, <b>اردو</b> or <b>Roman Urdu</b>. Answers come only from the official
      admissions documents and run fully on this computer through Ollama.</p>
    </div>
    """, unsafe_allow_html=True)
    st.caption("_Horizon Institute of Sciences is a fictional institution used as sample data for this class prototype._")

    st.session_state.setdefault("history", [])
    for turn in st.session_state.history:
        with st.chat_message("user"):
            render_text(turn["query"], turn["response"]["language"])
        with st.chat_message("assistant"):
            render_response(turn["response"])

    query = st.chat_input("Type your admissions question…")
    query = query or st.session_state.pop("pending", None)
    if query:
        with st.chat_message("user"):
            st.markdown(query)
        with st.chat_message("assistant"):
            with st.status("Working…", expanded=True) as status:
                try:
                    resp = coord.handle(query, progress=status.write).to_dict()
                    status.update(label=f"Done in {resp['timings'].get('total', 0)} s",
                                  state="complete", expanded=False)
                except llm.OllamaError as exc:
                    status.update(label="Ollama error", state="error")
                    st.error(str(exc))
                    st.stop()
            render_response(resp)
        st.session_state.history.append({"query": query, "response": resp})

with tab_staff:
    st.header("Human escalation queue")
    st.caption("Questions the assistant could not answer from the documents, or whose draft answer "
               "failed validation, wait here for admissions staff.")
    tickets = list_tickets()
    if not tickets:
        st.info("No escalated questions yet.")
    for t in reversed(tickets):
        icon = "🟢" if t["status"] == "resolved" else "🟠"
        with st.expander(f"{icon} [{t['id']}] {t['query']}  ·  {t['created_at']}"):
            st.markdown(f"**Language:** {LANGUAGE_NAMES.get(t['language'], t['language'])} · "
                        f"**Understood as:** {t['english_query']}")
            st.markdown(f"**Routed to:** {', '.join(AGENT_NAMES.get(a, a) for a in t['agents'])}")
            st.markdown(f"**Reason:** {t['reason']}")
            if t.get("draft_answer"):
                st.markdown("**Draft answer (blocked):**")
                st.code(t["draft_answer"], language=None)
            if t["status"] == "resolved":
                st.success(f"Staff reply: {t['staff_reply']}")
            else:
                reply = st.text_area("Staff reply", key=f"reply-{t['id']}")
                if st.button("Mark resolved", key=f"resolve-{t['id']}") and reply.strip():
                    resolve(t["id"], reply.strip())
                    st.rerun()
