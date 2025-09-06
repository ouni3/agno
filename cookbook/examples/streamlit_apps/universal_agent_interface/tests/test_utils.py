import unittest
from unittest.mock import AsyncMock, MagicMock, patch
from uagi_app import utils
import asyncio

class TestUtils(unittest.IsolatedAsyncioTestCase):

    def test_is_json(self):
        self.assertTrue(utils.is_json('{"key": "value"}'))
        self.assertTrue(utils.is_json('{}'))
        self.assertTrue(utils.is_json('[]'))
        self.assertFalse(utils.is_json('not json'))
        self.assertFalse(utils.is_json('{"key": "value"')) # Malformed
        self.assertFalse(utils.is_json(None))
        self.assertFalse(utils.is_json(123))

    @patch('uagi_app.utils.st')
    async def test_selected_model(self, mock_st):
        mock_st.sidebar.selectbox.return_value = "Test Model"
        model = await utils.selected_model()
        self.assertEqual(model, "Test Model")
        mock_st.sidebar.selectbox.assert_called_once()

    @patch('uagi_app.utils.st')
    async def test_selected_tools(self, mock_st):
        mock_st.sidebar.multiselect.return_value = ["Tool1", "Tool2"]
        tools = await utils.selected_tools()
        self.assertEqual(tools, ["Tool1", "Tool2"])
        mock_st.sidebar.multiselect.assert_called_once()

    @patch('uagi_app.utils.st')
    async def test_selected_agents(self, mock_st):
        mock_st.sidebar.multiselect.return_value = ["Agent1", "Agent2"]
        agents = await utils.selected_agents()
        self.assertEqual(agents, ["Agent1", "Agent2"])
        mock_st.sidebar.multiselect.assert_called_once()

    @patch('uagi_app.utils.st')
    @patch('uagi_app.utils.add_message', new_callable=AsyncMock)
    async def test_run_agent_and_stream_token_counting(self, mock_add_message, mock_st):
        # 1. Arrange
        mock_st.session_state = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }

        mock_uagi = MagicMock()
        mock_uagi.arun = AsyncMock()
        
        # Mock the async iterator
        async def mock_iterator():
            yield MagicMock()
        
        mock_uagi.arun.return_value = mock_iterator()
        
        mock_uagi.run_response = MagicMock()
        mock_uagi.run_response.metrics = {
            "prompt_tokens": 100,
            "completion_tokens": 200,
            "total_tokens": 300,
        }
        mock_uagi.run_response.content = "Final response"
        mock_uagi.run_response.tools = []

        # 2. Act
        await utils.run_agent_and_stream(
            uagi=mock_uagi,
            user_message="test message",
            tool_calls_container=MagicMock(),
            resp_container=MagicMock(),
        )

        # 3. Assert
        self.assertEqual(mock_st.session_state["prompt_tokens"], 100)
        self.assertEqual(mock_st.session_state["completion_tokens"], 200)
        self.assertEqual(mock_st.session_state["total_tokens"], 300)
        mock_add_message.assert_called_once_with("assistant", "Final response", [])


if __name__ == '__main__':
    unittest.main()
