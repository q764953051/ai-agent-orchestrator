"""Agent 核心模块 - 声明式 Agent 定义与执行"""

import yaml
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path

from .router import ModelRouter
from .context import ContextManager
from .tools import ToolRegistry
from .plugins import PluginManager


@dataclass
class AgentConfig:
    """Agent 配置"""
    name: str
    description: str
    model: Dict[str, Any]
    tools: List[str]
    context: Dict[str, Any]
    system_prompt: Optional[str] = None


@dataclass
class AgentResult:
    """Agent 执行结果"""
    output: str
    tokens_used: int
    model_used: str
    tool_calls: List[Dict] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class Agent:
    """AI Agent 核心类"""

    def __init__(self, config: AgentConfig):
        self.config = config
        self.router = ModelRouter(config.model)
        self.context = ContextManager(config.context)
        self.tools = ToolRegistry()
        self.plugins = PluginManager()

        # 注册配置中的工具
        for tool_name in config.tools:
            if self.tools.has(tool_name):
                self.tools.register(tool_name)

    @classmethod
    def from_yaml(cls, path: str) -> "Agent":
        """从 YAML 配置文件创建 Agent"""
        with open(path, "r", encoding="utf-8") as f:
            config_dict = yaml.safe_load(f)

        config = AgentConfig(
            name=config_dict["name"],
            description=config_dict.get("description", ""),
            model=config_dict.get("model", {}),
            tools=config_dict.get("tools", []),
            context=config_dict.get("context", {}),
            system_prompt=config_dict.get("system_prompt")
        )

        return cls(config)

    async def run(self, user_input: str, **kwargs) -> AgentResult:
        """执行用户请求"""
        # 构建消息
        messages = self._build_messages(user_input)

        # 压缩上下文（如果需要）
        if self.context.should_compress():
            messages = await self.context.compress(messages)

        # 选择模型
        model = self.router.select_model()

        # 调用 LLM
        response = await self._call_llm(model, messages, **kwargs)

        # 处理工具调用
        if response.get("tool_calls"):
            tool_results = await self._execute_tools(response["tool_calls"])
            messages.extend(tool_results)

            # 再次调用 LLM 获取最终结果
            response = await self._call_llm(model, messages, **kwargs)

        # 更新上下文
        self.context.add_message({"role": "user", "content": user_input})
        self.context.add_message({"role": "assistant", "content": response["output"]})

        return AgentResult(
            output=response["output"],
            tokens_used=response.get("tokens_used", 0),
            model_used=model,
            tool_calls=response.get("tool_calls", []),
            metadata=response.get("metadata", {})
        )

    def _build_messages(self, user_input: str) -> List[Dict]:
        """构建消息列表"""
        messages = []

        # 系统提示词
        if self.config.system_prompt:
            messages.append({
                "role": "system",
                "content": self.config.system_prompt
            })

        # 历史消息
        messages.extend(self.context.get_history())

        # 用户输入
        messages.append({"role": "user", "content": user_input})

        return messages

    async def _call_llm(self, model: str, messages: List[Dict], **kwargs) -> Dict:
        """调用 LLM"""
        # 这里会根据模型路由到对应的提供商
        # 实际实现会调用相应的 API
        return {
            "output": f"[{model}] Response placeholder",
            "tokens_used": 100,
            "tool_calls": [],
            "metadata": {}
        }

    async def _execute_tools(self, tool_calls: List[Dict]) -> List[Dict]:
        """执行工具调用"""
        results = []
        for call in tool_calls:
            tool_name = call.get("name")
            tool_args = call.get("arguments", {})

            if self.tools.has(tool_name):
                result = await self.tools.execute(tool_name, **tool_args)
                results.append({
                    "role": "tool",
                    "content": str(result),
                    "tool_call_id": call.get("id")
                })

        return results

    def register_plugin(self, plugin_name: str):
        """注册插件"""
        self.plugins.load(plugin_name)

    def list_tools(self) -> List[str]:
        """列出可用工具"""
        return self.tools.list_registered()
