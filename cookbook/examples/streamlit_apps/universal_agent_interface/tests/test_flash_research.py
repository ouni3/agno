import unittest
from unittest.mock import Mock
from uagi_app.uagi import create_uagi, UAgIConfig
import asyncio
import uuid

class TestFlashResearch(unittest.TestCase):

    def test_research_complex_topic(self):
        # Using asyncio.run to execute the async test method
        asyncio.run(self.aresearch_complex_topic())

    async def aresearch_complex_topic(self):
        # Configure UAgI to use the Flash model
        config = UAgIConfig(
            user_id="test_user",
            model_id="google:gemini-2.5-flash",
            tools=["ddg_search"],
            agents=["research_agent"]
        )

        # Create a UAgI instance with the specified configuration
        session_id = str(uuid.uuid4())
        uagi_instance = create_uagi(config, session_id=session_id)

        # Define a complex research question
        complex_question = "研究并报告关于猫为什么似乎无法抗拒纸板箱的科学解释。"

        # Run the research task
        result = await uagi_instance.arun(complex_question)

        # Assert that the result is not empty and contains relevant keywords
        self.assertIsNotNone(result)
        self.assertIn("猫", result.content)
        self.assertIn("本能", result.content)

if __name__ == '__main__':
    unittest.main()
