"""
AI Agent Learning Pathways
===========================
Phase 1 Streamlit app: chat assistant, personalized roadmap, skill
assessment, course recommendations, weekly planner, chat history/memory,
PDF export, dark theme.

Run:
    streamlit run app.py
"""

import uuid
import streamlit as st

from utils import memory, ai_chat, roadmap as roadmap_lib, assessment, planner, pdf_export
from utils.theme import DARK_CSS

# ----------------------------------------------------------------------------
# Page config & theme
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Agent Learning Pathways",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(DARK_CSS, unsafe_allow_html=True)

memory.init_db()

# ----------------------------------------------------------------------------
# Session state / memory bootstrap
# ----------------------------------------------------------------------------
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

SID = st.session_state.session_id

if "chat_loaded" not in st.session_state:
    st.session_state.chat_messages = memory.get_chat_history(SID)
    st.session_state.chat_loaded = True

if "profile" not in st.session_state:
    st.session_state.profile = memory.get_profile(SID) or {
        "name": "", "level": None, "goal": "", "hours_per_week": 5,
        "quiz_score": None, "quiz_total": None,
    }

if "roadmap" not in st.session_state:
    st.session_state.roadmap = memory.get_study_plan(SID)  # reuse table for last generated roadmap

if "weekly_plan" not in st.session_state:
    st.session_state.weekly_plan = None

if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}

if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False


def persist_profile(**fields):
    st.session_state.profile.update(fields)
    memory.save_profile(SID, **st.session_state.profile)


# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🧭 AI Agent Learning Pathways")
    st.caption("Your personalized guide from zero to building AI agents.")
    st.divider()

    name_input = st.text_input("Your name", value=st.session_state.profile.get("name") or "")
    if name_input != st.session_state.profile.get("name"):
        persist_profile(name=name_input)

    st.markdown("### Profile")
    profile = st.session_state.profile
    if profile.get("level"):
        st.markdown(f"<span class='pill'>{profile['level']}</span>", unsafe_allow_html=True)
    if profile.get("quiz_score") is not None:
        st.caption(f"Last quiz: {profile['quiz_score']}/{profile['quiz_total']}")

    st.divider()
    page = st.radio(
        "Navigate",
        ["💬 AI Chat", "🧭 Learning Roadmap", "🧪 Skill Assessment",
         "📚 Course Recommendations", "🗓️ Weekly Planner", "📄 Export & History"],
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("Phase 2 (coming soon): IBM Granite / OpenAI LLM, LangGraph agent, "
               "SQLite + FAISS hybrid memory.")
    st.caption("Phase 3: Deploy to GitHub, Streamlit Cloud, Render.")

# ----------------------------------------------------------------------------
# Page: AI Chat
# ----------------------------------------------------------------------------
if page == "💬 AI Chat":
    st.title("💬 AI Learning Assistant")
    st.caption("Ask about AI agents, RAG, LLMs, prompt engineering, or your learning path. "
               "(Phase 1 uses a built-in knowledge base — Phase 2 swaps in a real LLM.)")

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("Type your question…")
    if user_input:
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        memory.save_message(SID, "user", user_input)
        with st.chat_message("user"):
            st.markdown(user_input)

        response = ai_chat.get_ai_response(
            st.session_state.chat_messages, user_input, st.session_state.profile
        )
        st.session_state.chat_messages.append({"role": "assistant", "content": response})
        memory.save_message(SID, "assistant", response)
        with st.chat_message("assistant"):
            st.markdown(response)

    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("🗑️ Clear chat"):
            memory.clear_chat_history(SID)
            st.session_state.chat_messages = []
            st.rerun()

# ----------------------------------------------------------------------------
# Page: Learning Roadmap
# ----------------------------------------------------------------------------
elif page == "🧭 Learning Roadmap":
    st.title("🧭 Personalized Learning Roadmap")
    st.caption("Tell me where you're starting from and how much time you have each week.")

    with st.form("roadmap_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            suggested = None
            if profile.get("quiz_total"):
                suggested = roadmap_lib.suggest_level_from_quiz(profile["quiz_score"], profile["quiz_total"])
            level = st.selectbox(
                "Current level",
                ["Beginner", "Intermediate", "Advanced"],
                index=["Beginner", "Intermediate", "Advanced"].index(suggested) if suggested else 0,
            )
        with c2:
            hours = st.slider("Hours available per week", 1, 20, value=profile.get("hours_per_week") or 5)
        with c3:
            all_topics = list(roadmap_lib.load_courses().keys())
            focus = st.multiselect("Bonus focus areas (optional)", all_topics)

        goal_text = st.text_input("Your specific goal (optional)",
                                   placeholder="e.g. Build a customer-support AI agent for my startup")
        submitted = st.form_submit_button("✨ Generate My Roadmap")

    if submitted:
        rm = roadmap_lib.generate_roadmap(level, hours_per_week=hours, focus_topics=focus)
        st.session_state.roadmap = rm
        memory.save_study_plan(SID, rm)
        persist_profile(level=level, hours_per_week=hours, goal=goal_text)
        st.success("Roadmap generated! Scroll down to see it, or check the Weekly Planner tab.")

    rm = st.session_state.roadmap
    if rm:
        st.divider()
        st.subheader(f"Goal: {rm['goal']}")
        mcol1, mcol2, mcol3 = st.columns(3)
        mcol1.markdown(f"<div class='metric-card'><div class='metric-value'>{rm['duration_weeks']}</div>"
                        f"<div class='metric-label'>Weeks</div></div>", unsafe_allow_html=True)
        mcol2.markdown(f"<div class='metric-card'><div class='metric-value'>{rm['hours_per_week']}</div>"
                        f"<div class='metric-label'>Hrs / Week</div></div>", unsafe_allow_html=True)
        mcol3.markdown(f"<div class='metric-card'><div class='metric-value'>{len(rm['milestones'])}</div>"
                        f"<div class='metric-label'>Milestones</div></div>", unsafe_allow_html=True)
        st.write("")

        for i, m in enumerate(rm["milestones"], start=1):
            with st.container():
                st.markdown(f"""
                <div class='card'>
                    <span class='pill'>Weeks {m['weeks']}</span>
                    <h4 style="margin-top:8px;">{i}. {m['phase']}</h4>
                    <p><b>Topics:</b> {', '.join(m['topics'])}</p>
                    <p><i>Outcome:</i> {m['outcome']}</p>
                </div>
                """, unsafe_allow_html=True)
                if m.get("courses"):
                    with st.expander(f"📚 Recommended courses for '{m['phase']}'"):
                        for c in m["courses"]:
                            st.markdown(f"- **[{c['title']}]({c['url']})** — {c['provider']} "
                                        f"· {c['level']} · ~{c['hours']}h")
    else:
        st.info("Fill out the form above to generate your personalized roadmap.")

# ----------------------------------------------------------------------------
# Page: Skill Assessment
# ----------------------------------------------------------------------------
elif page == "🧪 Skill Assessment":
    st.title("🧪 Skill Assessment")
    st.caption("A quick quiz to calibrate your roadmap difficulty.")

    questions = assessment.load_quiz_questions()

    with st.form("quiz_form"):
        for q in questions:
            st.markdown(f"**{q['id']}. {q['question']}**  \n*Topic: {q['topic']}*")
            choice = st.radio(
                label=" ", options=q["options"], key=f"q_{q['id']}",
                index=None, label_visibility="collapsed",
            )
            st.session_state.quiz_answers[q["id"]] = choice
            st.write("")
        quiz_submit = st.form_submit_button("✅ Submit Assessment")

    if quiz_submit:
        result = assessment.score_quiz(questions, st.session_state.quiz_answers)
        st.session_state.quiz_submitted = True
        persist_profile(quiz_score=result["correct"], quiz_total=result["total"])

        st.success(f"You scored **{result['correct']}/{result['total']}** ({result['percentage']}%)")
        suggested_level = roadmap_lib.suggest_level_from_quiz(result["correct"], result["total"])
        st.info(f"Based on your score, we suggest starting at the **{suggested_level}** level "
                f"in the Learning Roadmap tab.")

        st.markdown("#### Breakdown by topic")
        for topic, stats in result["topic_breakdown"].items():
            pct = round(stats["correct"] / stats["total"] * 100) if stats["total"] else 0
            st.progress(pct / 100, text=f"{topic}: {stats['correct']}/{stats['total']} ({pct}%)")

# ----------------------------------------------------------------------------
# Page: Course Recommendations
# ----------------------------------------------------------------------------
elif page == "📚 Course Recommendations":
    st.title("📚 Course Recommendations")
    st.caption("Curated courses across the full AI agent stack.")

    courses = roadmap_lib.load_courses()
    topic_filter = st.selectbox("Filter by topic", ["All"] + list(courses.keys()))
    level_filter = st.multiselect("Filter by level", ["Beginner", "Intermediate", "Advanced"],
                                   default=["Beginner", "Intermediate", "Advanced"])

    topics_to_show = courses.keys() if topic_filter == "All" else [topic_filter]
    for topic in topics_to_show:
        entries = [c for c in courses[topic] if c["level"] in level_filter]
        if not entries:
            continue
        st.subheader(topic)
        cols = st.columns(min(3, len(entries)))
        for i, c in enumerate(entries):
            with cols[i % len(cols)]:
                st.markdown(f"""
                <div class='card'>
                    <span class='pill'>{c['level']}</span>
                    <h5 style="margin-top:8px;">{c['title']}</h5>
                    <p>{c['provider']} · ~{c['hours']}h</p>
                    <a href="{c['url']}" target="_blank">Open course ↗</a>
                </div>
                """, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Page: Weekly Planner
# ----------------------------------------------------------------------------
elif page == "🗓️ Weekly Planner":
    st.title("🗓️ Weekly Study Planner")

    if not st.session_state.roadmap:
        st.warning("Generate a roadmap first in the 🧭 Learning Roadmap tab.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            days_per_week = st.slider("Study days per week", 1, 7, 5)
        with c2:
            hours_per_session = st.slider("Hours per study session", 0.5, 4.0, 1.0, step=0.5)

        if st.button("📅 Generate Weekly Plan"):
            plan = planner.generate_weekly_plan(
                st.session_state.roadmap, days_per_week=days_per_week,
                hours_per_session=hours_per_session,
            )
            st.session_state.weekly_plan = plan

        if st.session_state.weekly_plan:
            for w in st.session_state.weekly_plan:
                with st.expander(f"Week {w['week']}: {w['phase']}", expanded=(w["week"] == 1)):
                    st.caption(w["outcome"])
                    for s in w["sessions"]:
                        st.markdown(f"- **{s['day']}** — {s['task']} ({s['hours']}h)")

# ----------------------------------------------------------------------------
# Page: Export & History
# ----------------------------------------------------------------------------
elif page == "📄 Export & History":
    st.title("📄 Export & Chat History")

    st.subheader("Export your roadmap as PDF")
    if not st.session_state.roadmap:
        st.warning("Generate a roadmap first in the 🧭 Learning Roadmap tab.")
    else:
        if st.button("📄 Build PDF"):
            pdf_bytes = pdf_export.build_roadmap_pdf(
                st.session_state.profile, st.session_state.roadmap, st.session_state.weekly_plan
            )
            st.session_state["pdf_bytes"] = pdf_bytes
            st.success("PDF ready — click below to download.")

        if st.session_state.get("pdf_bytes"):
            st.download_button(
                "⬇️ Download Roadmap PDF",
                data=st.session_state["pdf_bytes"],
                file_name="ai_agent_learning_roadmap.pdf",
                mime="application/pdf",
            )

    st.divider()
    st.subheader("Full chat history")
    history = memory.get_chat_history(SID)
    if not history:
        st.caption("No chat history yet — start a conversation in the AI Chat tab.")
    else:
        for msg in history:
            role_label = "🧑 You" if msg["role"] == "user" else "🤖 Assistant"
            st.markdown(f"**{role_label}** · _{msg['created_at'][:19].replace('T', ' ')}_")
            st.markdown(f"> {msg['content']}")
        if st.button("🗑️ Clear full history"):
            memory.clear_chat_history(SID)
            st.session_state.chat_messages = []
            st.rerun()
