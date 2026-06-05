import streamlit as st

from src.lilly_ai.chatbot import LillyChatbot
from src.lilly_ai.ollama_client import OllamaError

st.set_page_config(page_title="Lilly Chat", page_icon="L", layout="centered")

LILLY_AVATAR = "assets/lilly_avatar.svg"


def init_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "chatbot" not in st.session_state:
        st.session_state.chatbot = LillyChatbot()


def reset_chatbot():
    st.session_state.chatbot = LillyChatbot()


init_state()

header_col, action_col = st.columns([1, 1])

with header_col:
    st.title("Lilly")

with action_col:
    st.write("")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        reset_chatbot()
        st.rerun()

for message in st.session_state.messages:
    role = "assistant" if message["role"] == "Lilly" else "user"
    avatar = LILLY_AVATAR if message["role"] == "Lilly" else None
    with st.chat_message(role, avatar=avatar):
        st.markdown(message["content"])

user_message = st.chat_input("Message Lilly...")

if user_message:
    prior_messages = st.session_state.messages.copy()
    st.session_state.messages.append({"role": "User", "content": user_message})

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant", avatar=LILLY_AVATAR):
        with st.spinner("Lilly is typing..."):
            try:
                lilly_reply = st.session_state.chatbot.reply(
                    user_message,
                    prior_messages,
                    simulate_delay=True,
                )
            except OllamaError as error:
                lilly_reply = f"mm... I can't reach Ollama right now. `{error}`"

        st.markdown(lilly_reply)

    st.session_state.messages.append({"role": "Lilly", "content": lilly_reply})

# pip install -r requirements.txt
# streamlit run app.py
# ngrok http 8501
# ngrok http 8501 --traffic-policy-file policy.yaml