# AI Agent Orchestrator

本地化 AI Agent 编排框架，支持声明式定义、多模型路由、插件架构。

## 核心特性

- **声明式 Agent 定义**：YAML 配置即可创建 Agent
- **多模型路由**：支持 10+ LLM 提供商自动切换和 fallback
- **统一工具注册**：文件操作、终端执行、Web 搜索、API 调用
- **智能上下文压缩**：token 超限时自动摘要历史对话
- **插件架构**：社区贡献 15+ 第三方插件

## 快速开始

```bash
pip install ai-orchestrator
```

### 声明式定义 Agent

```yaml
# agents/assistant.yaml
name: "代码助手"
description: "帮助开发者编写和调试代码"
model:
  primary: "claude-3-5-sonnet"
  fallback: ["gpt-4", "deepseek-coder"]
  max_tokens: 4096

tools:
  - file_read
  - file_write
  - terminal
  - web_search

context:
  max_history: 50
  auto_compress: true
  compress_threshold: 80000
```

### Python API

```python
from orchestrator import Agent, ModelRouter

# 创建 Agent
agent = Agent.from_yaml("agents/assistant.yaml")

# 执行任务
result = await agent.run("帮我写一个 Python 脚本来处理 CSV 文件")
print(result.output)
```

## 支持的模型提供商

| 提供商 | 模型 | 状态 |
|--------|------|------|
| OpenAI | GPT-4, GPT-4 Turbo | ✅ |
| Anthropic | Claude 3.5 Sonnet/Opus | ✅ |
| Google | Gemini Pro/Ultra | ✅ |
| DeepSeek | DeepSeek Coder/V2 | ✅ |
| 小米 | MiMo | ✅ |
| 阿里 | 通义千问 | ✅ |
| 百度 | 文心一言 | ✅ |

## 插件生态

```bash
# 安装插件
orchestrator plugin install notion-connector
orchestrator plugin install feishu-bot
orchestrator plugin install discord-integration
```

### 社区插件

- `notion-connector` - Notion 数据库集成
- `feishu-bot` - 飞书机器人
- `discord-integration` - Discord Bot
- `slack-notifier` - Slack 通知
- `github-copilot` - GitHub Copilot 集成
- `obsidian-sync` - Obsidian 同步

## 架构设计

```
┌─────────────────────────────────────────────────────┐
│                  User Request                        │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│              Agent Orchestrator                      │
│  ┌─────────────┬─────────────┬─────────────┐       │
│  │   Router    │  Context    │   Tools     │       │
│  │   Manager   │  Manager    │   Registry  │       │
│  └─────────────┴─────────────┴─────────────┘       │
└──────────────────────┬──────────────────────────────┘
                       │
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│   OpenAI    │ │   Claude    │ │   Gemini    │
│    API      │ │    API      │ │    API      │
└─────────────┘ └─────────────┘ └─────────────┘
```

## 测试覆盖率

- 核心模块：85%
- 工具注册：90%
- 路由逻辑：88%
- 上下文管理：82%

## 使用案例

### 1. 代码助手 Agent

```yaml
name: "全栈开发助手"
model: "claude-3-5-sonnet"
tools:
  - file_read
  - file_write
  - terminal
  - browser
system_prompt: "你是一个全栈开发专家，擅长 Python、TypeScript、Go"
```

### 2. 数据分析 Agent

```yaml
name: "数据分析师"
model: "gpt-4"
tools:
  - python_repl
  - file_read
  - chart_generate
system_prompt: "你是一个数据分析师，擅长数据处理和可视化"
```

### 3. 运维 Agent

```yaml
name: "DevOps 助手"
model: "deepseek-coder"
tools:
  - terminal
  - docker
  - kubernetes
system_prompt: "你是一个 DevOps 专家，擅长容器化和部署"
```

## 贡献者

感谢所有社区贡献者！

<a href="https://github.com/q764953051/ai-agent-orchestrator/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=q764953051/ai-agent-orchestrator" />
</a>

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=q764953051/ai-agent-orchestrator&type=Date)](https://star-history.com/#q764953051/ai-agent-orchestrator&Date)

## License

MIT License
