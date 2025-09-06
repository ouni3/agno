import unittest
from unittest.mock import patch
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.shell import ShellTools
from agno.tools.file import FileTools
from uagi_app import tools

class TestTools(unittest.TestCase):

    @patch('uagi_app.factories.ToolFactory.create')
    def test_get_toolkit(self, mock_create):
        # Test getting a toolkit
        tools.get_toolkit("ddg_search")
        mock_create.assert_called_with("ddg_search")

        tools.get_toolkit("shell_tools")
        mock_create.assert_called_with("shell_tools")

        tools.get_toolkit("file_tools")
        mock_create.assert_called_with("file_tools")

    def test_create_toolkits(self):
        # Test the actual creation functions
        ddg_toolkit = tools.create_ddg_search_toolkit()
        self.assertIsInstance(ddg_toolkit, DuckDuckGoTools)

        shell_toolkit = tools.create_shell_tools_toolkit()
        self.assertIsInstance(shell_toolkit, ShellTools)

        file_toolkit = tools.create_file_tools_toolkit()
        self.assertIsInstance(file_toolkit, FileTools)

if __name__ == '__main__':
    unittest.main()
