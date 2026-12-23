
import streamlit as st
from agent import run_agent
from memory import setup, save_memory, get_memories

st.set_page_config(
    page_title="My AI Agent",
    page_icon="🤖",
    layout="wide"
)

setup()

st.title("🤖 My AI Agent")
st.caption("Your personal intelligent workspace")

with st.sidebar:
    st.title("Control Centre")
    st.write("🧠 Memory: Active")
    st.write("⚡ AI Brain: Groq")
    st.write("🌐 Browser: Coming soon")

    if st.button("Clear conversation memory"):
        from memory import clear_memory
        clear_memory()
        st.rerun()

if "GROQ_API_KEY" not in st.secrets:
    st.error("Please configure your Groq API key in Streamlit Secrets.")
    st.stop()

# Display saved conversations
for message in get_memories():
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat interface
prompt = st.chat_input("What would you like me to do?")

if prompt:
    save_memory("user", prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                history = get_memories()
                answer = run_agent(history)

                st.markdown(answer)
                save_memory("assistant", answer)

            except Exception as error:
                st.error(f"Error: {error}")


