import os
import mimetypes
import textwrap
from datetime import datetime, timezone, timedelta

import streamlit as st
from google import genai
from google.genai import types, errors

# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================
PROJECT_TITLE = "Thinkorithm"
COLLEGE_INFO = "College Project by Shankar Shirahatti, CSE, SSCE"
MODEL = "gemini-3.1-flash-lite"
MAX_MESSAGES_PER_VISITOR = 15
MAX_FILE_MB = 10
MAX_FILES_PER_MESSAGE = 4
IST = timezone(timedelta(hours=5, minutes=30))

SYSTEM_PROMPT = (
    "You are a friendly, knowledgeable AI assistant that answers questions on any "
    "topic: studies, science, math, coding, history, career advice, current events "
    "and everyday life. You can also look at photos, read PDFs and text files that "
    "the user shares, and answer questions about them. Give clear, accurate, "
    "well-organized answers. Explain step by step when it helps. Reply in the same "
    "language the user writes in. If you are not sure about something, say so "
    "honestly. For medical, legal or financial questions, give helpful general "
    "information and suggest consulting a professional for personal decisions."
)

EXAMPLES = [
    ("📚", "Explain machine learning in simple words"),
    ("💻", "Help me write a Python program to sort a list"),
    ("🌍", "What are the latest technology news today?"),
    ("🎯", "Give me tips to prepare for placements"),
]

# =====================================================
# 2. PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title=PROJECT_TITLE,
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="auto",
)

# =====================================================
# 3. CUSTOM CSS - WARM MINIMALIST THEME
# =====================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

    .stApp {
        background-color: #F7F5F0;
        color: #34332F;
        font-family: 'DM Sans', sans-serif;
    }
    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    #MainMenu, footer { visibility: hidden; }
    header[data-testid="stHeader"] { background: transparent; }
    .stDeployButton { display: none !important; }

    h1, h2, h3, p, label { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { color: #34332F !important; }

    section[data-testid="stSidebar"] {
        background-color: #EEEAE1;
        border-right: 1px solid #E2DCCE;
    }
    section[data-testid="stSidebar"] > div { padding-top: 2rem; }

    .side-brand, .main-brand {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .side-brand { margin-bottom: 8px; }
    .side-logo, .main-logo {
        background: #80694F;
        color: #FFFFFF !important;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
    }
    .side-logo {
        width: 43px;
        height: 43px;
        border-radius: 13px;
        font-size: 23px;
    }
    .side-name {
        font-size: 22px;
        font-weight: 800;
        color: #38352F !important;
        letter-spacing: -0.8px;
    }
    .side-subtitle {
        font-size: 11px;
        color: #766F63 !important;
        margin-top: 2px;
    }
    .main-brand { margin-bottom: 25px; }
    .main-logo {
        width: 45px;
        height: 45px;
        border-radius: 14px;
        font-size: 25px;
    }
    .brand-title {
        font-size: 25px;
        font-weight: 800;
        color: #38352F !important;
        letter-spacing: -1px;
    }
    .brand-subtitle { font-size: 12px; color: #766F63 !important; }

    .welcome-card {
        background: linear-gradient(125deg, #F0E9DD, #E9DFD0);
        border: 1px solid #E2D7C7;
        border-radius: 22px;
        padding: 38px 35px;
        margin-bottom: 28px;
        box-shadow: 0 5px 20px rgba(75, 62, 45, 0.04);
    }
    .welcome-label {
        color: #80694F !important;
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 13px;
    }
    .welcome-heading {
        color: #34332F !important;
        font-family: 'Playfair Display', serif;
        font-size: clamp(30px, 4vw, 43px);
        line-height: 1.25;
        font-weight: 700;
        margin-bottom: 12px;
    }
    .welcome-description {
        color: #625B50 !important;
        font-size: 15px;
        line-height: 1.8;
        max-width: 620px;
    }
    .section-heading {
        color: #49443B !important;
        font-size: 17px;
        font-weight: 700;
        margin: 25px 0 13px 0;
    }

    .stButton > button {
        background: #FFFFFF;
        color: #49443B !important;
        border: 1px solid #E6DFD3;
        border-radius: 13px;
        min-height: 62px;
        font-family: 'DM Sans', sans-serif;
        font-size: 13px;
        font-weight: 500;
        text-align: left;
        padding: 12px 15px;
        box-shadow: 0 2px 7px rgba(60, 50, 35, 0.03);
    }
    .stButton > button:hover {
        background: #F1E9DC;
        color: #72583F !important;
        border-color: #C9B59B;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background: #80694F;
        color: #FFFFFF !important;
        border: none;
        text-align: center;
        min-height: 45px;
        font-weight: 600;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: #6D5740;
        color: #FFFFFF !important;
    }

    [data-testid="stChatMessage"] {
        background: #FFFFFF;
        border: 1px solid #E9E3D9;
        border-radius: 17px;
        padding: 17px;
        margin-bottom: 13px;
        box-shadow: 0 3px 12px rgba(50, 42, 30, 0.025);
        color: #29251F !important;
    }
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        color: #29251F !important;
    }
    [data-testid="stExpandSidebarButton"], [data-testid="stExpandSidebarButton"] * { color: #49443B !important; }

    /* ===== MESSAGE COMPOSER ===== */
    [data-testid="stBottom"] > div { background: #F7F5F0 !important; }
    [data-testid="stChatInput"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }
    [data-testid="stChatInput"] > div {
        background: #2B2824 !important;
        border: 1px solid #4A443B !important;
        border-radius: 26px !important;
        padding: 10px 14px !important;
        box-shadow: 0 6px 22px rgba(50, 40, 25, 0.16);
    }
    [data-testid="stChatInput"] > div:focus-within {
        border-color: #C9A97E !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #F7F5F0 !important;
        -webkit-text-fill-color: #F7F5F0 !important;
        caret-color: #E8C99B !important;
        opacity: 1 !important;
        font-family: 'DM Sans', sans-serif;
        font-size: 16px !important;
        line-height: 1.5 !important;
        max-height: 192px !important;
        overflow-y: auto !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #BDB4A6 !important;
        -webkit-text-fill-color: #BDB4A6 !important;
        opacity: 1 !important;
    }
    [data-testid="stChatInputFileUploadButton"] button {
        color: #E9DFD0 !important;
    }
    [data-testid="stChatInputSubmitButton"] {
        background: #C9A97E !important;
        color: #24201B !important;
        border-radius: 50% !important;
    }
    [data-testid="stChatInputSubmitButton"]:disabled {
        background: #48433B !important;
        color: #968E82 !important;
    }

    [data-testid="stFileUploader"] {
        background: #F1EDE5;
        border: 1px dashed #C9BCA9;
        border-radius: 13px;
        padding: 12px;
    }
    [data-testid="stExpander"] {
        background: #F1EDE5;
        border: 1px solid #E2DCCE;
        border-radius: 13px;
    }
    hr { border-color: #E5DED3 !important; }
    .stCaption { color: #766F63 !important; }
    [data-testid="stAlert"] {
        background: #F0E9DD;
        border: 1px solid #E2D7C7;
        border-radius: 12px;
        color: #51483C !important;
    }
    [data-testid="stImage"] img { border-radius: 12px; }
    .about-card {
        background: #F7F4EE;
        border: 1px solid #E2DCCE;
        border-radius: 14px;
        padding: 16px;
        margin-top: 12px;
    }
    .about-title {
        font-size: 14px;
        font-weight: 700;
        color: #51483C !important;
        margin-bottom: 8px;
    }
    .about-text {
        font-size: 12px;
        color: #625B50 !important;
        line-height: 1.7;
    }
    .app-footer {
        text-align: center;
        color: #766F63 !important;
        font-size: 11px;
        padding: 22px 0 8px 0;
        letter-spacing: 0.4px;
    }
    @media (max-width: 768px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .welcome-card { padding: 25px 20px; }
        .welcome-heading { font-size: 30px; }
        .main-brand { margin-bottom: 18px; }
    }

/* ===== SIDEBAR TEXT VISIBILITY FIX ===== */

[data-testid="stSidebar"] {
    background-color: #F5F3ED !important;
}

/* All sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] li,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div {
    color: #30343B;
}

/* Sidebar headings */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #17212B !important;
    font-weight: 700;
}

/* Project information */
[data-testid="stSidebar"] .project-info {
    color: #454B54 !important;
}

/* Sidebar separators */
[data-testid="stSidebar"] hr {
    border-color: #D8D5CC !important;
}

/* Powered by text */
[data-testid="stSidebar"] .powered-by {
    color: #656B73 !important;
}

    </style>
    """,
    unsafe_allow_html=True,
)

# =====================================================
# 4. API KEY CONFIGURATION
# =====================================================
api_key = None
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("The app owner has not configured the Gemini API key yet.")
    st.stop()

client = genai.Client(api_key=api_key)

# =====================================================
# 5. SESSION STATE
# =====================================================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "count" not in st.session_state:
    st.session_state.count = 0
if "pending" not in st.session_state:
    st.session_state.pending = None

# =====================================================
# 6. SIDEBAR DESIGN
# =====================================================
with st.sidebar:
    side_brand_html = """
<div class="side-brand">
    <div class="side-logo">✳</div>
    <div>
        <div class="side-name">Thinkorithm</div>
        <div class="side-subtitle">Your intelligent AI companion</div>
    </div>
</div>
"""
    st.markdown(textwrap.dedent(side_brand_html), unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### Workspace")

    if st.button("＋  Start New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending = None
        st.rerun()

    st.markdown("---")
    st.markdown("### About Thinkorithm")
    about_html = """
<div class="about-card">
    <div class="about-title">✳ Your AI Assistant</div>
    <div class="about-text">
        Thinkorithm is an AI-powered assistant designed to help students and users
        explore ideas, solve problems, understand concepts and improve productivity.
    </div>
</div>
"""
    st.markdown(textwrap.dedent(about_html), unsafe_allow_html=True)
    st.markdown("")
    st.markdown("### Project Information")
    st.caption(COLLEGE_INFO)
    st.markdown("---")
    st.markdown("### Features")
    st.markdown(
        """
        - 💬 Intelligent conversations
        - 📄 PDF and document analysis
        - 🖼️ Image understanding
        - 🌐 Google Search integration
        - 💻 Programming assistance
        """
    )
    st.markdown("---")
    st.caption("Powered by Google Gemini")
    st.caption("AI can make mistakes. Verify important information.")

# =====================================================
# 7. MAIN HEADER
# =====================================================
main_brand_html = """
<div class="main-brand">
    <div class="main-logo">✳</div>
    <div>
        <div class="brand-title">Thinkorithm</div>
        <div class="brand-subtitle">Think smarter. Learn better. Explore more.</div>
    </div>
</div>
"""
st.markdown(textwrap.dedent(main_brand_html), unsafe_allow_html=True)

# =====================================================
# 8. FILE DISPLAY FUNCTION
# =====================================================
def show_files(files):
    for file_info in files:
        if file_info["mime"].startswith("image/"):
            st.image(file_info["data"], width=250)
        else:
            st.caption(f"📎 {file_info['name']}")

# =====================================================
# 9. WELCOME DASHBOARD
# =====================================================
if not st.session_state.messages:
    current_hour = datetime.now(IST).hour
    if current_hour < 12:
        greeting = "Good morning!"
    elif current_hour < 17:
        greeting = "Good afternoon!"
    else:
        greeting = "Good evening!"

    welcome_html = f"""
<div class="welcome-card">
    <div class="welcome-label">✳ WELCOME TO THINKORITHM</div>
    <div class="welcome-heading">
        {greeting}<br>
        What would you like to explore today?
    </div>
    <div class="welcome-description">
        Your ideas deserve intelligent answers.<br>
        Ask questions, learn new concepts, solve problems<br>
        or upload a document to get started.
    </div>
</div>
"""
    st.markdown(textwrap.dedent(welcome_html), unsafe_allow_html=True)
    st.markdown(
        '<div class="section-heading">Explore your possibilities</div>',
        unsafe_allow_html=True,
    )

    cols = st.columns(2)
    for i, (emoji, question) in enumerate(EXAMPLES):
        with cols[i % 2]:
            if st.button(
                f"{emoji}  {question}",
                key=f"example_{i}",
                use_container_width=True,
            ):
                st.session_state.pending = question
                st.rerun()

    st.caption(
        "You can also upload an image, PDF or text document using the attachment option below."
    )

# =====================================================
# 10. CHAT HISTORY
# =====================================================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        show_files(message.get("files", []))
        st.markdown(message["content"])

# =====================================================
# 11. FILE CONVERSION
# =====================================================
def file_to_part(file_info):
    mime = file_info["mime"]
    if mime.startswith("image/") or mime == "application/pdf":
        return types.Part.from_bytes(data=file_info["data"], mime_type=mime)

    text_content = file_info["data"].decode("utf-8", errors="ignore")[:30000]
    return types.Part(
        text=f"[Content of file {file_info['name']}]\n{text_content}"
    )

# =====================================================
# 12. BUILD CONVERSATION HISTORY
# =====================================================
def build_contents():
    messages = st.session_state.messages[-20:]
    with_files = [
        i for i, message in enumerate(messages)
        if message["role"] == "user" and message.get("files")
    ][-2:]

    contents = []
    for i, message in enumerate(messages):
        role = "user" if message["role"] == "user" else "model"
        parts = []
        if i in with_files:
            parts.extend(file_to_part(file_info) for file_info in message["files"])
        parts.append(types.Part(text=message["content"]))
        contents.append(types.Content(role=role, parts=parts))
    return contents

# =====================================================
# 13. SYSTEM PROMPT
# =====================================================
def build_system_prompt():
    now = datetime.now(IST).strftime("%A, %d %B %Y, %I:%M %p IST")
    return (
        SYSTEM_PROMPT
        + f"\n\nThe current date and time is {now}. "
        "Use this whenever the user asks about today's date, the day or the time. "
        "For news and current events, rely on web search results when they are available. "
        "If you cannot search, say that you cannot access live news right now instead of guessing."
    )

# =====================================================
# 14. STREAM GEMINI RESPONSE
# =====================================================
def stream_reply(info):
    contents = build_contents()
    system = build_system_prompt()
    with_search = types.GenerateContentConfig(
        system_instruction=system,
        tools=[types.Tool(google_search=types.GoogleSearch())],
    )
    plain = types.GenerateContentConfig(system_instruction=system)
    started = False

    try:
        for chunk in client.models.generate_content_stream(
            model=MODEL, contents=contents, config=with_search
        ):
            if chunk.text:
                started = True
                yield chunk.text
        info["search"] = True
    except errors.APIError:
        if started:
            raise
        info["search"] = False
        for chunk in client.models.generate_content_stream(
            model=MODEL, contents=contents, config=plain
        ):
            if chunk.text:
                yield chunk.text

# =====================================================
# 15. CHAT INPUT
# =====================================================
chat_value = st.chat_input(
    "Message Thinkorithm...",
    accept_file="multiple",
    file_type=["png", "jpg", "jpeg", "webp", "pdf", "txt", "md", "csv", "py"],
)

# =====================================================
# 16. PROCESS USER INPUT
# =====================================================
text = ""
uploaded = []

if st.session_state.pending:
    text = st.session_state.pending
    st.session_state.pending = None
elif chat_value:
    text = (chat_value["text"] or "").strip()
    uploaded = list(chat_value["files"] or [])

if text or uploaded:
    files = []
    skipped = False
    too_many_files = len(uploaded) > MAX_FILES_PER_MESSAGE

    for uploaded_file in uploaded:
        data = uploaded_file.getvalue()
        if len(data) > MAX_FILE_MB * 1024 * 1024:
            skipped = True
            continue
        mime = (
            uploaded_file.type
            or mimetypes.guess_type(uploaded_file.name)[0]
            or "text/plain"
        )
        files.append({"name": uploaded_file.name, "data": data, "mime": mime})

    files = files[:MAX_FILES_PER_MESSAGE]
    if skipped:
        st.warning(f"Files larger than {MAX_FILE_MB} MB were skipped.")
    if too_many_files:
        st.warning(f"Only the first {MAX_FILES_PER_MESSAGE} files are accepted.")
    if not text:
        text = "Please describe and explain this file."

    if st.session_state.count >= MAX_MESSAGES_PER_VISITOR:
        st.warning(
            "You have reached the message limit for this session. "
            "Thank you for trying Thinkorithm!"
        )
        st.stop()

    st.session_state.messages.append(
        {"role": "user", "content": text, "files": files}
    )
    st.session_state.count += 1

    with st.chat_message("user"):
        show_files(files)
        st.markdown(text)

    with st.chat_message("assistant"):
        info = {"search": True}
        try:
            reply = st.write_stream(stream_reply(info))
            st.session_state.messages.append(
                {"role": "assistant", "content": reply}
            )
            if not info["search"]:
                st.caption(
                    "ℹ️ Live web search was unavailable for this answer, "
                    "so it may not include the latest news."
                )
        except errors.APIError as error:
            st.session_state.messages.pop()
            if getattr(error, "code", None) == 429:
                st.error(
                    "The chatbot is busy or has reached its free daily limit. "
                    "Please try again later."
                )
            else:
                st.error("Something went wrong. Please try again.")
        except Exception:
            st.session_state.messages.pop()
            st.error("Something went wrong. Please try again.")

# =====================================================
# 17. FOOTER
# =====================================================
st.markdown(
    '<div class="app-footer">THINKORITHM · YOUR INTELLIGENT AI COMPANION</div>',
    unsafe_allow_html=True,
)