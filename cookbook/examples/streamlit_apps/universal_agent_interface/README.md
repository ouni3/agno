# Universal Agent Interface (UAgI)
**我们的最高准则：经济高效,自动化解决各类研究,算法,软件工程问题,重新审视完善项目**
## 1. 项目概述

该项目是一个名为 **Universal Agent Interface (UAgI)** 的高级人工智能系统。它旨在提供一个统一的界面来协调一个由多个专业AI代理组成的团队，以最佳方式帮助用户。UAgI能够处理从简单的对话式查询到需要多个代理协作的复杂请求。

该系统构建在 **Agno** 框架之上，这是一个用于构建推理代理的轻量级库。它利用了 Streamlit 来创建交互式Web应用程序界面，并集成了多种工具和模型，使其成为一个功能强大且可扩展的代理协调平台。

核心功能是**团队协作模式**，UAgI 作为总协调员，根据用户请求的性质，将任务智能地分配给最合适的专业代理（如数据分析师、研究员、投资顾问等），然后综合各个代理的结果，向用户提供一个统一、连贯的最终答案。

## 2. 功能特性

*   **多代理编排**：动态地选择和协调一个或多个专业代理来完成复杂任务。
*   **可扩展的工具集**：集成了包括网络搜索、文件操作、Shell命令执行、金融数据分析和计算器在内的多种工具。
*   **持久化记忆和知识库**：
    *   **会话存储**: 使用 `SqliteStorage` 保存和加载用户与UAgI的交互会话。
    *   **用户记忆**: `SqliteMemoryDb` 用于存储关于用户的特定信息（例如，用户的名字、偏好等），实现个性化交互。
    *   **知识库**: 使用 `LanceDb` 作为向量数据库，允许用户上传文档（PDF, CSV, TXT, DOCX）或网站URL来构建和查询本地知识库，实现RAG（检索增强生成）。
*   **灵活的模型支持**：通过配置可以轻松切换不同的语言模型，目前支持 Google Gemini 和 Groq 模型。
*   **交互式Web界面**：使用 Streamlit 构建，提供用户友好的聊天界面，可以实时查看代理的思考过程、工具调用和最终结果。
*   **动态配置**：用户可以在界面侧边栏动态选择要使用的模型、工具和代理团队成员。
*   **会话管理**：支持创建、加载、重命名和导出聊天会话历史。

## 3. 技术栈

*   **核心框架**: `agno` (v1.6.0)
*   **前端/UI**: `streamlit` (v1.44.1)
*   **语言模型**:
    *   Google Gemini (`google-genai`)
    *   Groq (`groq`)
*   **向量数据库/知识库**: `lancedb` (v0.21.2)
*   **数据存储**:
    *   会话与记忆: `sqlite`
*   **数据分析**: `pandas`, `duckdb`
*   **工具集成**:
    *   网络搜索: `duckduckgo-search`
    *   金融数据: `yfinance`
    *   研究/搜索: `exa-py`
    *   文件读取: `pypdf`, `python-docx`
*   **环境管理**: `dotenv`
*   **异步处理**: `asyncio`, `nest_asyncio`

## 4. 项目结构

```
.
├── .env                  # 环境变量配置文件，用于存放API密钥
├── .gitignore            # Git忽略文件配置
├── agents.py             # 定义所有可用的专业代理（如Data Analyst, Python Agent等）
├── app.py                # Streamlit应用的主入口文件
├── uagi_app.css.py                # 存放UI的自定义uagi_app.css样式
├── load_knowledge.py     # 用于加载和初始化知识库的脚本
├── requirements.txt      # 项目的Python依赖列表
├── tools.py              # 定义可供UAgI直接使用的工具集
├── uagi.py               # UAgI核心配置文件，负责创建和组装Team对象
├── utils.py              # Streamlit界面的辅助函数和UI组件
└── __init__.py           # 包初始化文件
```

## 5. 安装与运行

### 5.1. 先决条件

*   Python 3.8+
*   Git

### 5.2. 安装步骤

1.  **克隆代码库**:
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **创建并激活虚拟环境** (推荐):
    ```bash
    python -m venv venv
    source venv/bin/activate  # on Windows: venv\Scripts\activate
    ```

3.  **安装依赖**:
    ```bash
    pip install -r requirements.txt
    ```

### 5.3. 环境配置

1.  复制 `.env` 模板文件（如果不存在）。
2.  在 `.env` 文件中填入必要的API密钥：
    ```dotenv
    GOOGLE_API_KEY="AIzaSy...xgmXo"  # 必需，用于Gemini模型和嵌入
    EXA_API_KEY="your_exa_api_key_here" # 如果使用Research Agent则需要
    ```

### 5.4. 初始化知识库

在首次运行应用之前，建议先加载知识库。这会创建所需的本地数据库文件。

```bash
python load_knowledge.py
```

### 5.5. 运行应用

执行以下命令来启动 Streamlit Web 服务器：

```bash
streamlit run uagi_app/app.py
```

应用现在应该在你的浏览器中打开，默认地址是 `http://localhost:8501`。

## 6. 使用指南

1.  **启动应用**后，你将看到UAgI的聊天界面。
2.  **侧边栏配置**:
    *   **User Id**: 输入一个用户标识符，记忆和会话将与此ID关联。
    *   **Select a model**: 选择一个语言模型来驱动代理。
    *   **Select Tools**: 选择UAgI协调器可以直接使用的工具。
    *   **Select Agents**: 选择要包含在团队中的专业代理。
3.  **知识库管理**:
    *   你可以通过输入URL或上传文件（PDF, CSV等）来向知识库中添加内容。
    *   点击 "Delete Knowledge" 可以清空当前的知识库。
4.  **与代理交互**:
    *   在底部的聊天输入框中输入你的问题或指令。
    *   对于复杂问题，UAgI会显示其思考过程，并将任务分配给合适的代理。工具的调用过程和结果会以可展开的形式显示。
5.  **会话管理**:
    *   可以通过侧边栏的下拉菜单切换历史会话。
    *   可以为当前会话重命名。
    *   点击 "Start New Chat" 开始一个全新的对话。
    *   点击 "Export Chat History" 可以将当前对话导出为Markdown文件。

## 7. 核心模块详解

### 7.1. `uagi.py`

这是项目的核心配置文件。`create_uagi` 函数是关键，它根据传入的 `UAgIConfig`（包含用户ID、模型、工具、代理列表）来实例化一个 `agno.Team` 对象。它设置了UAgI的系统提示（身份、目标、指令）、配置了记忆、存储和知识库，并将所有选定的工具和代理成员组装起来。

### 7.2. `agents.py`

此文件定义了所有专业代理。每个代理都是一个 `agno.Agent` 实例，具有明确的**名称 (name)**、**角色 (role)**、**描述 (description)**、**指令 (instructions)** 和 **专属工具 (tools)**。

*   **Calculator**: 用于精确的数学计算。
*   **Data Analyst**: 使用 `DuckDbTools` 对数据集（特别是CSV文件）进行SQL查询和分析。
*   **Python Agent**: 用于编写和执行Python代码，可以进行文件读写。
*   **Research Agent**: 使用 `ExaTools` 进行深入的网络研究并生成结构化报告。
*   **Investment Agent**: 使用 `YFinanceTools` 和 `DuckDuckGoTools` 提供金融市场分析和投资建议。

### 7.3. `app.py`

这是Streamlit应用的入口。它负责处理应用的生命周期、UI渲染和用户交互。主要逻辑包括：

*   初始化会话状态 (`st.session_state`)。
*   渲染侧边栏，获取用户配置（模型、工具、代理）。
*   根据配置创建或复用 `uagi` (Team) 实例。
*   加载和显示聊天历史。
*   接收用户输入，并调用 `uagi.arun()` 来获取响应。
*   以流式方式处理和显示响应，包括工具调用的中间步骤。

### 7.4. `utils.py`

包含所有UI组件和辅助逻辑的函数。

*   `selected_model`, `selected_tools`, `selected_agents`: 渲染侧边栏的选择器。
*   `show_user_memories`: 显示和管理用户的持久化记忆。
*   `knowledge_widget`: 处理知识库的文件上传和URL添加逻辑。
*   `display_tool_calls`: 将代理的工具调用以美观、可交互的方式展示出来。
*   `session_selector`: 渲染会话选择和重命名组件。
*   `export_chat_history`: 将聊天记录格式化为Markdown文本。

---

## 8. 架构设计

UAgI 的架构可以分为四个主要层次：**UI 层**、**编排层**、**执行层** 和 **数据持久化层**。

```mermaid
graph TD
    A[Start: streamlit run app.py] --> B{Phase 1: 初始化};
    B --> C{Phase 2: UI渲染与配置};
    C --> D{Phase 3: 用户输入};
    D --> E{Phase 4: UAgI 核心处理};
    E --> F{Phase 5: 代理执行任务};
    F --> G{Phase 6: 结果返回与综合};
    G --> H{Phase 7: UI流式展示};
    H --> C;

    subgraph Phase 1: 初始化
        B_1[加载环境]
        B_2[创建会话状态]
    end

    subgraph Phase 2: UI渲染与配置
        C_1[渲染侧边栏: 模型/工具/代理选择]
        C_2[创建 UAgIConfig 对象]
        C_3[创建或加载 UAgI Team 实例]
        C_4[加载会话和聊天历史]
        C_5[显示聊天界面]
    end
    
    subgraph Phase 4: UAgI 核心处理
        E_1[UAgI接收请求]
        E_2[思考与规划]
        E_3[选择工具或代理]
        E_4[任务分派]
    end

    subgraph Phase 5: 代理执行任务
        F_1[专业代理接收任务]
        F_2[代理独立思考]
        F_3[调用自身工具 (如: Exa, DuckDB)]
        F_4[生成中间结果]
    end

    B --> B_1 & B_2
    C --> C_1 & C_2 & C_3 & C_4 & C_5
    E --> E_1 & E_2 & E_3 & E_4
    F --> F_1 & F_2 & F_3 & F_4
```

### 8.1. UI 层 (`app.py`, `utils.py`, `uagi_app.css.py`)

- **职责**：负责所有用户交互、状态显示和输入处理。
- **核心技术**: `streamlit`
- **关键实现 (`app.py`)**:
    - **会话状态管理 (`st.session_state`)**: 这是 Streamlit 应用的生命线。`uagi` 实例、`session_id`、`messages`（聊天记录）等关键状态都存储在这里，以在每次脚本重跑时保持不变。
    - **组件化 UI (`utils.py`)**: 将 UI 的不同部分（如模型选择器、工具选择器、知识库小部件）封装成独立的异步函数，使主应用文件 (`app.py`) 更整洁。
    - **异步集成 (`nest_asyncio.apply()`)**: Streamlit 本身不是原生异步的。`nest_asyncio` 允许在 Streamlit 的同步执行流程中运行 `asyncio` 事件循环，这是调用 `agno` 异步方法（如 `uagi.arun()`）的关键。

### 8.2. 编排层 (`uagi.py`)

- **职责**：作为系统的“大脑”，负责创建和配置核心的 `UAgI` 实例。
- **核心技术**: `agno.team`
- **关键实现 (`create_uagi` 函数)**:
    - **动态配置 (`UAgIConfig`)**: 使用一个 `dataclass` 来接收来自 UI 的配置（用户 ID、模型、工具、Agents），使得 `UAgI` 的创建过程灵活且类型安全。
    - **UAgI Team 实例化**:
        - **`mode="coordinate"`**: 这是 `agno` Team 的关键模式。它告诉 `UAgI` 实例，它的角色是作为**协调者**或**主管**。当接收到复杂任务时，它不会自己执行，而是分析任务并将其委派给其 `members`（成员 Agents）中最合适的一个。
        - **`description` 和 `instructions`**: 这些长文本提示（prompts）是塑造 `UAgI` 行为的核心。它们定义了它的身份、目标、决策逻辑。

### 8.3. 执行层 (`agents.py`, `tools.py`, `uagi_app.factories.py`)

- **职责**：定义具体的执行单元——专职 Agent 和它们可以使用的工具。
- **核心技术**: `agno.agent`, `agno.tools`
- **关键实现**:
    - **工厂模式 (`uagi_app.factories.py`)**: 使用 `AgentFactory` 和 `ToolFactory` 来注册和创建 Agent 与 Tool 实例。这使得系统高度可扩展，添加新的 Agent 或 Tool 无需修改核心逻辑。
    - **专职 Agent (`agents.py`)**: 每个 Agent 都有自己独特的、高度专业化的提示和专用工具。这种权限分离是构建安全、可靠多 Agent 系统的关键原则。
    - **工具集 (`tools.py`)**: 定义了可供 Agent 使用的各种工具。

### 8.4. 数据持久化层 (`uagi.py`)

- **职责**：负责存储和检索所有需要跨会话保留的数据。
- **核心技术**: `agno.storage`, `agno.memory`, `agno.knowledge`
- **关键实现**:
    - **会话存储 (`uagi_storage`)**: 使用 `agno.storage.sqlite.SqliteStorage` 存储会话元数据和聊天记录。
    - **记忆系统 (`uagi_memory`)**: 使用 `agno.memory.v2.db.sqlite.SqliteMemoryDb` 存储用户记忆和 Agent 的工作记忆。
    - **知识库 (`uagi_knowledge`)**: 使用 `agno.vectordb.lancedb.LanceDb` 作为向量数据库，实现 RAG 功能。

## 9. 核心工作流

以用户请求“分析一个 CSV 文件...”为例，追踪其在系统中的完整流程：

1.  **UI 层 (`app.py`)**: 用户输入请求，请求被添加到会话状态中。
2.  **编排层 (`uagi.py`)**: `UAgI` Team 接收到请求，分析后决定将任务委派给 `data_analyst` Agent。
3.  **执行层 (`agents.py`)**: `data_analyst` Agent 被激活，使用其 `DuckDbTools` 工具来执行 SQL 查询。
4.  **返回与整合**: `data_analyst` 将分析结果返回给 `UAgI`，`UAgI` 综合结果并生成最终回复。
5.  **UI 显示**: UI 层以流式方式展示思考过程、工具调用和最终的文本回复。
6.  **持久化**: 所有交互记录被自动保存到 SQLite 数据库中。

## 10. 贡献者指南

我们欢迎社区为 UAgI 项目做出贡献！以下是关于如何扩展项目功能的指南。

### 10.1. 添加一个新的 Agent

得益于工厂模式，添加新 Agent 的过程非常简单：

1.  **打开 `agents.py` 文件**。
2.  **定义一个新的创建函数**：编写一个函数，该函数接收 `model`, `memory`, `knowledge` 作为参数，并返回一个配置好的 `agno.Agent` 实例。
3.  **注册 Agent**：使用 `@AgentFactory.register("your_agent_name")` 装饰器将你的函数注册到工厂中。`"your_agent_name"` 应该是 Agent 的唯一标识符。

**示例**:
```python
# In agents.py

from uagi_app.factories import AgentFactory
from agno.agent import Agent
from agno.tools.your_tool import YourTool

@AgentFactory.register("story_writer")
def create_story_writer_agent(model: Model, memory: Memory, knowledge: AgentKnowledge) -> Agent:
    return Agent(
        name="故事作家",
        role="创作引人入胜的短篇故事",
        model=deepcopy(model),
        memory=memory,
        tools=[YourTool()],
        description="你是一位富有想象力的故事作家...",
        instructions=[
            "...",
        ],
    )
```

4.  **更新常量**: 打开 `uagi_app.constants.py` 文件，将你的新 Agent 添加到 `AGENT_OPTIONS` 字典中，这样它就会出现在 UI 的侧边栏。

```python
# In uagi_app.constants.py

AGENT_OPTIONS = {
    # ... existing agents
    "故事作家": "story_writer",
}
```

### 10.2. 添加一个新的 Tool

添加新 Tool 的流程与添加 Agent 类似：

1.  **打开 `tools.py` 文件**。
2.  **定义一个新的创建函数**：编写一个返回 `agno.tools.Toolkit` 实例的函数。
3.  **注册 Tool**：使用 `@ToolFactory.register("your_tool_name")` 装饰器注册你的函数。

**示例**:
```python
# In tools.py

from uagi_app.factories import ToolFactory
from agno.tools import Toolkit
from agno.tools.your_tool import YourCustomToolkit

@ToolFactory.register("your_tool_name")
def create_your_tool_toolkit() -> Toolkit:
    return YourCustomToolkit(some_config="value")
```

4.  **更新常量**: 打开 `uagi_app.constants.py` 文件，将你的新 Tool 添加到 `TOOL_OPTIONS` 字典中。

```python
# In uagi_app.constants.py

TOOL_OPTIONS = {
    # ... existing tools
    "你的新工具": "your_tool_name",
}
```

### 10.3. 代码风格

项目遵循 **PEP 8** 代码风格指南。请在提交代码前使用 `black` 或 `ruff` 等工具进行格式化。

### 10.4. 运行测试

项目包含一套单元测试，以确保核心功能的稳定性和正确性。我们鼓励在提交代码前运行所有测试。

要运行测试，请在项目根目录下执行以下命令：

```bash
python -m unittest discover tests
```

### 10.5. 提交流程

1.  **Fork** 项目仓库。
2.  创建一个新的**特性分支** (`git checkout -b feature/YourFeature`)。
3.  进行修改并**提交** (`git commit -m 'Add some feature'`)。
4.  将你的分支**推送**到你的 Fork (`git push origin feature/YourFeature`)。
5.  创建一个 **Pull Request**。
