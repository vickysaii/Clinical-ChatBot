import os
import requests
import streamlit as st

st.set_page_config(
    page_title="Clinic ChatBot",
    page_icon="💬",
    layout="centered",
)

# ── Silently resolve API URL (no secrets warning) ─────────────────────────────
def _get_api_url() -> str:
    try:
        import streamlit as _st
        val = _st.secrets.get("API_BASE_URL", None)
        if val:
            return val
    except Exception:
        pass
    return os.environ.get("API_BASE_URL", "http://127.0.0.1:8000")

API_BASE_URL = _get_api_url()

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Reset & base ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

/* Hide all Streamlit chrome */
#MainMenu, footer, header,
.stDeployButton,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stAlert"],
.element-container:has([data-testid="stAlert"]),
.stException { display: none !important; }

/* App background */
.stApp {
    background: #F0F4F8 !important;
}

/* Page width */
.block-container {
    padding: 0 !important;
    max-width: 820px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #1A2B2B !important;
    padding: 0 !important;
}
[data-testid="stSidebar"] .block-container {
    padding: 0 !important;
}
[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.1) !important;
}
[data-testid="stSidebar"] .stButton button {
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    color: #E2E8F0 !important;
    border-radius: 10px !important;
    transition: all 0.2s !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(14,124,123,0.5) !important;
    border-color: #0E7C7B !important;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    border-radius: 18px !important;
    padding: 14px 18px !important;
    margin-bottom: 10px !important;
    border: none !important;
    box-shadow: none !important;
}

/* User bubble */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, #0E7C7B, #0A5C5B) !important;
    margin-left: 40px !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) p,
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) * {
    color: #ffffff !important;
}

/* Assistant bubble */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: #ffffff !important;
    border: 1px solid #E2E8F0 !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06) !important;
    margin-right: 40px !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) p,
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) li,
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) * {
    color: #1A2B2B !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] textarea {
    border-radius: 28px !important;
    border: 2px solid #CBD5E0 !important;
    background: #ffffff !important;
    color: #1A2B2B !important;
    padding: 14px 22px !important;
    font-size: 15px !important;
    font-family: 'Inter', sans-serif !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06) !important;
    transition: all 0.2s !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: #0E7C7B !important;
    box-shadow: 0 0 0 3px rgba(14,124,123,0.15) !important;
}

/* ── Suggestion buttons ── */
.stButton button {
    background: #ffffff !important;
    border: 1.5px solid #CBD5E0 !important;
    color: #374151 !important;
    border-radius: 14px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 10px 14px !important;
    text-align: left !important;
    white-space: normal !important;
    height: auto !important;
    line-height: 1.5 !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06) !important;
    transition: all 0.2s ease !important;
    font-family: 'Inter', sans-serif !important;
}
.stButton button:hover {
    background: #0E7C7B !important;
    border-color: #0E7C7B !important;
    color: #ffffff !important;
    box-shadow: 0 4px 16px rgba(14,124,123,0.3) !important;
    transform: translateY(-1px) !important;
}

/* Source tag */
.src-tag {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #EFF8F8;
    color: #0A5C5B;
    border-left: 3px solid #0E7C7B;
    border-radius: 0 8px 8px 0;
    padding: 5px 12px;
    font-size: 11.5px;
    font-weight: 500;
    margin-top: 8px;
    font-family: 'Inter', sans-serif;
}
</style>
""", unsafe_allow_html=True)

# ── Backend wake-up ───────────────────────────────────────────────────────────
def wake_backend():
    try:
        requests.get(f"{API_BASE_URL}/health", timeout=60)
    except Exception:
        pass

wake_backend()

# ── Session state ─────────────────────────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── API call ──────────────────────────────────────────────────────────────────
def call_chat_api(message: str):
    payload = {"message": message}
    if st.session_state.session_id:
        payload["session_id"] = st.session_state.session_id
    try:
        resp = requests.post(f"{API_BASE_URL}/chat", json=payload, timeout=60)
    except requests.exceptions.ConnectionError:
        return ("⚠️ Unable to reach the assistant. Please try again in a moment.", None)
    except requests.exceptions.Timeout:
        return ("⚠️ The request timed out. Please try again.", None)
    if resp.status_code != 200:
        try:
            detail = resp.json().get("detail", "Unknown error")
        except Exception:
            detail = resp.text
        return (f"⚠️ Error: {detail}", None)
    data = resp.json()
    st.session_state.session_id = data["session_id"]
    return data["answer"], data.get("sources", [])

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:28px 20px 20px 20px; border-bottom:1px solid rgba(255,255,255,0.1);'>
        <div style='display:flex; align-items:center; gap:12px; margin-bottom:4px;'>
            <div style='
                width:44px; height:44px;
                background:linear-gradient(135deg,#0E7C7B,#0A5C5B);
                border-radius:12px;
                display:flex; align-items:center; justify-content:center;
                font-size:22px;
            '>💬</div>
            <div>
                <div style='font-size:15px; font-weight:700; color:#F1F5F9;'>Clinic ChatBot</div>
                <div style='font-size:11px; color:#94A3B8;'>AI Health Assistant</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style='padding:20px 20px 0 20px;'>
        <p style='font-size:11px; font-weight:600; color:#64748B; letter-spacing:0.08em; margin-bottom:12px;'>
            WHAT I CAN HELP WITH
        </p>
    </div>
    """, unsafe_allow_html=True)

    items = [
        ("🧪", "Test pricing & catalog"),
        ("⏱️", "Fasting / prep instructions"),
        ("📦", "Health checkup packages"),
        ("🏠", "Home sample collection"),
        ("📋", "Report delivery timelines"),
        ("📍", "Branch locations & timings"),
    ]
    for icon, label in items:
        st.markdown(f"""
        <div style='
            display:flex; align-items:center; gap:10px;
            padding:8px 20px;
            color:#CBD5E0;
            font-size:13px;
        '>
            <span style='font-size:15px;'>{icon}</span>
            <span>{label}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.divider()
    st.markdown("<div style='padding:0 12px;'>", unsafe_allow_html=True)
    if st.button("🔄  New Conversation", use_container_width=True):
        st.session_state.session_id = None
        st.session_state.messages = []
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <div style='padding:20px; margin-top:auto;'>
        <div style='
            background:rgba(14,124,123,0.15);
            border:1px solid rgba(14,124,123,0.3);
            border-radius:10px;
            padding:12px 14px;
        '>
            <div style='display:flex; align-items:center; gap:6px; margin-bottom:6px;'>
                <div style='width:7px;height:7px;border-radius:50%;background:#10B981;'></div>
                <span style='font-size:11px; font-weight:600; color:#6EE7B7;'>System Online</span>
            </div>
            <div style='font-size:11px; color:#94A3B8; line-height:1.6;'>
                NABL Accredited Lab<br>
                Mon–Sat: 7AM – 8PM<br>
                Sunday: 7AM – 1PM
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div style='
    background: linear-gradient(135deg, #0E7C7B 0%, #0A5C5B 100%);
    border-radius: 20px;
    padding: 24px 28px;
    margin-bottom: 24px;
    box-shadow: 0 8px 32px rgba(14,124,123,0.3);
    position: relative;
    overflow: hidden;
'>
    <div style='
        position:absolute; top:-30px; right:-30px;
        width:120px; height:120px;
        background:rgba(255,255,255,0.05);
        border-radius:50%;
    '></div>
    <div style='
        position:absolute; bottom:-20px; right:60px;
        width:80px; height:80px;
        background:rgba(255,255,255,0.05);
        border-radius:50%;
    '></div>
    <div style='display:flex; align-items:center; gap:16px;'>
        <div style='
            width:52px; height:52px;
            background:rgba(255,255,255,0.15);
            border-radius:14px;
            display:flex; align-items:center; justify-content:center;
            font-size:26px;
            backdrop-filter:blur(10px);
        '>💬</div>
        <div style='flex:1;'>
            <h2 style='
                margin:0; color:white;
                font-size:1.5rem; font-weight:700;
                font-family:Inter,sans-serif;
            '>Clinic ChatBot</h2>
            <p style='
                margin:3px 0 0 0;
                color:rgba(255,255,255,0.8);
                font-size:0.87rem;
                font-family:Inter,sans-serif;
            '>AI-powered assistant for tests, pricing, packages & bookings</p>
        </div>
        <div style='
            background:rgba(255,255,255,0.15);
            border:1px solid rgba(255,255,255,0.25);
            color:white;
            font-size:11px;
            font-weight:500;
            padding:5px 12px;
            border-radius:20px;
            font-family:Inter,sans-serif;
        '>⚡ Online</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Suggestion cards ──────────────────────────────────────────────────────────
if not st.session_state.messages:
    st.markdown("""
    <p style='color:#64748B; font-size:12.5px; font-weight:500;
              letter-spacing:0.06em; margin-bottom:10px;'>
        SUGGESTED QUESTIONS
    </p>
    """, unsafe_allow_html=True)

    suggestions = [
        ("💰", "What's the cost of a Lipid Profile test?"),
        ("⏰", "Do I need to fast for a Thyroid test?"),
        ("📦", "What's in the Comprehensive Health Checkup?"),
        ("🏠", "How does home sample collection work?"),
    ]
    c1, c2 = st.columns(2)
    for i, (icon, q) in enumerate(suggestions):
        col = c1 if i % 2 == 0 else c2
        if col.button(f"{icon}  {q}", key=f"s{i}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": q, "sources": None})
            answer, sources = call_chat_api(q)
            st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
            st.rerun()
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# ── Chat history ───────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    avatar = "🧑" if msg["role"] == "user" else "💬"
    with st.chat_message(msg["role"], avatar=avatar):
        st.write(msg["content"])
        if msg.get("sources"):
            secs = ", ".join(sorted({s["section"] for s in msg["sources"] if s.get("section")}))
            if secs:
                st.markdown(f'<div class="src-tag">📄 Source: {secs}</div>', unsafe_allow_html=True)

# ── Chat input ────────────────────────────────────────────────────────────────
user_input = st.chat_input("Ask me anything about tests, pricing or bookings...")
if user_input and user_input.strip():
    st.session_state.messages.append({"role": "user", "content": user_input, "sources": None})
    with st.chat_message("user", avatar="🧑"):
        st.write(user_input)
    with st.chat_message("assistant", avatar="💬"):
        with st.spinner("Thinking..."):
            answer, sources = call_chat_api(user_input)
        st.write(answer)
        if sources:
            secs = ", ".join(sorted({s["section"] for s in sources if s.get("section")}))
            if secs:
                st.markdown(f'<div class="src-tag">📄 Source: {secs}</div>', unsafe_allow_html=True)
    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
