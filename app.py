
import streamlit as st

from agent import run_agent, run_planner, run_task
from memory import (
    setup,
    save_memory,
    get_memories,
    get_chats,
    create_chat,
    clear_memory,
    delete_chat,
    create_task,
    get_tasks,
    update_task_status,
    delete_task,
    save_task_output,
    get_task_output
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="NOD | AI Workspace",
    page_icon="🩵",
    layout="wide",
    initial_sidebar_state="expanded"
)

setup()

# --------------------------------------------------
# LIGHT THEME DESIGN
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background: #F7F9FC;
        color: #202938;
    }

    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E8EDF3;
    }

    .main .block-container {
        max-width: 1050px;
        padding-top: 2rem;
        padding-bottom: 7rem;
    }

    .nod-heading {
        font-size: 38px;
        font-weight: 750;
        color: #182538;
        letter-spacing: -1.5px;
        margin-bottom: 0;
    }

    .nod-subtitle {
        color: #8290A3;
        font-size: 14px;
        margin-top: 4px;
    }

    .nod-card {
        background: white;
        border: 1px solid #E7EDF4;
        border-radius: 16px;
        padding: 18px;
        min-height: 105px;
    }

    .nod-card-title {
        font-weight: 650;
        color: #26374D;
        margin-bottom: 5px;
    }

    .nod-card-description {
        font-size: 13px;
        color: #8290A3;
    }

    div.stButton > button {
        border-radius: 11px;
        border: 1px solid #E4EAF1;
        background: white;
        color: #26374D;
        transition: 0.2s;
    }

    div.stButton > button:hover {
        border-color: #55C9E0;
        color: #278DAA;
        background: #F0FAFD;
    }

    [data-testid="stChatMessage"] {
        background: white;
        border: 1px solid #E9EEF4;
        border-radius: 15px;
        padding: 16px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border-radius: 15px;
    }

    .status-online {
        color: #159B70;
        font-size: 13px;
        font-weight: 600;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "chat_id" not in st.session_state:
    chats = get_chats()

    if chats:
        st.session_state.chat_id = chats[0]["id"]
    else:
        st.session_state.chat_id = create_chat()

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None
if "pending_plan" not in st.session_state:
    st.session_state.pending_plan = None

# --------------------------------------------------
# API KEY CHECK
# --------------------------------------------------

try:
    api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    st.error(
        "NOD cannot connect to Groq. "
        "Please check GROQ_API_KEY in Streamlit Secrets."
    )
    st.stop()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.image("nod-logo.png", width=105)

    st.markdown("## NOD")
    st.caption("Your Personal AI Workspace")

    st.markdown(
        '<p class="status-online">● AI SYSTEM ONLINE</p>',
        unsafe_allow_html=True
    )

    st.divider()

    if st.button(
        "＋  New conversation",
        use_container_width=True
    ):
        st.session_state.chat_id = create_chat()
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown("### Your conversations")

    chats = get_chats()

    for chat in chats:
        active = chat["id"] == st.session_state.chat_id

        label = ("● " if active else "○ ") + chat["title"]

        if st.button(
            label,
            key=f"chat_{chat['id']}",
            use_container_width=True
        ):
            st.session_state.chat_id = chat["id"]
            st.session_state.pending_prompt = None
            st.rerun()

    st.divider()

    st.caption("NOD SETTINGS")

    if st.button("Clear current conversation",
                 use_container_width=True):
        clear_memory(st.session_state.chat_id)
        st.rerun()

    if st.button("Delete current conversation",
                 use_container_width=True):
        old_id = st.session_state.chat_id
        delete_chat(old_id)

        chats = get_chats()

        if chats:
            st.session_state.chat_id = chats[0]["id"]
        else:
            st.session_state.chat_id = create_chat()

        st.rerun()

    st.divider()

    st.caption("Powered by Groq AI")
    st.caption("NOD Workspace v1.0")
# --------------------------------------------------
# NOD TASK BOARD
# --------------------------------------------------

with st.sidebar:
    st.divider()

    page = st.radio(
        "WORKSPACE",
        ["AI Chat", "Task Board"]
    )

if page == "Task Board":

    st.title("🗂️ NOD Task Board")
    st.caption("Manage your projects and track progress.")

    tasks = get_tasks()

    if not tasks:
        st.info("No tasks yet. Ask NOD to create a project plan first.")

    else:
        projects = sorted(set(task[1] for task in tasks))

        for project in projects:

            project_tasks = [
                task for task in tasks
                if task[1] == project
            ]

            completed = sum(
                task[6] == "Completed"
                for task in project_tasks
            )

            progress = completed / len(project_tasks)

            st.subheader(project)
            st.progress(progress)

            st.caption(
                f"{completed} of {len(project_tasks)} tasks completed"
            )

            categories = sorted(
                set(task[2] for task in project_tasks)
            )

            for category in categories:

                with st.expander(category):

                    for task in project_tasks:
                        if task[2] != category:
                            continue

                        task_id = task[0]

                        st.markdown(f"**{task[3]}**")
                        st.caption(
                            f"{task[4] or ''} · Priority: {task[5]}"
                        )

                        status = st.selectbox(
                            "Status",
                            ["Pending", "In Progress", "Completed"],
                            index=[
                                "Pending",
                                "In Progress",
                                "Completed"
                            ].index(task[6]),
                            key=f"status_{task_id}"
                        )

                        if status != task[6]:
                            update_task_status(task_id, status)
                            st.rerun()

                        if st.button(
                            "Delete task",
                            key=f"delete_{task_id}"
                        ):
                            delete_task(task_id)
                            st.rerun()
                            # SHOW SAVED WORK
                        output = get_task_output(task_id)

                        if output:
                            with st.expander("View NOD's work"):
                                st.markdown(output)

                        # EXECUTE TASK
                        if st.button(
                            "🚀 Work on task",
                            key=f"work_{task_id}",
                            use_container_width=True
                        ):

                            update_task_status(
                                task_id,
                                "In Progress"
                            )

                            with st.spinner(
                                "NOD is working on this task..."
                            ):
                                try:
                                    output = run_task(
                                        task[3],
                                        task[4] or "",
                                        task[5]
                                    )

                                    save_task_output(
                                        task_id,
                                        output
                                    )

                                    st.success(
                                        "NOD has produced a result!"
                                    )

                                except Exception as error:
                                    st.error(
                                        f"Task execution failed: {error}"
                                    )

                            st.rerun()
    st.stop()

# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<div class="nod-heading">NOD</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="nod-subtitle">'
    'Your personal intelligent workspace'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# --------------------------------------------------
# LOAD CURRENT CHAT
# --------------------------------------------------

chat_id = st.session_state.chat_id
history = get_memories(chat_id=chat_id)


# --------------------------------------------------
# WELCOME SCREEN
# --------------------------------------------------

if not history:

    st.write("")
    st.write("")

    st.markdown("## What can I help you with today?")

    st.caption(
        "Ask NOD anything, explore an idea or organise your next project."
    )

    st.write("")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="nod-card">
            <div class="nod-card-title">🧠 Brainstorm ideas</div>
            <div class="nod-card-description">
                Explore ideas and solve problems.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Brainstorm with NOD →",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Help me brainstorm some interesting ideas."
            )
            st.rerun()

        st.markdown("""
        <div class="nod-card">
            <div class="nod-card-title">📚 Learn something</div>
            <div class="nod-card-description">
                Understand difficult topics step by step.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Help me learn →",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Teach me something interesting step by step."
            )
            st.rerun()

    with col2:
        st.markdown("""
        <div class="nod-card">
            <div class="nod-card-title">📅 Plan my day</div>
            <div class="nod-card-description">
                Organise tasks and priorities.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Plan my day →",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Help me create a productive daily plan."
            )
            st.rerun()

        st.markdown("""
        <div class="nod-card">
            <div class="nod-card-title">🚀 Start a project</div>
            <div class="nod-card-description">
                Turn an idea into an actionable project.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Start a project →",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Help me plan a new project."
            )
            st.rerun()


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

else:

    for message in history:

        display_role = (
            "assistant"
            if message["role"] == "assistant"
            else "user"
        )

        with st.chat_message(display_role):
            st.markdown(message["content"])

# --------------------------------------------------
# PROJECT PLAN APPROVAL
# --------------------------------------------------

if st.session_state.pending_plan:

    plan = st.session_state.pending_plan

    st.divider()

    st.header("📋 Review Project Plan")

    st.subheader(plan["project"])

    st.write(plan["objective"])

    total_tasks = 0

    for category in plan["categories"]:

        with st.expander(category["name"], expanded=True):

            st.caption(category["objective"])

            for task in category["tasks"]:

                total_tasks += 1

                st.markdown(
                    f"**{task['title']}**"
                )

                st.caption(
                    f"{task['description']} · "
                    f"Priority: {task['priority']}"
                )

    st.write(f"Total tasks: {total_tasks}")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "✅ Approve plan",
            use_container_width=True
        ):

            for category in plan["categories"]:

                for task in category["tasks"]:

                    create_task(
                        project=plan["project"],
                        category=category["name"],
                        title=task["title"],
                        description=task["description"],
                        priority=task["priority"]
                    )

            st.session_state.pending_plan = None

            st.success("Project successfully added to your Task Board!")

            st.rerun()

    with col2:
        if st.button(
            "❌ Reject plan",
            use_container_width=True
        ):

            st.session_state.pending_plan = None

            st.info("Project plan rejected.")

            st.rerun()
# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

prompt = st.chat_input("Message NOD...")

if st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None


# --------------------------------------------------
# SEND MESSAGE TO NOD
# --------------------------------------------------

if prompt:

    save_memory("user", prompt, chat_id)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("NOD is thinking..."):

            try:
                history = get_memories(
                    limit=30,
                    chat_id=chat_id
                )

                if prompt.lower().startswith("/plan "):
                    goal = prompt[6:].strip()

                    if not goal:
                        answer = "Please describe the goal you want me to plan."
                    else:
                        plan = run_planner(goal)
                        st.session_state.pending_plan = plan

                        answer = (
                            f"## Proposed project: {plan['project']}\n\n"
                            f"{plan['objective']}\n\n"
                            "Review the plan below and approve it when ready."
                        )

                else:
                    answer = run_agent(history)

                st.markdown(answer)

                save_memory(
                    "assistant",
                    answer,
                    chat_id
                )

            except Exception as error:
                st.error(f"NOD encountered an error: {error}")

    st.rerun()

