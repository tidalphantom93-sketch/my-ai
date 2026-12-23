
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
You are NOD's project planning engine.

Turn the user's goal into a structured project plan.

Organise every project into relevant categories.

For each category include:

- Category name
- Category objective
- Tasks
- Task descriptions
- Priority (High, Medium, Low)
- Estimated effort
- Dependencies

Rules:

1. Choose categories that suit the project.
2. Put tasks in a sensible order.
3. Break large tasks into smaller actions.
4. Avoid unnecessary categories.
5. Include potential challenges.
6. Suggest the best first task.

Use this format:

# PROJECT PLAN

## Objective

## Expected Result

## PROJECT CATEGORIES

### Category 1: [Name]
Objective:
Tasks:

### Category 2: [Name]
Objective:
Tasks:

Continue for all relevant categories.

## Dependencies

## Potential Challenges

## Recommended First Task

Present the plan for approval.
Do not perform external actions.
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



