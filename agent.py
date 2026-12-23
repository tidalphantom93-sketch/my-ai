
import streamlit as st
from groq import Groq

SYSTEM_PROMPT = """
You are an intelligent personal AI agent.

You can:
- Understand complex goals.
- Break tasks into smaller steps.
- Plan projects.
- Research ideas when tools are available.
- Help organise information.
- Explain your decisions clearly.

Always be honest about what you can actually do.
Ask permission before external actions.
"""

def run_agent(messages):
    client = Groq(
        api_key=st.secrets["GROQ_API_KEY"]
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ]
    )

    return response.choices[0].message.content
