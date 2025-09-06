from pathlib import Path
from typing import Optional

from agno.tools import Toolkit
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.file import FileTools
from agno.tools.wikipedia import WikipediaTools
from agno.tools.shell import ShellTools
from uagi_app.constants import DDG_SEARCH_MAX_RESULTS
from uagi_app.factories import ToolFactory

cwd = Path(__file__).parent.resolve()

@ToolFactory.register("ddg_search")
def create_ddg_search_toolkit() -> Toolkit:
    return DuckDuckGoTools(fixed_max_results=DDG_SEARCH_MAX_RESULTS)

@ToolFactory.register("wikipedia")
def create_wikipedia_toolkit() -> Toolkit:
    return WikipediaTools()

@ToolFactory.register("shell_tools")
def create_shell_tools_toolkit() -> Toolkit:
    return ShellTools()

@ToolFactory.register("file_tools")
def create_file_tools_toolkit() -> Toolkit:
    return FileTools(base_dir=cwd)

def get_toolkit(tool_name: str) -> Optional[Toolkit]:
    return ToolFactory.create(tool_name)
