import streamlit as st
from typing import List, Dict, Any
from uagi import UAgIConfig, create_uagi
from utils import run_agent_and_stream, parse_plans
from uagi_app.constants import (
    UAGI_INSTRUCTIONS_HYBRID,
    UAGI_INSTRUCTIONS_REVIEW,
    EXECUTOR_MODEL_ID,
)

async def handle_hybrid_workflow(uagi_config: UAgIConfig, user_message: str):
    """Manages the multi-stage hybrid workflow."""
    workflow_stage = st.session_state.get("workflow_stage", "planning")

    if workflow_stage == "planning":
        await run_planning_stage(uagi_config, user_message)
    elif workflow_stage == "executing":
        await run_execution_stage(uagi_config)
    elif workflow_stage == "reviewing":
        await run_reviewing_stage(uagi_config)

async def run_planning_stage(uagi_config: UAgIConfig, user_message: str):
    """Runs the planning stage of the hybrid workflow."""
    with st.chat_message("assistant"):
        st.info("Phase 1: Planning... (Pro @ temp 0.5)")
        planner_uagi = create_uagi(
            uagi_config,
            instructions_override=UAGI_INSTRUCTIONS_HYBRID,
            model_kwargs_override={"temperature": 0.5},
        )
        planning_response = await run_agent_and_stream(
            planner_uagi, user_message, st.container(), st.container()
        )
        plans = parse_plans(planning_response["content"])
        st.session_state["plans"] = plans
        st.session_state["workflow_stage"] = "executing"
        st.rerun()

async def run_execution_stage(uagi_config: UAgIConfig):
    """Runs the execution stage of the hybrid workflow."""
    plans = st.session_state.get("plans", [])
    execution_results = st.session_state.get("execution_results", [])
    
    if len(execution_results) < len(plans):
        plan_index = len(execution_results)
        plan = plans[plan_index]
        with st.chat_message("assistant"):
            st.info(f"Phase 2: Executing Plan {plan_index + 1}/{len(plans)}... (Flash @ temp 0.5)")
            executor_config = UAgIConfig(
                user_id=uagi_config.user_id,
                model_id=EXECUTOR_MODEL_ID,
                tools=uagi_config.tools,
                agents=uagi_config.agents,
            )
            executor_uagi = create_uagi(
                executor_config, model_kwargs_override={"temperature": 0.5}
            )
            execution_response = await run_agent_and_stream(
                executor_uagi, plan, st.container(), st.container()
            )
            execution_results.append(execution_response["content"])
            st.session_state["execution_results"] = execution_results
            st.rerun()
    else:
        st.session_state["workflow_stage"] = "reviewing"
        st.rerun()

async def run_reviewing_stage(uagi_config: UAgIConfig):
    """Runs the reviewing stage of the hybrid workflow."""
    with st.chat_message("assistant"):
        st.info("Phase 3: Reviewing... (Pro @ temp 0.1)")
        execution_results = st.session_state.get("execution_results", [])
        review_prompt = "Here are the results from 3 different plans:\n\n"
        for i, result in enumerate(execution_results):
            review_prompt += f"--- Result from Plan {i+1} ---\n{result}\n\n"
        
        reviewer_uagi = create_uagi(
            uagi_config,
            instructions_override=UAGI_INSTRUCTIONS_REVIEW,
            model_kwargs_override={"temperature": 0.1},
        )
        await run_agent_and_stream(
            reviewer_uagi, review_prompt, st.container(), st.container()
        )
        st.session_state["workflow_stage"] = "done"
