

import streamlit as st
from groq import Groq

SYSTEM_PROMPT = """
You are a helpful personal AI agent.
You can plan tasks, organise projects,
explain ideas and help the user.
Always be honest about your capabilities.
Ask permission before external actions.
"""

def run_agent(messages):
    client = Groq(
        api_key=st.secrets["GROQ_API_KEY"]
    )

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ]
    )

    return response.choices[0].message.content
