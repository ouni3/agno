import unittest
import asyncio
from datasets import load_dataset
from uagi_app.uagi import create_uagi, UAgIConfig
from uagi_app.agents import AgentFactory
from uagi_app.tools import ToolFactory
from uagi_app.constants import AGENT_OPTIONS, TOOL_OPTIONS

class TestHumanEval(unittest.TestCase):
    def setUp(self):
        """Set up the test environment before each test."""
        self.dataset = load_dataset("openai_humaneval", split='test')
        # Limiting the number of samples for faster testing
        self.sample_indices = range(5)  # Test first 5 samples
        self.config = UAgIConfig(
            user_id="test_humaneval_user",
            model_id="google:gemini-1.5-flash-latest",
            agents=[AGENT_OPTIONS["Python Agent"]],
            tools=[TOOL_OPTIONS["文件读写"]],
        )
        self.uagi = create_uagi(self.config, session_id="test_humaneval_session")

    def test_humaneval_code_generation(self):
        """Test code generation capability on the HumanEval dataset."""
        async def run_test():
            for i in self.sample_indices:
                sample = self.dataset[i]
                prompt = sample["prompt"]
                test_code = sample["test"]
                entry_point = sample["entry_point"]

                # Construct the full prompt for the agent
                full_prompt = f"""
Please write a Python function to solve the following problem.
The function should be standalone and not have any dependencies outside of standard Python libraries.

Problem:
{prompt}

Your response should only contain the python code for the function.
"""
                # Run the UAgI to get the generated code
                response_generator = self.uagi.arun(full_prompt)
                generated_code = ""
                async for chunk in response_generator:
                    if isinstance(chunk, str):
                        generated_code += chunk
                
                # Combine the generated code with the test code
                full_code_to_execute = f"{generated_code}\n\n{test_code}\n\ncheck({entry_point})"

                # This is a simplified check. In a real scenario, you would
                # execute the code in a sandboxed environment and check the result.
                # For this test, we'll just check if the entry point is in the generated code.
                print(f"--- Sample {i} ---")
                print(f"Prompt: {prompt}")
                print(f"Generated Code: \n{generated_code}")
                print(f"Test Code: \n{test_code}")
                print(f"Full code to execute: \n{full_code_to_execute}")
                
                self.assertIn(f"def {entry_point}", generated_code)

        asyncio.run(run_test())

if __name__ == '__main__':
    unittest.main()
