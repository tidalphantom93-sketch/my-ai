import json
import streamlit as st
from groq import Groq

SYSTEM_PROMPT = """
You are NOD, a personal AI assistant.

You are intelligent, friendly, curious and organised.

You help with:
- Planning projects
- Organising tasks
- Explaining ideas
- Learning and research
- Creative problem solving

Be honest about your capabilities.
Never claim to have performed actions you haven't.
Ask permission before external actions.
"""

PLANNER_PROMPT = """
You are NOD's intelligent project planning engine.

Turn the user's goal into a practical project plan.

Return ONLY valid JSON. Do not use Markdown code fences.

Use this exact structure:

{
    "project": "Project name",
    "objective": "What the project aims to achieve",
    "categories": [
        {
            "name": "Category name",
            "objective": "Category objective",
            "tasks": [
                {
                    "title": "Task name",
                    "description": "What needs to be done",
                    "priority": "High"
                }
            ]
        }
    ]
}

Rules:
- Create relevant project categories.
- Break large tasks into smaller actions.
- Use High, Medium or Low priorities.
- Include practical tasks.
- Organise tasks in a sensible order.
- Do not perform external actions.
"""
def get_client():
    return Groq(
        api_key=st.secrets["GROQ_API_KEY"]
    )


def run_agent(messages):
    client = get_client()

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ],
        temperature=0.7,
        max_completion_tokens=2048
    )

    return response.choices[0].message.content

def run_planner(goal):
    client = get_client()

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": PLANNER_PROMPT
            },
            {
                "role": "user",
                "content": goal
            }
        ],
        temperature=0.4,
        max_completion_tokens=2048
    )

    result = response.choices[0].message.content

    return json.loads(result)
