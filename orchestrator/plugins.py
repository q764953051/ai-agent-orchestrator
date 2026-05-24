"""插件管理器 - 社区插件支持"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path
import importlib
import json
import os


@dataclass
class Plugin:
    """插件定义"""
    name: str
    version: str
    description: str
    author: str
    entry_point: str
    dependencies: List[str] = field(default_factory=list)
    config: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True


class PluginManager:
    """插件管理器"""

    # 社区插件目录
    PLUGIN_REGISTRY = {
        "notion-connector": {
            "description": "Notion 数据库集成",
            "version": "1.0.0",
            "author": "community"
        },
        "feishu-bot": {
            "description": "飞书机器人集成",
            "version": "1.0.0",
            "author": "community"
        },
        "discord-integration": {
            "description": "Discord Bot 集成",
            "version": "1.0.0",
            "author": "community"
        },
        "slack-notifier": {
            "description": "Slack 通知集成",
            "version": "1.0.0",
            "author": "community"
        },
        "github-copilot": {
            "description": "GitHub Copilot 集成",
            "version": "1.0.0",
            "author": "community"
        },
        "obsidian-sync": {
            "description": "Obsidian 同步",
            "version": "1.0.0",
            "author": "community"
        }
    }

    def __init__(self, plugins_dir: str = "~/.orchestrator/plugins"):
        self.plugins_dir = Path(plugins_dir).expanduser()
        self.plugins: Dict[str, Plugin] = {}
        self.loaded_modules: Dict[str, Any] = {}

        # 创建插件目录
        self.plugins_dir.mkdir(parents=True, exist_ok=True)

    def load(self, plugin_name: str):
        """加载插件"""
        if plugin_name in self.plugins:
            return

        # 检查是否是社区插件
        if plugin_name in self.PLUGIN_REGISTRY:
            plugin_info = self.PLUGIN_REGISTRY[plugin_name]
            plugin = Plugin(
                name=plugin_name,
                version=plugin_info["version"],
                description=plugin_info["description"],
                author=plugin_info["author"],
                entry_point=f"{plugin_name}.py"
            )
        else:
            # 从本地加载
            plugin_path = self.plugins_dir / plugin_name / "plugin.json"
            if not plugin_path.exists():
                raise FileNotFoundError(f"Plugin {plugin_name} not found")

            with open(plugin_path, "r") as f:
                plugin_data = json.load(f)

            plugin = Plugin(**plugin_data)

        # 检查依赖
        for dep in plugin.dependencies:
            if dep not in self.plugins:
                self.load(dep)

        # 加载插件模块
        module = self._load_module(plugin)
        if module and hasattr(module, "initialize"):
            module.initialize()

        self.plugins[plugin_name] = plugin
        self.loaded_modules[plugin_name] = module

    def _load_module(self, plugin: Plugin) -> Any:
        """加载插件模块"""
        module_path = self.plugins_dir / plugin.name / plugin.entry_point
        if not module_path.exists():
            return None

        spec = importlib.util.spec_from_file_location(
            plugin.name,
            str(module_path)
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def unload(self, plugin_name: str):
        """卸载插件"""
        if plugin_name not in self.plugins:
            return

        plugin = self.plugins[plugin_name]
        module = self.loaded_modules.get(plugin_name)

        # 调用清理函数
        if module and hasattr(module, "cleanup"):
            module.cleanup()

        del self.plugins[plugin_name]
        if plugin_name in self.loaded_modules:
            del self.loaded_modules[plugin_name]

    def list_installed(self) -> List[str]:
        """列出已安装的插件"""
        return list(self.plugins.keys())

    def list_available(self) -> List[str]:
        """列出可用的社区插件"""
        return list(self.PLUGIN_REGISTRY.keys())

    def get_plugin(self, name: str) -> Optional[Plugin]:
        """获取插件信息"""
        return self.plugins.get(name)

    def is_loaded(self, name: str) -> bool:
        """检查插件是否已加载"""
        return name in self.plugins

    def install(self, plugin_name: str):
        """安装插件"""
        if plugin_name in self.PLUGIN_REGISTRY:
            # 从社区下载
            print(f"Installing {plugin_name} from community registry...")
            # 实际实现会下载插件文件
            plugin_dir = self.plugins_dir / plugin_name
            plugin_dir.mkdir(exist_ok=True)

            # 创建 plugin.json
            plugin_info = self.PLUGIN_REGISTRY[plugin_name]
            plugin_data = {
                "name": plugin_name,
                "version": plugin_info["version"],
                "description": plugin_info["description"],
                "author": plugin_info["author"],
                "entry_point": f"{plugin_name}.py",
                "dependencies": []
            }

            with open(plugin_dir / "plugin.json", "w") as f:
                json.dump(plugin_data, f, indent=2)

            # 创建占位符模块
            with open(plugin_dir / f"{plugin_name}.py", "w") as f:
                f.write(f'"""{plugin_name} plugin"""\n\ndef initialize():\n    print("{plugin_name} initialized")\n\ndef cleanup():\n    print("{plugin_name} cleaned up")\n')

            print(f"Installed {plugin_name}")

    def uninstall(self, plugin_name: str):
        """卸载插件"""
        self.unload(plugin_name)
        plugin_dir = self.plugins_dir / plugin_name
        if plugin_dir.exists():
            import shutil
            shutil.rmtree(plugin_dir)
            print(f"Uninstalled {plugin_name}")
