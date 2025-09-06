import sys
import os
import asyncio
import pytest

# Add the project root to the Python path to resolve imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from uagi_app.uagi import UAgIConfig, create_uagi


def test_phoenix_project_simulation():
    """
    Tests the UAgI by simulating a user asking about the Phoenix Project.
    This test will not assert the exact response, but will check that a response is generated.
    """
    async def run_async_test():
        # 1. Define the question from the markdown file
        question = """
        “凤凰计划”——极端灾害下的去中心化自适应通信网络构建

        背景设定 (2025年8月):
        一场强烈的太阳风暴（卡林顿级别事件）摧毁了某区域大部分的地面通信基础设施和卫星网络，导致电力中断和中心化指挥系统失灵。唯一的可用资源是由无人机、地面机器人和配备了低功耗边缘计算设备的应急车辆组成的异构智能体集群。这些智能体由不同机构（消防、医疗、救援）部署，初始时互不知晓对方的存在和协议。

        研究挑战:
        设计一个全新的、完全去中心化的多智能体协作协议和理论框架，让这个异构集群能够在无全局指挥、通信范围受限、环境动态变化（如火灾、洪水阻断路径）的情况下，自组织形成一个临时的、有弹性的通信中继网络。
        """

        # 2. Create a UAgIConfig instance
        uagi_config = UAgIConfig(
            user_id="test_user_phoenix",
            model_id="google:gemini-2.5-flash",  # Using a faster model for testing as requested
            tools=["ddg_search", "wikipedia"],  # Corrected tool names
            agents=["research_agent"],  # Corrected agent name
            max_turns=5 
        )

        # 3. Create a UAgI instance
        uagi = create_uagi(config=uagi_config, session_id="test_phoenix_session", debug_mode=False)

        # 4. Call the uagi.arun() method with the question
        response_object = await uagi.arun(question)
        
        return response_object

    # Run the async test function
    final_response_obj = asyncio.run(run_async_test())

    # 5. Assert that a response was generated
    assert final_response_obj is not None
    # Extract content from the response object
    final_response_content = final_response_obj.content
    assert final_response_content is not None
    assert len(final_response_content.strip()) > 0
    print(f"Final response from UAgI:\n{final_response_content}")
