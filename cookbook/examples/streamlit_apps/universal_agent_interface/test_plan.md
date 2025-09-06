# UAgI 项目测试计划

本文档概述了为 Universal Agent Interface (UAgI) 项目的核心功能创建和执行测试的计划。

## 1. 目标

*   确保项目所有核心功能的正确性和稳定性。
*   为未来的开发和重构提供安全保障。
*   验证 `README.md` 中描述的功能是否按预期工作。

## 2. 现有测试分析

通过对 `tests` 目录的分析，我们发现：

*   **已覆盖**:
    *   `uagi_app/agents.py`: 代理创建。
    *   `uagi_app/factories.py`: `AgentFactory` 和 `ToolFactory`。
    *   `uagi_app/tools.py`: 工具创建。
*   **部分覆盖**:
    *   `uagi_app/utils.py`: 仅测试了 `is_json` 和 `run_agent_and_stream`。
*   **未覆盖**:
    *   `uagi_app/uagi.py`: 核心的 `Team` 创建和配置逻辑。
    *   `uagi_app/app.py`: Streamlit 应用主入口和UI工作流。
    *   `uagi_app/workflow.py`: 核心工作流逻辑。
    *   数据持久化 (会话, 记忆, 知识库)。

## 3. 测试计划详情

### 3.1. 为 `uagi_app/uagi.py` 编写测试

*   **文件**: `tests/test_uagi.py`
*   **测试内容**:
    *   **`test_create_uagi_instance`**: 验证 `create_uagi` 函数是否能成功返回一个 `agno.Team` 实例。
    *   **`test_uagi_configuration`**: 验证传入的 `UAgIConfig` (模型, 工具, 代理) 是否被正确地应用到 `Team` 实例的相应属性上。

### 3.2. 为 `uagi_app/workflow.py` 编写测试

*   **文件**: `tests/test_workflow.py`
*   **测试内容**:
    *   首先需要分析 `uagi_app/workflow.py` 的功能。
    *   根据其功能设计并编写相应的单元测试。

### 3.3. 扩展 `tests/test_utils.py`

*   **文件**: `tests/test_utils.py`
*   **测试内容**:
    *   为 `selected_model`, `selected_tools`, `selected_agents` 等UI选择器函数编写测试，使用 `unittest.mock` 模拟 `st.sidebar.selectbox` 等调用。
    *   为 `knowledge_widget` 编写测试，模拟文件上传和URL输入。
    *   为 `session_selector` 和 `export_chat_history` 编写测试。

### 3.4. 为数据持久化编写测试

*   **文件**: `tests/test_persistence.py`
*   **测试内容**:
    *   **`test_session_storage`**: 测试会话的创建、保存和加载。
    *   **`test_user_memory`**: 测试用户记忆的写入和读取。
    *   **`test_knowledge_base`**: 测试向知识库添加文档和URL，并验证是否可以成功检索。

## 4. 执行与存档

1.  **执行所有测试**:
    ```bash
    python -m unittest discover tests
    ```
2.  **存档测试结果**:
    ```bash
    python -m unittest discover tests > test_results.txt 2>&1
