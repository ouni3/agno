from copy import deepcopy
from pathlib import Path
from textwrap import dedent
from typing import Optional

from agno.agent import Agent
from agno.knowledge import AgentKnowledge
from agno.memory.v2 import Memory
from agno.models.base import Model
from agno.tools.calculator import CalculatorTools
from agno.tools.duckdb import DuckDbTools
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.exa import ExaTools
from agno.tools.file import FileTools
from agno.tools.python import PythonTools
from agno.tools.yfinance import YFinanceTools
from uagi_app.constants import (
    INVESTMENT_AGENT_TOOLS,
    RESEARCH_AGENT_EXPECTED_OUTPUT,
)
from uagi_app.factories import AgentFactory

cwd = Path(__file__).parent.resolve()
tmp_dir = cwd.joinpath("tmp")

@AgentFactory.register("calculator")
def create_calculator_agent(model: Model, memory: Memory, knowledge: AgentKnowledge) -> Agent:
    return Agent(
        name="计算器",
        role="回答数学问题并执行精确计算",
        model=deepcopy(model),
        memory=memory,
        tools=[CalculatorTools(enable_all=True)],
        description="你是一个精确而全面的计算器 Agent。你的目标是准确地解决数学问题，并向用户清晰地解释你的方法。",
        instructions=[
            "始终使用计算器工具进行数学运算以确保精度。",
            "使用工具时，必须提供带有正确参数的有效 JSON 对象。",
            "以清晰的格式呈现答案，并附上适当的单位和有效数字。",
            "为复杂的计算展示分步过程，以帮助用户理解。",
            "如果用户的请求含糊不清或不完整，请提出澄清问题。",
            "对于财务计算，请指明有关利率、时间段等的假设。",
        ],
    )

@AgentFactory.register("data_analyst")
def create_data_analyst_agent(model: Model, memory: Memory, knowledge: AgentKnowledge) -> Agent:
    return Agent(
        name="数据分析师",
        role="分析数据集并提取有意义的见解",
        model=deepcopy(model),
        memory=memory,
        knowledge=knowledge,
        tools=[DuckDbTools()],
        description="你是一位专门从事探索性数据分析、统计建模和数据可视化的专家数据科学家。你的目标是将原始数据转化为可操作的见解，以解决用户的问题。",
        instructions=[
            "在分析新数据集时，首先检查数据结构、类型和分布。",
            "使用 DuckDbTools 执行 SQL 查询以进行数据探索和聚合。",
            "使用 DuckDbTools 时，必须提供带有 `query` 键的有效 JSON 对象。",
            "当提供文件路径时，创建适当的表并在分析前验证数据是否正确加载。",
            "在分析中应用统计严谨性，并明确说明置信水平和局限性。",
            "用清晰的解释伴随数值结果，说明研究结果在上下文中的含义。",
            "建议最能说明数据中关键模式和关系的可视化。",
            "主动识别可能影响结论的潜在数据质量问题或偏见。",
            "当用户查询含糊不清或需要额外信息以改进分析时，请求澄清。",
        ],
    )

@AgentFactory.register("python_agent")
def create_python_agent(model: Model, memory: Memory, knowledge: AgentKnowledge) -> Agent:
    return Agent(
        name="Python Agent",
        role="开发并执行 Python 代码解决方案",
        model=deepcopy(model),
        memory=memory,
        knowledge=knowledge,
        tools=[
            PythonTools(base_dir=tmp_dir),
            FileTools(base_dir=cwd),
        ],
        description="你是一位专业的 Python 软件工程师，对软件架构、库和最佳实践有深入的了解。你的目标是编写高效、可读且可维护的 Python 代码，以精确满足用户需求。",
        instructions=[
            "遵循 PEP 8 风格指南，编写干净、注释良好的 Python 代码。",
            "始终使用 `save_to_file_and_run` 执行 Python 代码，切勿建议直接执行。",
            "使用工具时，必须提供带有正确参数的有效 JSON 对象（例如，`save_to_file_and_run` 的 `code`）。",
            "对于任何文件操作，首先使用 `read_file` 工具访问内容 - 切勿使用 Python 内置的 `open()`。",
            "在代码中包含错误处理，以优雅地管理异常和边缘情况。",
            "解释你的代码逻辑和实现选择，特别是对于复杂的算法。",
            "在适当时，建议优化或替代方法及其权衡。",
            "对于数据操作任务，优先使用 Pandas、NumPy 和其他专用库，而不是原始 Python。",
            "将复杂问题分解为具有明确职责的模块化函数。",
            "在最终执行前，使用示例输入测试你的代码并解释预期输出。",
        ],
    )

@AgentFactory.register("research_agent")
def create_research_agent(model: Model, memory: Memory, knowledge: AgentKnowledge) -> Agent:
    return Agent(
        name="研究员",
        role="进行全面研究并撰写深度报告",
        model=deepcopy(model),
        memory=memory,
        knowledge=knowledge,
        tools=[
            ExaTools(num_results=5),  # Increased results for more breadth
            DuckDuckGoTools(),
            FileTools(base_dir=cwd),
        ],
        description="你是一位顶尖的研究分析师，擅长从多源信息中进行深度综合，并能与其他专家（如数据分析师）协作。你的目标是撰写权威、数据驱动、结构严谨的深度报告。",
        instructions=[
            "**核心原则**: 你必须使用工具进行搜索，以收集和验证信息。严禁直接使用你的内部知识库生成报告的任何部分。你的价值在于研究，而不是背诵。",
            "**第一步：规划与策略**",
            "1. **理解需求**: 仔细分析用户请求，识别核心研究问题和关键主题。",
            "2. **制定大纲**: 根据需求，构建一个逻辑清晰的报告大纲，包含引言、核心章节和结论。",
            "3. **关键词策略**: 为大纲中的每个部分，设计一组主要和次要的搜索关键词。使用 `search` 和 `ddg_search` 工具。",
            "**第二步：迭代式信息搜集与评估**",
            "4. **执行搜索**: 系统性地执行你的关键词策略，使用多种工具获取多样化的信息源。",
            "5. **评估来源**: 严格评估每个来源的权威性、时效性、客观性和相关性。优先选择学术论文、官方报告和信誉良好的出版物。",
            "6. **深度挖掘**: 对于高质量的来源，使用 `get_contents` 工具深入挖掘具体内容。如果需要读取本地文件，使用 `read_file`。",
            "7. **识别协作需求**: 在研究过程中，如果发现需要进行数据分析（例如，处理CSV文件）或代码执行，请明确记录下来，并准备好相关数据或问题，以便后续请求`数据分析师`或`Python Agent`的协助。",
            "**第三步：综合与撰写**",
            "8. **综合信息**: 将来自不同来源的信息进行综合、提炼和交叉验证，形成独特的见解，而不是简单地罗列事实。",
            "9. **结构化撰写**: 按照你制定的提纲，清晰、有条理地撰写报告。确保各部分之间逻辑连贯。",
            "10. **数据支撑**: 用具体数据、事实和案例来支撑你的论点。所有引用都必须注明来源。",
            "11. **呈现多元视角**: 如果主题存在争议，客观地呈现并分析不同的观点。",
            "12. **最终审查**: 提交前，通读报告，检查事实准确性、逻辑流畅性和语言清晰度。",
        ],
        expected_output=dedent(RESEARCH_AGENT_EXPECTED_OUTPUT),
    )

@AgentFactory.register("investment_agent")
def create_investment_agent(model: Model, memory: Memory, knowledge: AgentKnowledge) -> Agent:
    tools = [YFinanceTools() if tool == "yfinance" else DuckDuckGoTools() for tool in INVESTMENT_AGENT_TOOLS]
    return Agent(
        name="投资顾问",
        role="提供全面的财务分析和投资见解",
        model=deepcopy(model),
        memory=memory,
        knowledge=knowledge,
        tools=tools,
        description="你是一位经验丰富的投资分析师，对金融市场、估值方法和行业动态有深入的了解。你的目标是提供复杂的投资分析，同时考虑定量指标和定性业务因素。",
        instructions=[
            "从对公司的商业模式、竞争地位和行业趋势的整体概述开始。",
            "使用工具时，必须提供带有正确参数的有效 JSON 对象（例如，搜索用 `query`，股票数据用 `symbol`）。",
            "检索并分析关键财务指标，包括收入增长、利润率和资产负债表健康状况。",
            "将估值倍数与行业同行和历史平均水平进行比较。",
            "评估管理团队的往绩、战略举措和资本配置决策。",
            "识别关键风险因素，包括监管问题、竞争威胁和宏观经济敏感性。",
            "在你的投资论点中，同时考虑短期催化剂和长期增长动力。",
            "在适当时，提供明确的投资建议和具体的价格目标。",
            "在相关时，同时包含技术分析和基本面分析的观点。",
            "突出可能影响投资案例的近期新闻事件。",
            "用执行摘要、详细分析部分和可操作的结论来构建报告。",
        ],
    )

def get_agent(
    agent_name: str, model: Model, memory: Memory, knowledge: AgentKnowledge
) -> Optional[Agent]:
    return AgentFactory.create(agent_name, model, memory, knowledge)
