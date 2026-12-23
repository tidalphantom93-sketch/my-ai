
import streamlit as st
import os
from groq import Groq

st.set_page_config(
    page_title="My AI Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 My AI Agent")
st.caption("Your personal intelligent assistant")

with st.sidebar:
    st.title("Workspace")
    st.write("AI Assistant")
    st.write("Status: Online")

if "GROQ_API_KEY" not in st.secrets:
    st.error("Please configure your Groq API key.")
    st.stop()

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Give your AI a task...")

if prompt:
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful AI agent. "
                        "Plan tasks, explain your approach and "
                        "ask permission before external actions."
                    },
                    *st.session_state.messages
                ]
            )

            answer = response.choices[0].message.content
            st.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
