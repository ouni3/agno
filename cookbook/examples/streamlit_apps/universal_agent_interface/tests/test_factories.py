import unittest
from unittest.mock import Mock
from agno.agent import Agent
from agno.tools import Toolkit
from uagi_app.factories import AgentFactory, ToolFactory

class Testfactories(unittest.TestCase):

    def setUp(self):
        # Reset uagi_app.factories before each test
        AgentFactory._agents = {}
        ToolFactory._tools = {}

    def test_agent_factory_register_and_create(self):
        # Mock agent creation function
        mock_agent_creator = Mock(return_value=Agent(name="TestAgent"))

        # Register the mock creator
        AgentFactory.register("test_agent")(mock_agent_creator)

        # Create an agent
        agent = AgentFactory.create("test_agent", model=Mock(), memory=Mock(), knowledge=Mock())

        # Assertions
        self.assertIsNotNone(agent)
        self.assertEqual(agent.name, "TestAgent")
        mock_agent_creator.assert_called_once()

    def test_agent_factory_create_nonexistent(self):
        agent = AgentFactory.create("nonexistent_agent", model=Mock(), memory=Mock(), knowledge=Mock())
        self.assertIsNone(agent)

    def test_tool_factory_register_and_create(self):
        # Mock tool creation function
        mock_tool_creator = Mock(return_value=Toolkit(name="TestTool"))

        # Register the mock creator
        ToolFactory.register("test_tool")(mock_tool_creator)

        # Create a tool
        tool = ToolFactory.create("test_tool")

        # Assertions
        self.assertIsNotNone(tool)
        self.assertEqual(tool.name, "TestTool")
        mock_tool_creator.assert_called_once()

    def test_tool_factory_create_nonexistent(self):
        tool = ToolFactory.create("nonexistent_tool")
        self.assertIsNone(tool)

if __name__ == '__main__':
    unittest.main()
