from dotenv import load_dotenv
import streamlit as st
import os
from langchain_cohere import ChatCohere
import time
import json
import re

load_dotenv()

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="Ask Abhi", page_icon="🤖", layout="wide")

# ---------- PROFESSIONAL UI ----------
st.markdown("""
<style>
.stApp {
background: #ffffff;
}
section[data-testid="stSidebar"]{
background:#f3f4f6;
border-right:1px solid #e5e7eb;
}
.block-container{
padding-top:2rem;
max-width:900px;
}
.title-text{
font-size:32px;
font-weight:700;
margin-bottom:4px;
}
.subtitle-text{
font-size:14px;
color:#6b7280;
margin-bottom:20px;
}
.stChatMessage{
border-radius:10px;
padding:10px;
}
.stChatInputContainer{
border-top:1px solid #e5e7eb;
padding-top:10px;
}
button{
border-radius:8px !important;
}
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
st.sidebar.title("Ask Abhi")

CHAT_FILE = "saved_chats.json"

# Load saved chats
if os.path.exists(CHAT_FILE):
    with open(CHAT_FILE, "r") as f:
        saved_data = json.load(f)
else:
    saved_data = {}

if "chats" not in st.session_state:
    st.session_state.chats = saved_data if saved_data else {"New Chat": []}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = list(st.session_state.chats.keys())[0]

def save_chats():
    with open(CHAT_FILE, "w") as f:
        json.dump(st.session_state.chats, f)

# ---------- CHAT TITLE FUNCTION ----------
def generate_chat_title(prompt):
    title = prompt.replace("?", "").strip()
    words = title.split()
    return " ".join(words[:5])

# ---------- NEW CHAT BUTTON ----------
if st.sidebar.button("New Chat", key="new_chat_button"):
    new_name = f"Chat {len(st.session_state.chats)+1}"
    st.session_state.chats[new_name] = []
    st.session_state.current_chat = new_name
    save_chats()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.subheader("Chat History")

for i, chat in enumerate(st.session_state.chats):
    if st.sidebar.button(chat, key=f"chat_button_{i}"):
        st.session_state.current_chat = chat
        st.rerun()

# ---------- HEADER ----------
st.markdown('<div class="title-text">Ask Abhi</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">Structured AI Assistant</div>', unsafe_allow_html=True)
st.markdown("---")

# ---------- MODEL ----------
llm = ChatCohere(
    model="command-a-03-2025",
    temperature=0.4,
    cohere_api_key=os.getenv("COHERE_API_KEY")
)

# ---------- DISPLAY CHAT ----------
for msg in st.session_state.chats[st.session_state.current_chat]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------- CHAT INPUT ----------
prompt = st.chat_input("Ask a question...")

if prompt:

    current_chat = st.session_state.current_chat

    # ---------- AUTO RENAME CHAT ----------
    if len(st.session_state.chats[current_chat]) == 0:
        new_title = generate_chat_title(prompt)

        st.session_state.chats[new_title] = st.session_state.chats.pop(current_chat)
        st.session_state.current_chat = new_title
        current_chat = new_title

    # Save user message
    st.session_state.chats[current_chat].append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    # ---------- SYSTEM PROMPT ----------
    system_instruction = """
You are Ask Abhi, a structured AI assistant.

STRICT RULES:
1. Always answer in numbered points.
2. Each point must be on a new line.
3. Start directly with 1.
4. Keep answers short and clear.
5. Do not write paragraphs.
6. No introduction.
"""

    final_prompt = system_instruction + "\nQuestion:\n" + prompt

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = llm.invoke(final_prompt)
            answer = response.content.strip()

        # ---------- FORMAT FIX ----------
        answer = re.sub(r'(\d+\.)', r'\n\1', answer).strip()

        # ---------- STREAMING ----------
        placeholder = st.empty()
        streamed = ""

        for word in answer.split():
            streamed += word + " "
            placeholder.markdown(streamed.replace("\n", "  \n"))
            time.sleep(0.015)

    # Save AI response
    st.session_state.chats[current_chat].append(
        {"role": "assistant", "content": answer}
    )

    save_chats()