"""
ai_chat.py
----------
Phase 1: a rule-based / templated "AI" chat responder that is genuinely
useful for AI-agent-learning questions without needing any API key.

Phase 2 hook: replace the body of `get_ai_response()` with a real call to
IBM Granite / OpenAI / an LLM of choice. Keep the function signature the
same (history in, string out) and everything else in the app keeps working.
Example Phase 2 stub is included at the bottom, commented out.
"""

import random
import re

GREETINGS = ["hi", "hello", "hey", "yo", "sup", "hii", "hola"]

KNOWLEDGE_BASE = {
    r"\bagent[s]?\b": (
        "An **AI agent** is a system that uses an LLM as a reasoning engine to decide "
        "which actions to take — calling tools, querying data, or talking to other agents — "
        "rather than just generating text. Frameworks like LangGraph, crewAI, and AutoGen "
        "help you orchestrate these decision loops. Want me to add an 'AI Agents' milestone "
        "to your roadmap?"
    ),
    r"\brag\b|retrieval.augmented": (
        "**RAG (Retrieval-Augmented Generation)** grounds an LLM's answers in your own data. "
        "You embed documents into vectors, store them (e.g. in FAISS), retrieve the most "
        "relevant chunks for a query, and feed them to the LLM as context. It's the backbone "
        "of most production AI agents that need up-to-date or private knowledge."
    ),
    r"\bvector\b|\bembedding": (
        "**Embeddings** turn text into numeric vectors so that semantically similar text ends "
        "up close together in vector space. A **vector database** (FAISS, Pinecone, Chroma) "
        "lets you search millions of embeddings quickly — this is what gives agents 'memory' "
        "beyond a single conversation."
    ),
    r"\blanggraph\b": (
        "**LangGraph** models an agent as a graph of nodes (steps) and edges (transitions), "
        "which makes it easier to build agents with loops, retries, and multiple decision paths "
        "than a simple linear chain. It's on your roadmap under the 'Agent Frameworks' milestone."
    ),
    r"\bprompt engineering\b|\bprompting\b": (
        "**Prompt engineering** is the practice of designing inputs that reliably get useful "
        "output from an LLM: being specific, giving examples (few-shot), asking for step-by-step "
        "reasoning, and specifying output format. It's a fast, cheap way to improve agent quality "
        "before reaching for fine-tuning."
    ),
    r"\bfine.?tun": (
        "**Fine-tuning** adjusts a pretrained model's weights on your own examples. It's more "
        "expensive and slower to iterate on than prompting or RAG, so most agent builders start "
        "with prompting + RAG and only fine-tune once they've validated the use case."
    ),
    r"\bmath\b|\blinear algebra\b|\bstatistic": (
        "For AI you mostly need: linear algebra (vectors, matrices, dot products), basic "
        "probability & statistics (distributions, expectation), and calculus intuition "
        "(gradients). You don't need to be a mathematician — just comfortable enough to read "
        "papers and understand *why* an algorithm works."
    ),
    r"\bpython\b": (
        "Python is the default language for AI work because of its huge ecosystem "
        "(NumPy, PyTorch, LangChain, Streamlit...). If you're new, focus on: functions, "
        "data structures (lists/dicts), classes, and reading tracebacks — that's 80% of "
        "what you need before touching ML libraries."
    ),
    r"\broadmap\b|\bplan\b|\bwhere.*start\b|\bhow.*start\b": (
        "Head to the **Learning Roadmap** tab and tell me your current level — I'll generate "
        "a personalized, week-by-week roadmap with course recommendations tied to each milestone."
    ),
    r"\bassessment\b|\bquiz\b|\btest my\b": (
        "Try the **Skill Assessment** tab! A quick quiz across Python, math, ML, LLMs, and "
        "agents will help me calibrate your roadmap to the right difficulty."
    ),
}

FALLBACKS = [
    "Good question. Could you tell me a bit more — are you asking about the *concepts* "
    "(like RAG, agents, embeddings) or about *planning your learning path*?",
    "I want to give you a useful answer here rather than a generic one — could you rephrase "
    "that, or check out the Roadmap / Skill Assessment tabs which might have what you need?",
    "I'm not fully sure I caught that. Try asking about topics like AI agents, RAG, "
    "prompt engineering, LangGraph, or your personal learning roadmap.",
]


def _match_knowledge_base(text: str):
    text_lower = text.lower()
    for pattern, response in KNOWLEDGE_BASE.items():
        if re.search(pattern, text_lower):
            return response
    return None


def get_ai_response(history: list, user_message: str, profile: dict | None = None) -> str:
    """
    Phase 1 rule-based responder.

    Args:
        history: list of {"role": "user"|"assistant", "content": str}
        user_message: the latest user message
        profile: optional dict with keys like name, level, goal

    Returns:
        str response
    """
    text = user_message.strip()
    text_lower = text.lower()

    if not text:
        return "I didn't catch that — could you type your question again?"

    if any(text_lower == g or text_lower.startswith(g + " ") for g in GREETINGS):
        name = f", {profile['name']}" if profile and profile.get("name") else ""
        return (
            f"Hey there{name}! 👋 I'm your AI Agent Learning Assistant. Ask me about AI agents, "
            "RAG, LLMs, prompt engineering, or say 'help me plan my roadmap' to get started."
        )

    if "thank" in text_lower:
        return "You're welcome! Keep the momentum going 🚀 — anything else you want to dig into?"

    kb_response = _match_knowledge_base(text)
    if kb_response:
        return kb_response

    return random.choice(FALLBACKS)


# ---------------------------------------------------------------------------
# Phase 2 example (kept inactive on purpose — requires an API key at runtime):
#
# import anthropic
# def get_ai_response_llm(history, user_message, api_key, model="claude-sonnet-4-6"):
#     client = anthropic.Anthropic(api_key=api_key)
#     messages = [{"role": h["role"], "content": h["content"]} for h in history]
#     messages.append({"role": "user", "content": user_message})
#     resp = client.messages.create(model=model, max_tokens=1000, messages=messages)
#     return "".join(block.text for block in resp.content if block.type == "text")
# ---------------------------------------------------------------------------
