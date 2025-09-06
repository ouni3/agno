import unittest
import asyncio
import os
from datasets import load_dataset
from uagi_app.uagi import create_uagi, UAgIConfig
from uagi_app.agents import AgentFactory
from uagi_app.tools import ToolFactory
from uagi_app.constants import AGENT_OPTIONS, TOOL_OPTIONS

class TestHotpotQA(unittest.TestCase):
    def setUp(self):
        """Set up the test environment before each test."""
        os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '300'
        self.dataset = load_dataset("hotpot_qa", "distractor", split='validation')
        # Limiting the number of samples for faster testing
        self.sample_indices = range(3)  # Test first 3 samples
        self.config = UAgIConfig(
            user_id="test_hotpotqa_user",
            model_id="google:gemini-1.5-flash-latest",
            agents=[AGENT_OPTIONS["研究员"]],
            tools=[TOOL_OPTIONS["网络搜索 (DDG)"]],
        )
        self.uagi = create_uagi(self.config, session_id="test_hotpotqa_session")

    def test_hotpotqa_question_answering(self):
        """Test question answering capability on the HotpotQA dataset."""
        async def run_test():
            for i in self.sample_indices:
                sample = self.dataset[i]
                question = sample["question"]
                context_paragraphs = "\n".join([" ".join(para) for para in sample["context"]["sentences"]])
                answer = sample["answer"]

                # Construct the full prompt for the agent
                full_prompt = f"""
Please answer the following question based on the provided context.

Context:
{context_paragraphs}

Question:
{question}

Your response should be a concise answer to the question.
"""
                # Run the UAgI to get the generated answer
                response = await self.uagi.arun(full_prompt)
                generated_answer = response.last_response_from_member
                
                print(f"--- Sample {i} ---")
                print(f"Question: {question}")
                print(f"Generated Answer: {generated_answer}")
                print(f"Correct Answer: {answer}")
                
                # This is a simplified check. A more robust check would involve
                # NLP-based similarity metrics (e.g., ROUGE, BLEU, F1 score).
                self.assertIn(answer.lower(), generated_answer.lower())

        asyncio.run(run_test())

if __name__ == '__main__':
    unittest.main()
