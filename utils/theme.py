"""theme.py — dark theme CSS injected into the Streamlit app."""

DARK_CSS = """
<style>
:root {
    --bg-primary: #0f1117;
    --bg-secondary: #171a23;
    --bg-card: #1c2030;
    --accent: #6366f1;
    --accent-light: #818cf8;
    --text-primary: #e5e7eb;
    --text-secondary: #9ca3af;
    --border: #2a2f42;
}

.stApp {
    background-color: var(--bg-primary);
    color: var(--text-primary);
}

section[data-testid="stSidebar"] {
    background-color: var(--bg-secondary);
    border-right: 1px solid var(--border);
}

h1, h2, h3, h4 {
    color: var(--text-primary) !important;
}

p, li, span, label {
    color: var(--text-secondary);
}

.card {
    background-color: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 16px;
}

.pill {
    display: inline-block;
    background: linear-gradient(135deg, var(--accent), var(--accent-light));
    color: white;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    margin-right: 6px;
}

.stButton>button {
    background: linear-gradient(135deg, var(--accent), var(--accent-light));
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.5em 1.2em;
    font-weight: 600;
    transition: transform 0.15s ease;
}
.stButton>button:hover {
    transform: translateY(-1px);
    filter: brightness(1.08);
}

.stChatMessage {
    background-color: var(--bg-card);
    border-radius: 12px;
    border: 1px solid var(--border);
}

hr {
    border-color: var(--border);
}

.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px;
    text-align: center;
}

.metric-value {
    font-size: 28px;
    font-weight: 700;
    color: var(--accent-light);
}

.metric-label {
    font-size: 12px;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
</style>
"""
