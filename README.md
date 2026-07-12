# 🧭 AI Agent Learning Pathways

A Streamlit app that builds you a personalized learning roadmap for becoming
an AI agent developer — with a chat assistant, skill assessment, course
recommendations, a weekly planner, persistent chat history, and PDF export.

## Phase 1 (this build) ✅

- Modern Streamlit UI with a custom dark theme
- Rule-based AI chat assistant (no API key required)
- Personalized learning roadmap generator (Beginner / Intermediate / Advanced)
- 10-question skill assessment quiz with topic breakdown
- Curated course recommendations across 8 topic areas
- Weekly study planner generated from your roadmap
- Persistent chat history & user profile (SQLite)
- One-click PDF export of your roadmap + weekly plan

## Quickstart

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`. A local SQLite database
(`data/app_memory.db`) is created automatically on first run to store your
chat history and profile.

## Project structure

```
ai-agent-learning-pathways/
├── app.py                     # Main Streamlit app (all pages/routing)
├── requirements.txt
├── .streamlit/
│   ├── config.toml            # Dark theme config
│   └── secrets.toml.example   # Template for Phase 2 API keys
├── data/
│   ├── courses.json           # Course recommendation dataset
│   ├── roadmap_templates.json # Roadmap milestone templates per level
│   ├── quiz_questions.json    # Skill assessment questions
│   └── app_memory.db          # SQLite DB (auto-created, gitignored)
└── utils/
    ├── memory.py               # SQLite persistence (chat, profile, plans)
    ├── ai_chat.py               # Chat response logic (Phase 1: rule-based)
    ├── roadmap.py                # Roadmap generation logic
    ├── assessment.py             # Quiz loading & scoring
    ├── planner.py                # Weekly plan builder
    ├── pdf_export.py             # PDF generation (fpdf2)
    └── theme.py                  # Dark theme CSS
```

## Phase 2 — Real AI integration (planned)

The code is already structured so Phase 2 is a drop-in upgrade:

| Feature | Phase 1 | Phase 2 |
|---|---|---|
| Chat | Rule-based knowledge base (`utils/ai_chat.py`) | IBM Granite or OpenAI API call |
| Reasoning/orchestration | Simple regex matching | LangGraph agent with tools |
| Structured memory | SQLite (`utils/memory.py`) | SQLite (kept) |
| Semantic memory | None | FAISS vector store (`VectorMemoryStub` in `memory.py`) |

To integrate:
1. Add your API key to `.streamlit/secrets.toml` (see `secrets.toml.example`).
2. Uncomment the relevant packages in `requirements.txt`.
3. Implement `get_ai_response_llm()` in `utils/ai_chat.py` (a commented stub
   is already there) and swap the call in `app.py`.
4. Implement `VectorMemoryStub.add()` / `.search()` in `utils/memory.py` using
   `sentence-transformers` + `faiss-cpu`.
5. Build the LangGraph agent graph (planner node → tool-calling node →
   responder node) and route chat messages through it.

## Phase 3 — Deployment (planned)

- **GitHub**: push this repo, keep `data/app_memory.db` and
  `.streamlit/secrets.toml` out of version control (already gitignored).
- **Streamlit Community Cloud**: connect your GitHub repo, set `app.py` as
  the entry point, add secrets in the Cloud dashboard's "Secrets" section.
- **Render**: create a new Web Service from the repo with start command
  `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.

## Notes

- No API key is required to run Phase 1 — everything works offline with the
  bundled knowledge base and datasets.
- All persistent data lives in a local SQLite file; delete
  `data/app_memory.db` to reset all history/profiles.
