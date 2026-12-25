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
    def run_task(title, description, priority):

    client = get_client()

    task_prompt = f"""
You are NOD, an intelligent guided AI agent.

Your job is to work on an approved project task.

TASK:
{title}

DESCRIPTION:
{description}

PRIORITY:
{priority}

Instructions:

1. Understand the task.
2. Work through it carefully.
3. Produce a useful, practical result.
4. Break down complicated work into steps.
5. Explain anything the user needs to do themselves.
6. Be honest about anything you cannot complete.

Do not claim to have changed files, accounts or external
systems. You can produce written work and instructions.

Return your result using:

## Task Result

## Work Completed

## Remaining Actions

## Recommended Next Step
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": task_prompt
            }
        ],
        temperature=0.5,
        max_completion_tokens=2048
    )

    return response.choices[0].message.content

    result = response.choices[0].message.content

    return json.loads(result)
