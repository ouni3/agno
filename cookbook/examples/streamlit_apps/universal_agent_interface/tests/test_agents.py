import unittest
from unittest.mock import Mock, patch
from agno.agent import Agent
from uagi_app import agents

class TestAgents(unittest.TestCase):

    @patch('uagi_app.factories.AgentFactory.create')
    def test_get_agent(self, mock_create):
        mock_model = Mock()
        mock_memory = Mock()
        mock_knowledge = Mock()

        # Test getting an agent
        agents.get_agent("calculator", mock_model, mock_memory, mock_knowledge)
        mock_create.assert_called_with("calculator", mock_model, mock_memory, mock_knowledge)

    def test_create_agents(self):
        mock_model = Mock()
        mock_memory = Mock()
        mock_knowledge = Mock()

        # Test the actual creation functions
        calculator_agent = agents.create_calculator_agent(mock_model, mock_memory, mock_knowledge)
        self.assertIsInstance(calculator_agent, Agent)
        self.assertEqual(calculator_agent.name, "计算器")

        data_analyst_agent = agents.create_data_analyst_agent(mock_model, mock_memory, mock_knowledge)
        self.assertIsInstance(data_analyst_agent, Agent)
        self.assertEqual(data_analyst_agent.name, "数据分析师")

        python_agent = agents.create_python_agent(mock_model, mock_memory, mock_knowledge)
        self.assertIsInstance(python_agent, Agent)
        self.assertEqual(python_agent.name, "Python Agent")

        research_agent = agents.create_research_agent(mock_model, mock_memory, mock_knowledge)
        self.assertIsInstance(research_agent, Agent)
        self.assertEqual(research_agent.name, "研究员")

        investment_agent = agents.create_investment_agent(mock_model, mock_memory, mock_knowledge)
        self.assertIsInstance(investment_agent, Agent)
        self.assertEqual(investment_agent.name, "投资顾问")

if __name__ == '__main__':
    unittest.main()
