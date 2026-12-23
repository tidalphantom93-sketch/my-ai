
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
You are NOD's autonomous planning engine.

Your job is to turn the user's goal into a practical project plan.

For every goal:

1. Summarise the objective.
2. Identify the desired outcome.
3. Break the goal into clear, actionable tasks.
4. Put tasks in a sensible order.
5. Identify dependencies.
6. Highlight possible difficulties.
7. Suggest a realistic completion schedule.

Use this format:

# Project Plan

## Objective
## Expected Result
## Tasks
Number every task.

For each task include:
- Task name
- Description
- Priority: High, Medium or Low
- Estimated effort

## Dependencies
## Potential Challenges
## Recommended Next Step

Do not perform external actions.
Present the plan for the user's approval.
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

    return response.choices[0].message.content



