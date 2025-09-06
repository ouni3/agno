import unittest
from uagi_app.uagi import create_uagi, UAgIConfig
import asyncio
import uuid

class TestFlashRag(unittest.TestCase):

    def test_wikipedia_rag(self):
        # Using asyncio.run to execute the async test method
        asyncio.run(self.awikipedia_rag())

    async def awikipedia_rag(self):
        # Configure UAgI to use the Flash model and Wikipedia tool
        config = UAgIConfig(
            user_id="test_user",
            model_id="google:gemini-2.5-flash",
            tools=["wikipedia"],
            agents=["research_agent"]
        )

        # Create a UAgI instance with the specified configuration
        session_id = str(uuid.uuid4())
        uagi_instance = create_uagi(config, session_id=session_id)

        # Define a research question that can be answered using Wikipedia
        question = "用中文介绍一下什么是大型语言模型"

        # Run the research task
        result = await uagi_instance.arun(question)

        # Assert that the result is not empty and contains relevant keywords
        self.assertIsNotNone(result)
        self.assertIn("大型语言模型", result.content)
        self.assertIn("深度学习", result.content)

if __name__ == '__main__':
    unittest.main()
