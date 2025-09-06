import unittest
import asyncio
from datasets import load_dataset
from uagi_app.uagi import create_uagi, UAgIConfig
from uagi_app.agents import AgentFactory
from uagi_app.tools import ToolFactory
from uagi_app.constants import AGENT_OPTIONS, TOOL_OPTIONS

class TestToolBench(unittest.TestCase):
    def setUp(self):
        """Set up the test environment before each test."""
        # Note: Using a subset of ToolBench or a similar, smaller dataset might be
        # necessary if the full dataset is too large or complex for simple testing.
        # For this example, we'll use a placeholder structure.
        # In a real scenario, you would load "ToolBench" and process its specific format.
        self.dataset = load_dataset("ai2_arc", "ARC-Challenge", split='test') # Placeholder
        self.sample_indices = range(1)  # Test one complex sample

        all_agent_names = list(AGENT_OPTIONS.values())
        all_tool_names = list(TOOL_OPTIONS.values())

        self.config = UAgIConfig(
            user_id="test_user",
            model_id="google:gemini-2.5-pro",
            tools=["file_tools", "shell_tools", "ddg_search"],
            agents=["python_agent"],
        )
        self.uagi = create_uagi(self.config, session_id="test_toolbench_session")

    def test_toolbench_tool_usage(self):
        """Test tool usage and agent coordination capability."""
        async def run_test():
            for i in self.sample_indices:
                sample = self.dataset[i]
                # Constructing a mock prompt that would require tool use
                question = sample['question']
                choices = "\n".join(sample['choices']['text'])
                
                full_prompt = f"""
Please answer the following multiple-choice question. You may need to use tools to find the answer.

Question: {question}

Choices:
{choices}

First, think step-by-step about how to answer the question. Then, use the available tools to find the necessary information. Finally, provide the letter of the correct answer.
"""
                # Run the UAgI to get the final response
                response_generator = self.uagi.arun(full_prompt)
                final_response = ""
                async for chunk in response_generator:
                    # The response will include thought processes, tool calls, and the final answer.
                    # We are collecting everything to ensure a response is generated.
                    if isinstance(chunk, str):
                        final_response += chunk
                
                print(f"--- Sample {i} ---")
                print(f"Prompt: {full_prompt}")
                print(f"Final Response: \n{final_response.strip()}")
                
                # A simple check to ensure a non-empty response is generated.
                # A full evaluation would require parsing the response to check for
                # correct tool calls and the final answer.
                self.assertTrue(len(final_response.strip()) > 0)

        asyncio.run(run_test())

if __name__ == '__main__':
    unittest.main()
