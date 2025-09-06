import unittest
import asyncio
from datasets import load_dataset
from uagi_app.uagi import create_uagi, UAgIConfig
from uagi_app.agents import AgentFactory
from uagi_app.tools import ToolFactory
from uagi_app.constants import AGENT_OPTIONS, TOOL_OPTIONS

class TestDROP(unittest.TestCase):
    def setUp(self):
        """Set up the test environment before each test."""
        self.dataset = load_dataset("drop", split='validation')
        # Limiting the number of samples for faster testing
        self.sample_indices = range(3)  # Test first 3 samples
        self.config = UAgIConfig(
            user_id="test_drop_user",
            model_id="google:gemini-1.5-flash-latest",
            agents=[AGENT_OPTIONS["数据分析师"]],
            tools=[], # No direct tools needed, relying on agent's reasoning
        )
        self.uagi = create_uagi(self.config, session_id="test_drop_session")

    def test_drop_discrete_reasoning(self):
        """Test discrete reasoning capability on the DROP dataset."""
        async def run_test():
            for i in self.sample_indices:
                sample = self.dataset[i]
                question = sample["question"]
                passage = sample["passage"]
                valid_answers = sample["answers_spans"]["spans"]

                # Construct the full prompt for the agent
                full_prompt = f"""
Please answer the following question based on the provided passage.
Your answer should be exact and derived from the text.

Passage:
{passage}

Question:
{question}

Your response should contain only the answer.
"""
                # Run the UAgI to get the generated answer
                response = await self.uagi.arun(full_prompt)
                generated_answer = response.last_response_from_member
                
                print(f"--- Sample {i} ---")
                print(f"Question: {question}")
                print(f"Generated Answer: {generated_answer.strip()}")
                print(f"Valid Answers: {valid_answers}")
                
                # Check if the generated answer is in the list of valid answers
                self.assertTrue(any(ans.lower() in generated_answer.lower() for ans in valid_answers))

        asyncio.run(run_test())

if __name__ == '__main__':
    unittest.main()
