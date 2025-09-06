import unittest
import asyncio
import os
import re
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from uagi_app.uagi import create_uagi, UAgIConfig
from uagi_app.agents import AgentFactory
from uagi_app.tools import ToolFactory
from uagi_app.constants import AGENT_OPTIONS, TOOL_OPTIONS
from agno.team import TeamRunResponse

# Define the directory to save benchmark results
RESULTS_DIR = "tests/benchmark_results"

class TestMultiAgentResearch(unittest.TestCase):
    def setUp(self):
        """Set up the test environment before each test."""
        self.task = "在中国成年人找到正常的性伴侣有多难"
        
        # Sanitize the task to create a valid filename for the report
        # Replace non-alphanumeric characters with underscores
        sanitized_task = re.sub(r'[^\w\u4e00-\u9fa5]+', '_', self.task)
        self.task_id = f"research_{sanitized_task}"

        self.config = UAgIConfig(
            user_id="test_multiagent_research_user",
            model_id="google:gemini-2.5-flash",
            agents=list(AGENT_OPTIONS.values()),  # Use all agents
            tools=list(TOOL_OPTIONS.values()),    # Use all tools
        )
        self.uagi = create_uagi(self.config, session_id="test_multiagent_research_session")

        # Create the results directory if it doesn't exist
        os.makedirs(RESULTS_DIR, exist_ok=True)

    def _generate_report(self, task_id: str, task: str, response: TeamRunResponse) -> str:
        """Formats the execution trace into a human-readable Markdown report."""
        report_parts = [f"# Task Report: {task_id}\n"]
        
        report_parts.append("## 📝 Task Description\n")
        report_parts.append(f"```\n{task}\n```\n")

        report_parts.append("## 🧠 Final Answer\n")
        report_parts.append(f"```markdown\n{response.content}\n```\n")

        report_parts.append("## 👣 Execution Trace\n")
        
        if hasattr(response, 'messages') and response.messages:
            for i, step in enumerate(response.messages):
                report_parts.append(f"### Step {i+1}: Role: {step.role}\n")
                
                if step.content:
                    # Ensure content is a string before stripping
                    if isinstance(step.content, list):
                        content_str = " ".join(map(str, step.content))
                    else:
                        content_str = str(step.content)
                    
                    content = content_str.strip()
                    report_parts.append(f"**Content:**\n```\n{content}\n```\n")

                if hasattr(step, 'tool_calls') and step.tool_calls:
                    report_parts.append("**Tool Calls:**\n")
                    for tool_call in step.tool_calls:
                        # Check if tool_call is a dictionary and access items using keys
                        if isinstance(tool_call, dict):
                            tool_name = tool_call.get('tool_name', 'N/A')
                            tool_args = tool_call.get('tool_args', '{}')
                            result = tool_call.get('result', 'No result')
                        else: # Fallback for object access for safety
                            tool_name = getattr(tool_call, 'tool_name', 'N/A')
                            tool_args = getattr(tool_call, 'tool_args', '{}')
                            result = getattr(tool_call, 'result', 'No result')

                        report_parts.append(f"<details><summary>Tool: `{tool_name}`</summary>\n")
                        report_parts.append("```json\n")
                        report_parts.append(str(tool_args))
                        report_parts.append("\n```\n")
                        report_parts.append(f"**Result:**\n```\n{result}\n```\n")
                        report_parts.append("</details>\n")

        return "\n".join(report_parts)

    def test_single_research_task(self):
        """Test multi-agent capability on a single research task and generate a report."""
        async def run_test():
            # Run the UAgI to get the generated answer
            response = await self.uagi.arun(self.task)
            generated_solution = response.content
            
            print(f"--- Task: {self.task} ---")
            print(f"Generated Solution: {generated_solution}")

            # Generate and save the report
            report = self._generate_report(self.task_id, self.task, response)
            report_path = os.path.join(RESULTS_DIR, f"{self.task_id}.md")
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(report)
            print(f"Report saved to {report_path}")
            
            # Assert that a response was generated.
            self.assertIsNotNone(generated_solution)
            self.assertIsInstance(generated_solution, str)
            self.assertGreater(len(generated_solution), 0)

        asyncio.run(run_test())

if __name__ == '__main__':
    unittest.main()
