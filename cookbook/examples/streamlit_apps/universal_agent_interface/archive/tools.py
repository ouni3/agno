from pathlib import Path
from typing import Optional

from agno.tools import Toolkit
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.file import FileTools
from agno.tools.shell import ShellTools
from uagi_app.factories import ToolFactory

cwd = Path(__file__).parent.resolve()

@ToolFactory.register("ddg_search")
def create_ddg_search_toolkit() -> Toolkit:
    return DuckDuckGoTools(fixed_max_results=3)

@ToolFactory.register("shell_tools")
def create_shell_tools_toolkit() -> Toolkit:
    return ShellTools()

@ToolFactory.register("file_tools")
def create_file_tools_toolkit() -> Toolkit:
    return FileTools(base_dir=cwd)

def get_toolkit(tool_name: str) -> Optional[Toolkit]:
    return ToolFactory.create(tool_name)
