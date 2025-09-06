import unittest
from unittest.mock import AsyncMock, MagicMock, patch
from uagi_app import workflow
from uagi_app.uagi import UAgIConfig

class TestWorkflow(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.uagi_config = UAgIConfig(
            user_id="test_user",
            model_id="test_model",
            tools=["test_tool"],
            agents=["test_agent"]
        )

    @patch('uagi_app.workflow.st')
    @patch('uagi_app.workflow.run_planning_stage', new_callable=AsyncMock)
    async def test_handle_hybrid_workflow_planning(self, mock_run_planning_stage, mock_st):
        mock_st.session_state = {"workflow_stage": "planning"}
        await workflow.handle_hybrid_workflow(self.uagi_config, "test message")
        mock_run_planning_stage.assert_called_once_with(self.uagi_config, "test message")

    @patch('uagi_app.workflow.st')
    @patch('uagi_app.workflow.create_uagi')
    @patch('uagi_app.workflow.run_agent_and_stream', new_callable=AsyncMock)
    @patch('uagi_app.workflow.parse_plans')
    async def test_run_planning_stage(self, mock_parse_plans, mock_run_agent, mock_create_uagi, mock_st):
        mock_st.session_state = {}
        mock_run_agent.return_value = {"content": "some plans"}
        mock_parse_plans.return_value = ["plan 1", "plan 2"]
        
        await workflow.run_planning_stage(self.uagi_config, "test message")

        mock_create_uagi.assert_called()
        mock_run_agent.assert_called()
        mock_parse_plans.assert_called_with("some plans")
        self.assertEqual(mock_st.session_state["plans"], ["plan 1", "plan 2"])
        self.assertEqual(mock_st.session_state["workflow_stage"], "plan_review")

    @patch('uagi_app.workflow.st')
    @patch('uagi_app.workflow._display_plan_review_ui')
    async def test_run_plan_review_stage(self, mock_display_ui, mock_st):
        mock_st.session_state = {"plans": ["plan 1"]}
        await workflow.run_plan_review_stage()
        mock_display_ui.assert_called_once_with(["plan 1"])

    @patch('uagi_app.workflow.st')
    @patch('uagi_app.workflow._execute_plan', new_callable=AsyncMock)
    async def test_run_execution_stage_transitions_to_summary(self, mock_execute_plan, mock_st):
        mock_st.session_state = {
            "selected_plans": ["plan 1"],
            "execution_results": ["result 1"]
        }
        await workflow.run_execution_stage(self.uagi_config)
        self.assertEqual(mock_st.session_state["workflow_stage"], "summarizing")

if __name__ == '__main__':
    unittest.main()
