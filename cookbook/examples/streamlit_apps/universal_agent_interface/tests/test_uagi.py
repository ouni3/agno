import unittest
from unittest.mock import Mock, patch
from agno.team import Team
from uagi_app.uagi import UAgIConfig, create_uagi

class TestUagi(unittest.TestCase):

    @patch('uagi_app.uagi._create_model')
    @patch('uagi_app.uagi.uagi_storage')
    @patch('uagi_app.uagi.uagi_memory')
    @patch('uagi_app.uagi.uagi_knowledge')
    @patch('uagi_app.uagi.get_toolkit')
    @patch('uagi_app.uagi.get_agent')
    def test_create_uagi_instance(self, mock_get_agent, mock_get_toolkit, mock_uagi_knowledge, mock_uagi_memory, mock_uagi_storage, mock_create_model):
        # Arrange
        mock_create_model.return_value = Mock()
        mock_uagi_storage.return_value = Mock()
        mock_uagi_memory.return_value = Mock()
        mock_uagi_knowledge.return_value = Mock()
        mock_get_toolkit.return_value = Mock()
        mock_get_agent.return_value = Mock()

        config = UAgIConfig(
            user_id="test_user",
            model_name="test_model",
            tool_names=["test_tool"],
            agent_names=["test_agent"]
        )

        # Act
        uagi_instance = create_uagi(config)

        # Assert
        self.assertIsInstance(uagi_instance, Team)
        mock_create_model.assert_called_with(config.model_id, None)
        mock_get_toolkit.assert_called_with("test_tool")
        mock_get_agent.assert_called_with("test_agent", mock_create_model.return_value, mock_uagi_memory, mock_uagi_knowledge)

    @patch('uagi_app.uagi._create_model')
    @patch('uagi_app.uagi.uagi_storage')
    @patch('uagi_app.uagi.uagi_memory')
    @patch('uagi_app.uagi.uagi_knowledge')
    @patch('uagi_app.uagi.get_toolkit')
    @patch('uagi_app.uagi.get_agent')
    def test_uagi_configuration(self, mock_get_agent, mock_get_toolkit, mock_uagi_knowledge, mock_uagi_memory, mock_uagi_storage, mock_create_model):
        # Arrange
        mock_model_instance = Mock()
        mock_tool_instance = Mock()
        mock_agent_instance = Mock()
        
        mock_create_model.return_value = mock_model_instance
        mock_uagi_storage.return_value = Mock()
        mock_uagi_memory.return_value = Mock()
        mock_uagi_knowledge.return_value = Mock()
        mock_get_toolkit.return_value = mock_tool_instance
        mock_get_agent.return_value = mock_agent_instance

        config = UAgIConfig(
            user_id="config_user",
            model_name="config_model",
            tool_names=["config_tool"],
            agent_names=["config_agent"]
        )

        # Act
        uagi_instance = create_uagi(config)

        # Assert
        self.assertEqual(uagi_instance.model, mock_model_instance)
        self.assertIn(mock_tool_instance, uagi_instance.tools)
        self.assertIn(mock_agent_instance, uagi_instance.members)
        self.assertEqual(len(uagi_instance.tools), 1)
        self.assertEqual(len(uagi_instance.members), 1)

if __name__ == '__main__':
    unittest.main()
