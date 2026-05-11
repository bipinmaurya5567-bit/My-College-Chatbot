import os
import time
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import TextLoader

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


# UI / branding
APP_TITLE = "SJCEM Assistant"
APP_SUBTITLE = "Your 24/7 College Guide"
PRIMARY_BLUE = "#1E3A8A"

# Local knowledge base
DATA_PATH = Path(__file__).parent / "data" / "college_info.txt"


def _inject_css() -> None:
    st.markdown(
        f"""
        <style>
          :root {{
            --bg-deep: #0A0F1E;
            --bg-mid: #111936;
            --card-border: rgba(120, 168, 255, 0.24);
            --text-main: #EAF0FF;
            --text-soft: #AFC2F3;
            --user-bg: linear-gradient(135deg, #1E3A8A 0%, #274AC0 100%);
            --bot-bg: linear-gradient(135deg, #1B2B58 0%, #223A79 100%);
          }}

          /* Page + subtle particle effect */
          .stApp {{
            background:
              radial-gradient(circle at 10% 10%, rgba(87, 131, 255, 0.16) 0, transparent 30%),
              radial-gradient(circle at 85% 15%, rgba(71, 196, 255, 0.12) 0, transparent 30%),
              radial-gradient(circle at 40% 80%, rgba(134, 112, 255, 0.14) 0, transparent 30%),
              linear-gradient(180deg, var(--bg-mid) 0%, var(--bg-deep) 100%);
            color: var(--text-main);
          }}
          .stApp::before {{
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            background-image:
              radial-gradient(2px 2px at 20% 30%, rgba(255,255,255,0.35), transparent 60%),
              radial-gradient(2px 2px at 70% 20%, rgba(255,255,255,0.25), transparent 60%),
              radial-gradient(1.5px 1.5px at 60% 70%, rgba(178,208,255,0.35), transparent 60%),
              radial-gradient(1.5px 1.5px at 35% 85%, rgba(178,208,255,0.25), transparent 60%);
            animation: floatStars 14s linear infinite;
            opacity: 0.7;
          }}
          @keyframes floatStars {{
            0% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-8px); }}
            100% {{ transform: translateY(0px); }}
          }}

          /* Header */
          .sjcem-header {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 12px 14px;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(27, 45, 99, 0.92) 0%, rgba(16, 28, 63, 0.88) 100%);
            border: 1px solid var(--card-border);
            box-shadow: 0 0 26px rgba(78, 141, 255, 0.28), inset 0 0 12px rgba(122, 167, 255, 0.16);
            margin-bottom: 12px;
            position: relative;
            z-index: 1;
          }}
          .sjcem-logo {{
            width: 50px;
            height: 50px;
            border-radius: 16px;
            background: linear-gradient(135deg, #1F4AE0 0%, #2B7BFF 100%);
            color: #FFFFFF;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            letter-spacing: 0.6px;
            font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial;
            box-shadow: 0 8px 18px rgba(43, 123, 255, 0.45);
          }}
          .sjcem-title {{
            margin: 0;
            padding: 0;
            color: #F4F8FF;
            font-size: 23px;
            font-weight: 800;
            line-height: 1.1;
            font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial;
            text-shadow: 0 0 14px rgba(94, 155, 255, 0.45);
          }}
          .sjcem-subtitle {{
            margin: 2px 0 0 0;
            padding: 0;
            color: var(--text-soft);
            font-size: 14px;
            font-weight: 600;
            font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial;
          }}

          /* Chat bubbles */
          .chat-wrap {{
            display: flex;
            flex-direction: column;
            gap: 12px;
            margin-top: 6px;
            position: relative;
            z-index: 1;
          }}
          .msg-row {{
            display: flex;
            align-items: flex-end;
            gap: 8px;
            animation: fadeSlideIn 0.35s ease-out both;
          }}
          .msg-row.user {{
            justify-content: flex-end;
          }}
          .msg-row.bot {{
            justify-content: flex-start;
          }}
          .avatar {{
            width: 30px;
            height: 30px;
            border-radius: 999px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
            border: 1px solid rgba(164, 195, 255, 0.35);
            background: rgba(22, 35, 75, 0.95);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
          }}
          .msg {{
            max-width: 84%;
            padding: 11px 14px;
            border-radius: 18px;
            font-size: 15px;
            line-height: 1.45;
            white-space: pre-wrap;
            word-wrap: break-word;
            border: 1px solid var(--card-border);
            box-shadow: 0 10px 26px rgba(5, 10, 24, 0.45);
            font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial;
          }}
          .msg.user {{
            margin-left: auto;
            background: var(--user-bg);
            color: #F8FBFF;
            border-bottom-right-radius: 8px;
          }}
          .msg.bot {{
            margin-right: auto;
            background: var(--bot-bg);
            color: #EAF1FF;
            border-bottom-left-radius: 8px;
          }}
          .typing-dots {{
            display: inline-flex;
            align-items: center;
            gap: 5px;
          }}
          .typing-dots span {{
            width: 7px;
            height: 7px;
            border-radius: 999px;
            background: #BFD2FF;
            opacity: 0.55;
            animation: blink 1.2s infinite;
          }}
          .typing-dots span:nth-child(2) {{
            animation-delay: 0.2s;
          }}
          .typing-dots span:nth-child(3) {{
            animation-delay: 0.4s;
          }}
          @keyframes blink {{
            0%, 80%, 100% {{ transform: translateY(0); opacity: 0.35; }}
            40% {{ transform: translateY(-3px); opacity: 1; }}
          }}
          @keyframes fadeSlideIn {{
            from {{ opacity: 0; transform: translateY(6px); }}
            to {{ opacity: 1; transform: translateY(0); }}
          }}

          /* Suggested question buttons */
          div.stButton > button {{
            border-radius: 999px !important;
            border: 1px solid rgba(131, 173, 255, 0.45) !important;
            background: linear-gradient(135deg, rgba(43, 90, 224, 0.35) 0%, rgba(77, 123, 255, 0.2) 100%) !important;
            color: #E9F1FF !important;
            font-weight: 700 !important;
            box-shadow: 0 6px 18px rgba(11, 21, 55, 0.45) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease !important;
          }}
          div.stButton > button:hover {{
            border-color: rgba(142, 197, 255, 0.8) !important;
            transform: translateY(-1px) !important;
            box-shadow: 0 10px 24px rgba(36, 76, 196, 0.45) !important;
          }}

          /* Chat input style */
          div[data-testid="stChatInput"] {{
            background: rgba(15, 24, 52, 0.9);
            border: 1px solid rgba(129, 173, 255, 0.4);
            border-radius: 16px;
            padding: 2px 8px;
            box-shadow: 0 8px 22px rgba(6, 12, 30, 0.52);
          }}
          div[data-testid="stChatInput"] input {{
            color: #EAF1FF !important;
          }}
          div[data-testid="stChatInput"] input::placeholder {{
            color: #8FA8DE !important;
          }}
          div[data-testid="stChatInput"] button {{
            border-radius: 999px !important;
            border: 1px solid rgba(129, 173, 255, 0.6) !important;
            background: linear-gradient(135deg, #2959E0 0%, #3D7BFF 100%) !important;
            color: white !important;
          }}

          /* Sidebar */
          section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(10, 15, 30, 0.96) 0%, rgba(17, 25, 54, 0.96) 100%);
            border-right: 1px solid rgba(129, 173, 255, 0.2);
          }}

          /* Footer */
          .sjcem-footer {{
            margin-top: 18px;
            padding-top: 12px;
            border-top: 1px solid rgba(129, 173, 255, 0.25);
            color: #AFC2F3;
            font-weight: 700;
            font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial;
            position: relative;
            z-index: 1;
          }}

          /* Mobile */
          @media (max-width: 640px) {{
            .msg {{ max-width: 92%; font-size: 14px; }}
            .sjcem-title {{ font-size: 20px; }}
            .sjcem-logo {{ width: 44px; height: 44px; }}
            .avatar {{ width: 26px; height: 26px; font-size: 12px; }}
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_header() -> None:
    st.markdown(
        f"""
        <div class="sjcem-header">
          <div class="sjcem-logo">SJ</div>
          <div>
            <div class="sjcem-title">{APP_TITLE}</div>
            <div class="sjcem-subtitle">{APP_SUBTITLE}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_message(role: str, content: str) -> None:
    cls = "user" if role == "user" else "bot"
    avatar = "👤" if role == "user" else "🎓"
    if role == "user":
        html = (
            f'<div class="msg-row user">'
            f'<div class="msg {cls}">{content}</div>'
            f'<div class="avatar">{avatar}</div>'
            f"</div>"
        )
    else:
        html = (
            f'<div class="msg-row bot">'
            f'<div class="avatar">{avatar}</div>'
            f'<div class="msg {cls}">{content}</div>'
            f"</div>"
        )
    st.markdown(html, unsafe_allow_html=True)


def _load_documents() -> list[Document]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing knowledge base file: {DATA_PATH}")

    loader = TextLoader(str(DATA_PATH), encoding="utf-8")
    docs = loader.load()
    return docs


def _load_raw_context() -> str:
    docs = _load_documents()
    return "\n\n".join(d.page_content for d in docs)


def _build_groq_chain():
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are the official college assistant chatbot for St. John College of Engineering & Management (SJCEM), Palghar, Maharashtra.\n"
                "Answer ONLY using the provided context. If the answer is not in the context, say you are not sure and share the most relevant official email or phone from context.\n"
                "Be concise, accurate, and student-friendly. Use bullet points for fees/schedules/timings.\n",
            ),
            ("human", "CONTEXT:\n{context}\n\nQUESTION:\n{question}\n\nANSWER:"),
        ]
    )

    context = _load_raw_context()

    def answer(question: str) -> str:
        if not client:
            raise RuntimeError("Missing GROQ_API_KEY in .env")
        messages = prompt.format_messages(context=context, question=question)
        role_map = {"human": "user", "ai": "assistant", "system": "system"}
        groq_messages = [{"role": role_map.get(m.type, "user"), "content": m.content} for m in messages]
        resp = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            temperature=0.2,
            messages=groq_messages,
        )
        return (resp.choices[0].message.content or "").strip()

    return answer


def _build_local_fallback_chain():
    # Fallback mode: no external API key required.
    # It performs a lightweight keyword match on the college context so
    # the app still responds instead of failing hard.
    context = _load_raw_context()
    lines = [line.strip() for line in context.splitlines() if line.strip()]

    fees_lines = [l for l in lines if "Rs." in l or "fees" in l.lower() or "fee" in l.lower()]
    exam_lines = [l for l in lines if "exam" in l.lower() or "result" in l.lower()]
    timing_lines = [l for l in lines if "hours" in l.lower() or "library:" in l.lower() or "office:" in l.lower() or "canteen:" in l.lower()]
    admission_lines = [l for l in lines if "admission" in l.lower() or "entrance" in l.lower() or "merit" in l.lower() or "deadline" in l.lower() or "forms available" in l.lower()]
    hostel_lines = [l for l in lines if "hostel" in l.lower() or "wifi" in l.lower() or "laundry" in l.lower()]
    contact_lines = [l for l in lines if "@" in l or "02525" in l]

    def answer(question: str) -> str:
        q = question.lower()
        if any(k in q for k in ["fee", "fees", "cost"]):
            best = fees_lines[:8]
        elif any(k in q for k in ["exam", "result", "backlog", "schedule"]):
            best = exam_lines[:8]
        elif any(k in q for k in ["timing", "time", "hours", "library", "office", "canteen"]):
            best = timing_lines[:8]
        elif any(k in q for k in ["admission", "apply", "entrance", "mht-cet", "jee", "merit", "deadline"]):
            best = admission_lines[:8]
        elif any(k in q for k in ["hostel", "boys hostel", "girls hostel", "wifi", "laundry"]):
            best = hostel_lines[:8]
        elif any(k in q for k in ["contact", "email", "phone", "helpdesk", "principal"]):
            best = contact_lines[:8]
        else:
            best = []

        if best:
            return (
                "I am using local fallback mode (no API key configured), so here is the most relevant college information:\n\n"
                + "\n".join(f"- {line}" for line in best)
                + "\n\nFor more conversational answers, set `GOOGLE_API_KEY` or `GROQ_API_KEY` (or use the sidebar API key input)."
            )

        return (
            "I could not find an exact match in the college knowledge base.\n"
            "Please ask about fees, exams, admissions, timings, hostel, or contacts.\n\n"
            "Helpdesk: help@sjcem.edu.in | Admission Office: 02525-123456"
        )

    return answer


def _ensure_session_state() -> None:
    st.session_state.setdefault(
        "messages",
        [
            {
                "role": "assistant",
                "content": "Hi! I’m the SJCEM Assistant. Ask me about fees, admissions, exams, hostel, timings, or contacts.",
            }
        ],
    )
    st.session_state.setdefault("pending_input", "")


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="🎓", layout="centered")
    _inject_css()
    _ensure_session_state()

    _render_header()

    top_left, top_right = st.columns([0.75, 0.25], vertical_alignment="center")
    with top_right:
        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": "Chat cleared. How can I help you today?",
                }
            ]
            st.session_state.pending_input = ""
            st.rerun()

    # Suggested questions
    st.markdown("**Suggested questions**")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("💰 What are the fees?", use_container_width=True):
            st.session_state.pending_input = "What are the fees for B.Tech and hostel/library?"
            st.rerun()
    with c2:
        if st.button("🗓️ When are exams?", use_container_width=True):
            st.session_state.pending_input = "When are the mid sem, end sem, results and backlog exams?"
            st.rerun()
    with c3:
        if st.button("📝 How to apply?", use_container_width=True):
            st.session_state.pending_input = "How does the admission process work and what are the key dates?"
            st.rerun()
    with c4:
        if st.button("🏠 Hostel info?", use_container_width=True):
            st.session_state.pending_input = "Tell me hostel details, fees, facilities and contact."
            st.rerun()

    st.markdown("---")

    # Render chat history
    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        _render_message("user" if msg["role"] == "user" else "assistant", msg["content"])
    st.markdown("</div>", unsafe_allow_html=True)

    if not GROQ_API_KEY:
        st.warning(
            "GROQ API key not found. Add `GROQ_API_KEY` in `.env` and restart app."
        )

    user_text = st.chat_input("Type your question…")
    if not user_text:
        user_text = (st.session_state.pending_input or "").strip()
        st.session_state.pending_input = ""

    if user_text:
        st.session_state.messages.append({"role": "user", "content": user_text})

        typing = st.empty()
        typing.markdown(
            '<div class="msg-row bot"><div class="avatar">🎓</div><div class="msg bot"><span class="typing-dots"><span></span><span></span><span></span></span></div></div>',
            unsafe_allow_html=True,
        )

        try:
            if GROQ_API_KEY:
                chain = _build_groq_chain()
            else:
                chain = _build_local_fallback_chain()
            answer = chain(user_text)

            if not answer:
                answer = (
                    "I couldn't generate an answer right now. Please try again, or contact `help@sjcem.edu.in`."
                )

        except Exception as e:
            answer = (
                "Sorry—something went wrong while answering.\n\n"
                f"Error: `{type(e).__name__}`\n\n"
                "If this keeps happening, verify your API key (`GOOGLE_API_KEY` or `GROQ_API_KEY`) and internet connection."
            )

        # Small delay for a nicer typing feel (optional)
        time.sleep(0.2)
        typing.empty()

        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()

    st.markdown(
        '<div class="sjcem-footer">St. John College of Engineering &amp; Management, Palghar</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()

