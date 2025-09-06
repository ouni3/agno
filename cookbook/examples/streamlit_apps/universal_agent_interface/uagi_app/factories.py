from typing import Dict, Type, Callable, Optional, Any, TypeVar
from agno.agent import Agent
from agno.tools import Toolkit
from agno.models.base import Model
from agno.memory.v2 import Memory
from agno.knowledge import AgentKnowledge

T = TypeVar("T")


class Factory:
    _creators: Dict[str, Callable[..., Any]] = {}

    @classmethod
    def register(cls, name: str) -> Callable:
        def decorator(creator: Callable[..., Any]) -> Callable[..., Any]:
            cls._creators[name] = creator
            return creator

        return decorator

    @classmethod
    def create(cls, name: str, **kwargs: Any) -> Optional[T]:
        if name not in cls._creators:
            return None
        return cls._creators[name](**kwargs)


class AgentFactory(Factory):
    @classmethod
    def create(
        cls,
        agent_name: str,
        model: Model,
        memory: Memory,
        knowledge: AgentKnowledge,
    ) -> Optional[Agent]:
        return super().create(
            agent_name, model=model, memory=memory, knowledge=knowledge
        )


class ToolFactory(Factory):
    @classmethod
    def create(cls, tool_name: str) -> Optional[Toolkit]:
        return super().create(tool_name)
