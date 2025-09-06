import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from textwrap import dedent
from typing import List, Optional

from dotenv import load_dotenv

load_dotenv()
from agents import get_agent
from agno.agent import Agent
from uagi_app.constants import (
    UAGI_DESCRIPTION,
    UAGI_INSTRUCTIONS,
    UAGI_INSTRUCTIONS_HYBRID,
    HYBRID_MODE_AGENT_MODEL_ID,
)
from agno.embedder.google import GeminiEmbedder
from agno.knowledge import AgentKnowledge
from agno.memory.v2 import Memory
from agno.memory.v2.db.sqlite import SqliteMemoryDb
from agno.models.google import Gemini
from agno.models.groq import Groq
from agno.storage.sqlite import SqliteStorage
from typing import Dict, Any
from agno.team import Team
from agno.tools import Toolkit
from agno.tools.reasoning import ReasoningTools
from agno.utils.log import logger
from agno.vectordb.lancedb import LanceDb, SearchType
from tools import get_toolkit

cwd = Path(__file__).parent.resolve()
tmp_dir = cwd.joinpath("tmp")
tmp_dir.mkdir(exist_ok=True, parents=True)
logs_dir = cwd.joinpath("logs")
logs_dir.mkdir(exist_ok=True, parents=True)

# Define paths for storage, memory and knowledge
STORAGE_PATH = tmp_dir.joinpath("uagi_sessions.db")
MEMORY_PATH = tmp_dir.joinpath("uagi_memory.db")
KNOWLEDGE_PATH = tmp_dir.joinpath("uagi_knowledge")


@dataclass
class UAgIConfig:
    user_id: str
    model_id: str = "google:gemini-2.5-flash-lite"
    tools: Optional[List[str]] = None
    agents: Optional[List[str]] = None


def get_data_services():
    """Initializes and returns the data services."""
    memory = Memory(
        db=SqliteMemoryDb(table_name="uagi_memory", db_file=str(MEMORY_PATH))
    )
    storage = SqliteStorage(db_file=str(STORAGE_PATH), table_name="uagi_sessions")
    knowledge = AgentKnowledge(
        vector_db=LanceDb(
            table_name="uagi_knowledge",
            uri=str(KNOWLEDGE_PATH),
            search_type=SearchType.hybrid,
            embedder=GeminiEmbedder(id="text-embedding-004"),
        )
    )
    return memory, storage, knowledge

uagi_memory, uagi_storage, uagi_knowledge = get_data_services()

def setup_logging(session_id: Optional[str] = None):
    """Configures file logging."""
    log_filename = f"{session_id or 'new_session'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    log_filepath = logs_dir.joinpath(log_filename)
    
    # Avoid adding duplicate handlers
    if any(isinstance(h, logging.FileHandler) and h.baseFilename == str(log_filepath) for h in logger.handlers):
        return

    file_handler = logging.FileHandler(log_filepath, mode="w", encoding="utf-8")
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    )
    logger.addHandler(file_handler)


def create_uagi(
    config: UAgIConfig,
    session_id: Optional[str] = None,
    debug_mode: bool = True,
    instructions_override: Optional[List[str]] = None,
    model_kwargs_override: Optional[Dict[str, Any]] = None,
) -> Team:
    """Returns an instance of the Universal Agent Interface (UAgI)

    Args:
        config: UAgI configuration
        session_id: Session identifier
        debug_mode: Enable debug logging
        instructions_override: Optional list of instructions to override the default.
        model_kwargs_override: Optional dictionary of model kwargs to override the default.
    """
    # Parse model provider and name
    is_hybrid_mode = config.model_id == "flash_pro_hybrid"
    model_id = "google:gemini-2.5-pro" if is_hybrid_mode else config.model_id
    provider, model_name = model_id.split(":")

    # Create model class based on provider
    model_kwargs = model_kwargs_override or {}
    model_map = {"google": Gemini, "groq": Groq}
    model_class = model_map.get(provider)

    if not model_class:
        raise ValueError(f"Unsupported model provider: {provider}")
    model = model_class(id=model_name, model_kwargs=model_kwargs)

    setup_logging(session_id)

    tools: List[Toolkit] = [ReasoningTools(add_instructions=True)]
    if config.tools:
        for tool_name in config.tools:
            tool = get_toolkit(tool_name)
            if tool is not None:
                tools.append(tool)
            else:
                logger.warning(f"Tool {tool_name} not found")

    agents: List[Agent] = []
    if config.agents:
        for agent_name in config.agents:
            agent_model_id = HYBRID_MODE_AGENT_MODEL_ID if is_hybrid_mode else model_id
            provider, model_name = agent_model_id.split(":")
            model_map = {"google": Gemini, "groq": Groq}
            model_class = model_map.get(provider)
            if not model_class:
                raise ValueError(f"Unsupported model provider for agent: {provider}")
            agent_model = model_class(id=model_name)

            agent = get_agent(agent_name, agent_model, uagi_memory, uagi_knowledge)
            if agent is not None:
                agents.append(agent)
            else:
                logger.warning(f"Agent {agent_name} not found")

    uagi = Team(
        name="通用 Agent 接口",
        mode="coordinate",
        model=model,
        user_id=config.user_id,
        session_id=session_id,
        tools=tools,
        members=agents,
        memory=uagi_memory,
        storage=uagi_storage,
        knowledge=uagi_knowledge,
        description=dedent(UAGI_DESCRIPTION),
        instructions=instructions_override or (UAGI_INSTRUCTIONS_HYBRID if is_hybrid_mode else UAGI_INSTRUCTIONS),
        enable_team_history=True,
        read_team_history=True,
        num_of_interactions_from_history=3,
        show_members_responses=True,
        enable_agentic_memory=True,
        markdown=True,
        debug_mode=debug_mode,
    )

    agent_names = [a.name for a in agents] if agents else []
    tool_names = [t.name for t in tools] if tools else []
    logger.info(f"UAgI created with tools: {tool_names} and members: {agent_names}")
    return uagi
