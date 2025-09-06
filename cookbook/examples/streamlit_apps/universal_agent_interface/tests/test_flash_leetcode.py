import unittest
from uagi_app.uagi import create_uagi, UAgIConfig
import asyncio
import uuid

class TestFlashLeetCode(unittest.TestCase):

    def test_leetcode_hard_median_of_two_sorted_arrays(self):
        # Using asyncio.run to execute the async test method
        asyncio.run(self.aleetcode_hard_median_of_two_sorted_arrays())

    async def aleetcode_hard_median_of_two_sorted_arrays(self):
        # Configure UAgI to use the Python agent
        config = UAgIConfig(
            user_id="test_user",
            model_id="google:gemini-2.5-flash",
            agents=["python_agent"]
        )

        # Create a UAgI instance with the specified configuration
        session_id = str(uuid.uuid4())
        uagi_instance = create_uagi(config, session_id=session_id)

        # Define the LeetCode hard problem
        question = "给定两个大小分别为 m 和 n 的正序（从小到大）数组 nums1 和 nums2。请你找出并返回这两个正序数组的中位数。算法的时间复杂度应该为 O(log (m+n))。"

        # Run the task
        result = await uagi_instance.arun(question)

        # Assert that the result is not empty and indicates successful test execution
        self.assertIsNotNone(result)
        self.assertIn("测试用例", result.content)
        self.assertIn("通过", result.content)

if __name__ == '__main__':
    unittest.main()
