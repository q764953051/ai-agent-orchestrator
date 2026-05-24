"""CLI 入口 - 命令行界面"""

import asyncio
import click
from rich.console import Console
from rich.markdown import Markdown

from orchestrator import Agent

console = Console()


@click.group()
def cli():
    """AI Agent Orchestrator - 本地化 AI Agent 编排框架"""
    pass


@cli.command()
@click.argument("config_file")
def run(config_file: str):
    """运行 Agent"""
    console.print(f"[bold green]Loading agent from {config_file}...[/bold green]")

    agent = Agent.from_yaml(config_file)

    console.print(f"[bold blue]Agent: {agent.config.name}[/bold blue]")
    console.print(f"[dim]Description: {agent.config.description}[/dim]")
    console.print()

    # 交互式对话
    while True:
        try:
            user_input = console.input("[bold cyan]You: [/bold cyan]")

            if user_input.lower() in ["exit", "quit", "q"]:
                console.print("[bold yellow]Goodbye![/bold yellow]")
                break

            # 执行
            result = asyncio.run(agent.run(user_input))

            # 显示结果
            console.print()
            console.print("[bold green]Assistant:[/bold green]")
            console.print(Markdown(result.output))
            console.print()

            # 显示 token 使用情况
            console.print(f"[dim]Tokens: {result.tokens_used} | Model: {result.model_used}[/dim]")
            console.print()

        except KeyboardInterrupt:
            console.print("\n[bold yellow]Goodbye![/bold yellow]")
            break
        except Exception as e:
            console.print(f"[bold red]Error: {e}[/bold red]")


@cli.command()
def list_tools():
    """列出可用工具"""
    from orchestrator.tools import ToolRegistry

    registry = ToolRegistry()
    tools = registry.list_registered()

    console.print("[bold]Available Tools:[/bold]")
    for tool in tools:
        tool_def = registry.get_tool(tool)
        console.print(f"  - {tool}: {tool_def.description}")


@cli.command()
def list_plugins():
    """列出可用插件"""
    from orchestrator.plugins import PluginManager

    manager = PluginManager()

    console.print("[bold]Installed Plugins:[/bold]")
    for plugin in manager.list_installed():
        console.print(f"  - {plugin}")

    console.print()
    console.print("[bold]Available Community Plugins:[/bold]")
    for plugin in manager.list_available():
        console.print(f"  - {plugin}")


@cli.command()
@click.argument("plugin_name")
def install_plugin(plugin_name: str):
    """安装插件"""
    from orchestrator.plugins import PluginManager

    manager = PluginManager()
    manager.install(plugin_name)
    console.print(f"[bold green]Installed {plugin_name}[/bold green]")


if __name__ == "__main__":
    cli()
