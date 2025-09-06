import sys
import os
import asyncio
import re

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from typing import List, Dict, Any

import nest_asyncio
import streamlit as st
from agno.run.response import RunEvent
from agno.team import Team
from agno.utils.log import logger
from uagi_app.constants import (
    CHAT_INPUT_PROMPT,
    COMPLETION_TOKENS_LABEL,
    DEFAULT_USER_ID,
    PROMPT_TOKENS_LABEL,
    TOKEN_USAGE_TITLE,
    TOTAL_TOKENS_LABEL,
)
from uagi_app.css import CUSTOM_css
from uagi_app.uagi import UAgIConfig, create_uagi, uagi_memory
from uagi_app.utils import (
    about_agno,
    add_message,
    configure_max_turns,
    display_tool_calls,
    example_inputs,
    initialize_session_state,
    knowledge_widget,
    parse_plans,
    run_agent_and_stream,
    selected_agents,
    selected_model,
    selected_tools,
    session_selector,
    show_user_memories,
    utilities_widget,
)
from uagi_app.workflow import handle_hybrid_workflow

nest_asyncio.apply()
st.set_page_config(
    page_title="UAgI",
    page_icon="💎",
    layout="wide",
)
st.markdown(CUSTOM_css, unsafe_allow_html=True)


async def header():
    st.markdown(
        "<h1 class='heading'>Universal Agent Interface</h1>", unsafe_allow_html=True
    )
    st.markdown(
        "<p class='subheading'>A Universal Interface for orchestrating multiple Agents</p>",
        unsafe_allow_html=True,
    )




async def get_uagi_config() -> UAgIConfig:
    """Get the UAgI configuration from the UI."""
    user_id = st.sidebar.text_input(":technologist: User Id", value=DEFAULT_USER_ID)
    model_id = await selected_model()
    tools = await selected_tools()
    agents = await selected_agents()
    max_turns = await configure_max_turns()
    return UAgIConfig(
        user_id=user_id, model_id=model_id, tools=tools, agents=agents, max_turns=max_turns
    )


def get_or_create_uagi(uagi_config: UAgIConfig) -> Team:
    """Get or create the UAgI team instance."""
    recreate_uagi = (
        "uagi" not in st.session_state
        or st.session_state.get("uagi") is None
        or st.session_state.get("uagi_config") != uagi_config
    )
    if recreate_uagi:
        session_id = st.session_state.get("session_id")
        uagi = create_uagi(uagi_config, session_id=session_id)
        st.session_state["uagi"] = uagi
        st.session_state["uagi_config"] = uagi_config
    else:
        uagi = st.session_state["uagi"]
    return uagi


def load_chat_history(uagi: Team):
    """Load chat history for the current session."""
    if st.session_state.get("loaded_session_id") != st.session_state.get("session_id"):
        st.session_state["messages"] = []
        chat_history = uagi.get_messages_for_session()
        if chat_history:
            for message in chat_history:
                asyncio.run(add_message(message.role, str(message.content) if message.content else "", message.tool_calls))
        st.session_state["loaded_session_id"] = st.session_state.get("session_id")


async def handle_chat_input(uagi: Team, uagi_config: UAgIConfig):
    """Handle user chat input and agent responses."""
    if prompt := st.chat_input(CHAT_INPUT_PROMPT):
        await add_message("user", prompt)
        st.session_state["workflow_stage"] = "planning"
        st.session_state["plans"] = []
        st.session_state["execution_results"] = []

    last_message = st.session_state["messages"][-1] if st.session_state["messages"] else None
    if last_message and last_message.get("role") == "user":
        user_message = last_message["content"]
        is_hybrid_mode = uagi_config.model_id == "flash_pro_hybrid"
        if not is_hybrid_mode:
            with st.chat_message("assistant"):
                await run_agent_and_stream(uagi, user_message, st.empty(), st.empty())
        else:
            await handle_hybrid_workflow(uagi_config, user_message)


async def body() -> None:
    uagi_config = await get_uagi_config()
    uagi = get_or_create_uagi(uagi_config)

    try:
        st.session_state["session_id"] = uagi.load_session()
    except Exception:
        st.warning("Could not create UAgI session, is the database running?")
        return

    load_chat_history(uagi)

    await example_inputs()
    await show_user_memories(uagi_memory, uagi_config.user_id)

    # Display messages
    for message in st.session_state["messages"]:
        if message["role"] in ["user", "assistant"]:
            with st.chat_message(message["role"]):
                if "tool_calls" in message and message["tool_calls"]:
                    display_tool_calls(st.container(), message["tool_calls"], is_history=True)
                st.markdown(message["content"])

    # Workflow status visualizer
    workflow_stage = st.session_state.get("workflow_stage", "idle")
    stages = ["planning", "plan_review", "executing", "summarizing", "reviewing", "done"]
    if workflow_stage in stages:
        st.info(f"Workflow Status: **{workflow_stage.replace('_', ' ').title()}**")

    await handle_chat_input(uagi, uagi_config)

    # Sidebar widgets
    st.sidebar.markdown("---")
    st.sidebar.markdown(TOKEN_USAGE_TITLE)
    st.sidebar.markdown(
        f"{PROMPT_TOKENS_LABEL} {st.session_state.get('prompt_tokens', 0)} tokens"
    )
    st.sidebar.markdown(
        f"{COMPLETION_TOKENS_LABEL} {st.session_state.get('completion_tokens', 0)} tokens"
    )
    st.sidebar.markdown(
        f"{TOTAL_TOKENS_LABEL} {st.session_state.get('total_tokens', 0)} tokens"
    )
    st.sidebar.markdown("---")
    await knowledge_widget(uagi)
    await session_selector(uagi, uagi_config)
    await utilities_widget(uagi, uagi_config)


async def main():
    await initialize_session_state()
    await header()
    await body()
    await about_agno()


if __name__ == "__main__":
    asyncio.run(main())
