import json
import os
import re
from typing import Any, Dict, List, Optional

import streamlit as st
from agno.document import Document
from agno.document.reader import Reader
from agno.document.reader.csv_reader import CSVReader
from agno.document.reader.docx_reader import DocxReader
from agno.document.reader.pdf_reader import PDFReader
from agno.document.reader.text_reader import TextReader
from agno.document.reader.website_reader import WebsiteReader
from agno.memory.v2 import Memory, UserMemory
from agno.models.response import ToolExecution
from agno.run.response import RunEvent
from agno.team import Team
from agno.utils.log import logger
from .constants import AGENT_OPTIONS, MODEL_OPTIONS, TOOL_OPTIONS
from .uagi import UAgIConfig, create_uagi


async def initialize_session_state():
    logger.info(f"---*--- Initializing session state ---*---")
    if "uagi" not in st.session_state:
        st.session_state["uagi"] = None
    if "session_id" not in st.session_state:
        st.session_state["session_id"] = None
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    if "loaded_session_id" not in st.session_state:
        st.session_state["loaded_session_id"] = None
    if "total_tokens" not in st.session_state:
        st.session_state["total_tokens"] = 0
    if "prompt_tokens" not in st.session_state:
        st.session_state["prompt_tokens"] = 0
    if "completion_tokens" not in st.session_state:
        st.session_state["completion_tokens"] = 0


async def add_message(
    role: str,
    content: str,
    tool_calls: Optional[List[Dict[str, Any]]] = None,
    intermediate_steps_displayed: bool = False,
) -> None:
    """Safely add a message to the session state"""
    if role == "user":
        logger.info(f"👤  {role}: {content}")
    else:
        logger.info(f"🤖  {role}: {content}")
    st.session_state["messages"].append(
        {
            "role": role,
            "content": content,
            "tool_calls": tool_calls,
            "intermediate_steps_displayed": intermediate_steps_displayed,
        }
    )


async def selected_model() -> str:
    """Display a model selector in the sidebar."""
    selected_model_key = st.sidebar.selectbox(
        "选择一个模型",
        options=list(MODEL_OPTIONS.keys()),
        index=1,  # Default to gemini-2.5-flash
        key="model_selector",
    )
    model_id = MODEL_OPTIONS[selected_model_key]
    return model_id


async def selected_tools() -> List[str]:
    """Display a tool selector in the sidebar."""
    selected_tools = st.sidebar.multiselect(
        "选择工具",
        options=list(TOOL_OPTIONS.keys()),
        default=list(TOOL_OPTIONS.keys()),
        key="tool_selector",
    )
    return [TOOL_OPTIONS[tool] for tool in selected_tools]


async def selected_agents() -> List[str]:
    """Display a selector for agents in the sidebar."""
    selected_agents = st.sidebar.multiselect(
        "选择 Agent",
        options=list(AGENT_OPTIONS.keys()),
        default=list(AGENT_OPTIONS.keys()),
        key="agent_selector",
    )
    return [AGENT_OPTIONS[agent] for agent in selected_agents]


async def configure_max_turns() -> int:
    """Display a number input for max_turns in the sidebar."""
    max_turns = st.sidebar.number_input(
        "最大迭代次数",
        min_value=1,
        max_value=50,
        value=20,
        step=1,
        key="max_turns_input",
        help="设置在代理停止前可以执行的最大迭代次数。",
    )
    return int(max_turns)


async def show_user_memories(uagi_memory: Memory, user_id: str) -> None:
    """Show use memories in a streamlit container."""

    with st.container():
        user_memories = uagi_memory.get_user_memories(user_id=user_id)
        with st.expander(f"💭 {user_id} 的记忆", expanded=False):
            if len(user_memories) > 0:
                # Create a dataframe from the memories
                memory_data = {
                    "记忆": [memory.memory for memory in user_memories],
                    "主题": [
                        ", ".join(memory.topics) if memory.topics else ""
                        for memory in user_memories
                    ],
                    "最后更新": [
                        memory.last_updated.strftime("%Y-%m-%d %H:%M")
                        if memory.last_updated
                        else ""
                        for memory in user_memories
                    ],
                }

                # Display as a table with custom styling
                st.dataframe(
                    memory_data,
                    use_container_width=True,
                    column_config={
                        "记忆": st.column_config.TextColumn("记忆", width="medium"),
                        "主题": st.column_config.TextColumn("主题", width="small"),
                        "最后更新": st.column_config.TextColumn(
                            "最后更新", width="small"
                        ),
                    },
                    hide_index=True,
                )
            else:
                st.info("没有找到记忆，快来告诉我一些关于你的事吧！")

            col1, col2 = st.columns([0.5, 0.5])
            with col1:
                if st.button("清除所有记忆", key="clear_all_memories"):
                    await add_message("user", "清除我的所有记忆")
                    if "memory_refresh_count" not in st.session_state:
                        st.session_state.memory_refresh_count = 0
                    st.session_state.memory_refresh_count += 1
            with col2:
                if st.button("刷新记忆", key="refresh_memories"):
                    if "memory_refresh_count" not in st.session_state:
                        st.session_state.memory_refresh_count = 0
                    st.session_state.memory_refresh_count += 1


async def example_inputs() -> None:
    """Show example inputs on the sidebar."""
    with st.sidebar:
        st.markdown("#### :thinking_face: 试试我！")
        if st.button("你好"):
            await add_message(
                "user",
                "你好",
            )

        if st.button("我叫 Ava，住在格林威治村"):
            await add_message(
                "user",
                "我叫 Ava，住在格林威治村",
            )

        if st.button("计算披萨派对的费用"):
            await add_message(
                "user",
                "假设有25人参加派对，每人吃3片披萨，每张披萨有8片，每张披萨15.95美元。计算订购披萨的总费用。计算完总费用后，再加上20%的小费和10%的税。另外，请推荐一些我周围的好地方。",
            )

        if st.button("分析一个 CSV 文件"):
            await add_message(
                "user",
                "分析这个 CSV 文件，并告诉我最受欢迎的电影：https://agno-public.s3.amazonaws.com/demo_data/IMDB-Movie-Data.csv",
            )

        if st.button("把一句话翻译成表情符号"):
            await add_message(
                "user",
                "编写一个 Python 函数，将给定的句子翻译成表情符号，将“happy”、“sad”、“pizza”和“party”等词替换为相关的表情符号。用“I am happy because I am learning to build agents with Agno”这句话来测试它。",
            )

        if st.button("为什么猫喜欢盒子？"):
            await add_message(
                "user",
                "研究并报告关于猫为什么似乎无法抗拒纸板箱的科学解释。",
            )

        if st.button("巧克力股票甜度分析"):
            await add_message(
                "user",
                "对好时（Hershey's）和瑞士莲（Lindt）的股票进行财务分析，根据盈利能力、市场趋势和估值，建议哪家公司可能是更“甜”的投资选择。",
            )


async def about_agno():
    """Show information about Agno in the sidebar"""
    with st.sidebar:
        st.markdown("### 关于 Agno ✨")
        st.markdown("""
        Agno 是一个用于构建推理 Agent 的轻量级库。

        [GitHub](https://github.com/agno-agi/agno) | [文档](https://docs.agno.com)
        """)

        st.markdown("### 需要帮助？")
        st.markdown(
            "如果您有任何问题，请在 [Discord](https://agno.link/discord) 上联系我们，或在社区[论坛](https://agno.link/community)中发帖。"
        )


def is_json(myjson):
    """Check if a string is valid JSON"""
    try:
        json.loads(myjson)
    except (ValueError, TypeError):
        return False
    return True


def _display_tool_call_ui(
    tool_name: str,
    tool_args: Dict[str, Any],
    content: Any,
    metrics: Optional[Dict[str, Any]],
    is_history: bool,
):
    """Helper function to display a single tool call in the UI."""
    execution_time_str = "N/A"
    if metrics:
        try:
            execution_time = (
                metrics.get("time")
                if isinstance(metrics, dict)
                else getattr(metrics, "time", None)
            )
            if execution_time is not None:
                execution_time_str = f"{execution_time:.4f}s"
        except Exception as e:
            logger.error(f"获取工具指标时间时出错: {str(e)}")

    is_task_transfer = "transfer_task_to_member" in tool_name
    is_memory_task = "user_memory" in tool_name

    expander_title = "🛠️"
    if is_task_transfer:
        member_id = tool_args.get("member_id", "未知成员")
        expander_title = f"🔄 任务移交: {member_id.title()}"
    elif is_memory_task:
        expander_title = f"💭 更新记忆"
    else:
        expander_title = f"🛠️ {tool_name.replace('_', ' ').title()}"

    if execution_time_str != "N/A":
        expander_title += f" ({execution_time_str})"

    with st.expander(
        expander_title,
        expanded=not is_history,  # Live calls expanded, history collapsed
    ):
        # --- Argument Display ---
        if tool_args:
            if "query" in tool_args:
                st.code(tool_args["query"], language="sql")
            elif "code" in tool_args:
                st.code(tool_args["code"], language="python")
            elif "command" in tool_args:
                st.code(tool_args["command"], language="bash")

            other_args = {
                k: v
                for k, v in tool_args.items()
                if k not in ["query", "code", "command"]
            }
            if other_args:
                st.markdown("**参数:**")
                try:
                    st.json(other_args)
                except Exception:
                    st.write(other_args)

        # --- Result Display ---
        if content is not None:
            # The 'content' for historical tool calls can sometimes be a list containing a string.
            if isinstance(content, list) and len(content) == 1:
                content = content[0]

            st.markdown("**结果:**")
            try:
                if isinstance(content, str) and "Reasoning:" in content:
                    st.text(content)
                elif isinstance(content, str) and is_json(content):
                    st.json(content)
                else:
                    st.write(content)
            except Exception as e:
                logger.debug(f"无法显示工具内容: {e}")
                st.error("无法显示工具内容。")


def display_tool_calls(
    tool_calls_container, tools: List[Any], is_history: bool = False
):
    """Display tool calls in a streamlit container with expandable sections.

    Args:
        tool_calls_container: Streamlit container to display the tool calls
        tools: List of tool call objects or dictionaries
        is_history: Flag to indicate if the tool call is from history
    """
    logger.debug(f"--- Displaying tool calls (is_history={is_history}) ---")
    logger.debug(f"Received tools object: {tools}")

    if not tools:
        return

    try:
        for tool_call in tools:
            if tool_call is None:
                continue

            if isinstance(tool_call, dict):
                if "tool" in tool_call and isinstance(tool_call["tool"], dict):
                    details = tool_call["tool"]
                else:
                    details = tool_call

                tool_name = details.get("tool_name") or details.get("name", "未知工具")
                tool_args = details.get("tool_args") or details.get("args", {})
                content = details.get("result") or details.get("content")
                metrics = details.get("metrics")
            else:
                tool_name = getattr(
                    tool_call, "tool_name", getattr(tool_call, "name", "未知工具")
                )
                tool_args = getattr(
                    tool_call, "tool_args", getattr(tool_call, "args", {})
                )
                content = getattr(
                    tool_call, "result", getattr(tool_call, "content", None)
                )
                metrics = getattr(tool_call, "metrics", None)

            if not isinstance(tool_args, dict):
                tool_args = {}

            _display_tool_call_ui(tool_name, tool_args, content, metrics, is_history)
    except Exception as e:
        logger.error(f"显示工具调用时出错: {str(e)}", exc_info=True)
        tool_calls_container.error("无法显示工具结果")


def _handle_file_upload(uagi: Team, uploaded_file: Any):
    """Helper function to handle file uploads to the knowledge base."""
    alert = st.sidebar.info("正在处理文档...", icon="🧠")
    document_name = uploaded_file.name.split(".")[0]
    if f"{document_name}_uploaded" not in st.session_state:
        file_type = uploaded_file.name.split(".")[-1].lower()

        reader_map = {
            "pdf": PDFReader,
            "csv": CSVReader,
            "txt": TextReader,
            "docx": DocxReader,
        }
        reader_class = reader_map.get(file_type)

        if not reader_class:
            st.sidebar.error("不支持的文件类型")
            return

        reader: Reader = reader_class()
        uploaded_file_documents: List[Document] = reader.read(uploaded_file)
        if uploaded_file_documents:
            uagi.knowledge.load_documents(uploaded_file_documents, upsert=True)
        else:
            st.sidebar.error("无法读取文档")
        st.session_state[f"{document_name}_uploaded"] = True
    alert.empty()


async def knowledge_widget(uagi: Team) -> None:
    """Display a knowledge widget in the sidebar."""
    if uagi is None or uagi.knowledge is None:
        return

    # Add websites to knowledge base
    if "url_scrape_key" not in st.session_state:
        st.session_state["url_scrape_key"] = 0
    input_url = st.sidebar.text_input(
        "将 URL 添加到知识库",
        type="default",
        key=st.session_state["url_scrape_key"],
    )
    if st.sidebar.button("添加 URL"):
        if input_url:
            alert = st.sidebar.info("正在处理 URL...", icon="ℹ️")
            if f"{input_url}_scraped" not in st.session_state:
                scraper = WebsiteReader(max_links=2, max_depth=1)
                web_documents: List[Document] = scraper.read(input_url)
                if web_documents:
                    uagi.knowledge.load_documents(web_documents, upsert=True)
                else:
                    st.sidebar.error("无法读取网站")
                st.session_state[f"{input_url}_uploaded"] = True
            alert.empty()

    # Add documents to knowledge base
    if "file_uploader_key" not in st.session_state:
        st.session_state["file_uploader_key"] = 100
    uploaded_file = st.sidebar.file_uploader(
        "添加文档（.pdf、.csv、.txt 或 .docx）",
        key=st.session_state["file_uploader_key"],
    )
    if uploaded_file:
        _handle_file_upload(uagi, uploaded_file)

    # Load and delete knowledge
    if st.sidebar.button("🗑️ 删除知识"):
        uagi.knowledge.delete()
        st.sidebar.success("知识已删除！")


async def session_selector(uagi: Team, uagi_config: UAgIConfig) -> None:
    """Display a session selector in the sidebar, if a new session is selected, UAgI is restarted with the new session."""

    if not uagi.storage:
        return

    try:
        # Get all agent sessions.
        uagi_sessions = uagi.storage.get_all_sessions()
        if not uagi_sessions:
            st.sidebar.info("未找到已保存的会话。")
            return

        # Get session names if available, otherwise use IDs.
        sessions_list = []
        for session in uagi_sessions:
            session_id = session.session_id
            session_name = (
                session.session_data.get("session_name", None)
                if session.session_data
                else None
            )
            display_name = session_name if session_name else session_id
            sessions_list.append({"id": session_id, "display_name": display_name})

        # Display session selector.
        st.sidebar.markdown("#### 💬 会话")
        selected_session = st.sidebar.selectbox(
            "会话",
            options=[s["display_name"] for s in sessions_list],
            key="session_selector",
            label_visibility="collapsed",
        )
        # Find the selected session ID.
        selected_session_id = next(
            s["id"] for s in sessions_list if s["display_name"] == selected_session
        )
        # Update the agent session if it has changed.
        if st.session_state["session_id"] != selected_session_id:
            logger.info(f"---*--- 正在加载 UAgI 会话: {selected_session_id} ---*---")
            st.session_state["uagi"] = create_uagi(
                config=uagi_config,
                session_id=selected_session_id,
            )
            st.rerun()

        # Show the rename session widget.
        container = st.sidebar.container()
        session_row = container.columns([3, 1], vertical_alignment="center")

        # Initialize session_edit_mode if needed.
        if "session_edit_mode" not in st.session_state:
            st.session_state.session_edit_mode = False

        # Show the session name.
        with session_row[0]:
            if st.session_state.session_edit_mode:
                new_session_name = st.text_input(
                    "会话名称",
                    value=uagi.session_name,
                    key="session_name_input",
                    label_visibility="collapsed",
                )
            else:
                st.markdown(f"会话名称: **{uagi.session_name}**")

        # Show the rename session button.
        with session_row[1]:
            if st.session_state.session_edit_mode:
                if st.button("✓", key="save_session_name", type="primary"):
                    if new_session_name:
                        uagi.rename_session(new_session_name)
                        st.session_state.session_edit_mode = False
                        container.success("已重命名！")
                        # Trigger a rerun to refresh the sessions list
                        st.rerun()
            else:
                if st.button("✎", key="edit_session_name"):
                    st.session_state.session_edit_mode = True
        
        if st.button("🗑️ 删除当前会话", key="delete_session"):
            current_session_id = uagi.session_id
            uagi.storage.delete_session(current_session_id)
            st.success("会话已删除！")
            # Check if there are any sessions left
            remaining_sessions = uagi.storage.get_all_sessions()
            if not remaining_sessions:
                restart_uagi()
            else:
                st.rerun()
    except Exception as e:
        logger.error(f"会话选择器出错: {str(e)}")
        st.sidebar.error("加载会话失败")


def export_chat_history():
    """Export chat history in markdown format.

    Returns:
        str: Formatted markdown string of the chat history
    """
    if "messages" not in st.session_state or not st.session_state["messages"]:
        return f"# UAgI - 聊天记录\n\n没有可导出的消息。"

    chat_text = f"# UAgI - 聊天记录\n\n"
    for msg in st.session_state["messages"]:
        role_label = "🤖 助手" if msg["role"] == "assistant" else "👤 用户"
        chat_text += f"### {role_label}\n{msg['content']}\n\n"

        # Include tool calls if present
        if msg.get("tool_calls"):
            chat_text += "#### 工具调用:\n"
            for i, tool_call in enumerate(msg["tool_calls"]):
                tool_name = getattr(tool_call, 'tool_name', getattr(tool_call, 'name', "未知工具"))
                tool_args = getattr(tool_call, 'tool_args', getattr(tool_call, 'args', {}))
                content = getattr(tool_call, 'result', None)
                chat_text += f"**{i + 1}. {tool_name}**\n\n"
                if tool_args:
                    # Safely convert args to json string
                    try:
                        args_str = json.dumps(tool_args, indent=2)
                        chat_text += f"参数: ```json\n{args_str}\n```\n\n"
                    except TypeError:
                        chat_text += f"参数: ```\n{tool_args}\n```\n\n"
                if content:
                    chat_text += f"结果: ```\n{content}\n```\n\n"

    return chat_text


import datetime
async def utilities_widget(uagi: Team, uagi_config: UAgIConfig) -> None:
    """Display a utilities widget in the sidebar."""
    st.sidebar.markdown("#### 🛠️ 实用工具")
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("🔄 开始新聊天"):
            restart_uagi()
    with col2:
        if st.button(":file_folder: 导出聊天记录"):
            history = export_chat_history()
            log_dir = "logs"
            os.makedirs(log_dir, exist_ok=True)

            # Get the first user message
            first_user_message = ""
            for msg in st.session_state["messages"]:
                if msg["role"] == "user":
                    first_user_message = msg["content"]
                    break
            
            # Sanitize the first message to be used as a filename
            sanitized_message = re.sub(r'[\\/*?:"<>|]', "", first_user_message)[:50]

            # Get the model name
            model_name = uagi_config.model_id.replace(":", "_")

            # Get the current date
            current_date = datetime.datetime.now().strftime("%Y%m%d")

            # Create the filename
            fn = f"{log_dir}/{sanitized_message}_{model_name}_{current_date}.md"

            with open(fn, "w", encoding="utf-8") as f:
                f.write(history)
            st.sidebar.success(f"聊天记录已导出到 {fn}！")


def restart_uagi():
    logger.debug("---*--- Restarting UAgI ---*---")
    st.session_state["uagi"] = None
    st.session_state["session_id"] = None
    st.session_state["messages"] = []
    st.session_state["loaded_session_id"] = None
    if "url_scrape_key" in st.session_state:
        st.session_state["url_scrape_key"] += 1
    if "file_uploader_key" in st.session_state:
        st.session_state["file_uploader_key"] += 1
    st.rerun()


def parse_plans(markdown_text: str) -> List[str]:
    """Parses the markdown output from the planner agent into a list of plans."""
    plans = re.findall(r"### (方案.*?)(?=### 方案|$)", markdown_text, re.DOTALL)
    return [plan.strip() for plan in plans]


async def run_agent_and_stream(
    uagi: Team,
    user_message: str,
    tool_calls_container: st.container,
    resp_container: st.container,
) -> Dict[str, Any]:
    """Generic function to run an agent and stream its response to the UI."""
    response_content = ""
    final_response_data = {}
    try:
        run_response = await uagi.arun(
            user_message, stream=True, stream_intermediate_steps=True
        )
        async for resp_chunk in run_response:
            if hasattr(resp_chunk, "tool") and resp_chunk.tool is not None:
                display_tool_calls(tool_calls_container, [resp_chunk.tool])
            if (
                resp_chunk.event == RunEvent.run_response_content
                and resp_chunk.content is not None
            ):
                response_content += resp_chunk.content
                resp_container.markdown(response_content)

        final_response_content = response_content
        if uagi.run_response and uagi.run_response.content and not final_response_content:
            final_response_content = uagi.run_response.content
            resp_container.markdown(final_response_content)

        final_response_data = {
            "content": final_response_content,
            "tools": uagi.run_response.tools if uagi.run_response else None,
        }
        if uagi.run_response and uagi.run_response.metrics:
            metrics = uagi.run_response.metrics
            prompt_tokens = metrics.get("prompt_tokens", 0)
            completion_tokens = metrics.get("completion_tokens", 0)
            total_tokens = metrics.get("total_tokens", 0)

            # Handle cases where token counts might be returned as lists
            if isinstance(prompt_tokens, list):
                prompt_tokens = prompt_tokens[0] if prompt_tokens else 0
            if isinstance(completion_tokens, list):
                completion_tokens = completion_tokens[0] if completion_tokens else 0
            if isinstance(total_tokens, list):
                total_tokens = total_tokens[0] if total_tokens else 0

            st.session_state["prompt_tokens"] += prompt_tokens
            st.session_state["completion_tokens"] += completion_tokens
            st.session_state["total_tokens"] += total_tokens

        await add_message(
            "assistant", final_response_data["content"], final_response_data["tools"]
        )
    except Exception as e:
        logger.error(f"Error during agent run: {str(e)}", exc_info=True)
        error_message = f"Sorry, I encountered an error: {str(e)}"
        await add_message("assistant", error_message)
        st.error(error_message)
        final_response_data = {"content": error_message, "tools": None}
    return final_response_data
