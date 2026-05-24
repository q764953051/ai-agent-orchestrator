"""工具注册中心 - 统一工具管理"""

from typing import Dict, List, Optional, Any, Callable, Awaitable
from dataclasses import dataclass, field
import importlib
import os


@dataclass
class Tool:
    """工具定义"""
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable[..., Awaitable[Any]]
    category: str = "general"
    requires_auth: bool = False


class ToolRegistry:
    """工具注册中心"""

    # 内置工具
    BUILT_IN_TOOLS = {
        "file_read": {
            "description": "读取文件内容",
            "parameters": {
                "path": {"type": "string", "description": "文件路径"}
            }
        },
        "file_write": {
            "description": "写入文件内容",
            "parameters": {
                "path": {"type": "string", "description": "文件路径"},
                "content": {"type": "string", "description": "文件内容"}
            }
        },
        "terminal": {
            "description": "执行终端命令",
            "parameters": {
                "command": {"type": "string", "description": "要执行的命令"}
            }
        },
        "web_search": {
            "description": "Web 搜索",
            "parameters": {
                "query": {"type": "string", "description": "搜索关键词"}
            }
        },
        "api_call": {
            "description": "调用外部 API",
            "parameters": {
                "url": {"type": "string", "description": "API URL"},
                "method": {"type": "string", "description": "HTTP 方法"},
                "data": {"type": "object", "description": "请求数据"}
            }
        }
    }

    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self._load_built_in_tools()

    def _load_built_in_tools(self):
        """加载内置工具"""
        for tool_name, tool_config in self.BUILT_IN_TOOLS.items():
            self.register(
                tool_name,
                tool_config["description"],
                tool_config["parameters"]
            )

    def register(
        self,
        name: str,
        description: str = "",
        parameters: Dict[str, Any] = None,
        handler: Callable = None,
        category: str = "general"
    ):
        """注册工具"""
        if name in self.tools:
            return

        # 如果没有提供 handler，使用默认的
        if handler is None:
            handler = self._create_default_handler(name)

        tool = Tool(
            name=name,
            description=description or f"{name} tool",
            parameters=parameters or {},
            handler=handler,
            category=category
        )

        self.tools[name] = tool

    def _create_default_handler(self, name: str) -> Callable:
        """创建默认工具处理器"""
        async def default_handler(**kwargs):
            return {"status": "ok", "tool": name, "args": kwargs}
        return default_handler

    def has(self, name: str) -> bool:
        """检查工具是否存在"""
        return name in self.tools

    async def execute(self, name: str, **kwargs) -> Any:
        """执行工具"""
        if not self.has(name):
            raise ValueError(f"Tool {name} not found")

        tool = self.tools[name]
        return await tool.handler(**kwargs)

    def list_registered(self) -> List[str]:
        """列出已注册的工具"""
        return list(self.tools.keys())

    def get_tool(self, name: str) -> Optional[Tool]:
        """获取工具定义"""
        return self.tools.get(name)

    def unregister(self, name: str):
        """注销工具"""
        if name in self.tools:
            del self.tools[name]

    def load_from_directory(self, directory: str):
        """从目录加载自定义工具"""
        if not os.path.exists(directory):
            return

        for filename in os.listdir(directory):
            if filename.endswith(".py") and not filename.startswith("_"):
                module_name = filename[:-3]
                try:
                    spec = importlib.util.spec_from_file_location(
                        module_name,
                        os.path.join(directory, filename)
                    )
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)

                    # 查找并注册工具
                    if hasattr(module, "register"):
                        module.register(self)
                except Exception as e:
                    print(f"Failed to load tool {module_name}: {e}")
