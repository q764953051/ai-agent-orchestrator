"""上下文管理器 - 智能上下文压缩"""

from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
import json


@dataclass
class Message:
    """消息结构"""
    role: str
    content: str
    token_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


class ContextManager:
    """智能上下文管理器"""

    def __init__(self, config: Dict[str, Any]):
        self.max_history = config.get("max_history", 50)
        self.auto_compress = config.get("auto_compress", True)
        self.compress_threshold = config.get("compress_threshold", 80000)
        self.history: List[Message] = []
        self.compressed_summary: Optional[str] = None
        self.total_tokens = 0

    def add_message(self, message: Dict[str, str]):
        """添加消息到历史"""
        msg = Message(
            role=message["role"],
            content=message["content"],
            token_count=self._count_tokens(message["content"])
        )

        self.history.append(msg)
        self.total_tokens += msg.token_count

        # 超过历史限制时移除旧消息
        if len(self.history) > self.max_history:
            removed = self.history.pop(0)
            self.total_tokens -= removed.token_count

    def get_history(self) -> List[Dict[str, str]]:
        """获取历史消息"""
        messages = []

        # 添加压缩摘要（如果有）
        if self.compressed_summary:
            messages.append({
                "role": "system",
                "content": f"历史对话摘要：{self.compressed_summary}"
            })

        # 添加当前历史
        for msg in self.history:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

        return messages

    def should_compress(self) -> bool:
        """判断是否需要压缩"""
        if not self.auto_compress:
            return False
        return self.total_tokens > self.compress_threshold

    async def compress(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """压缩上下文"""
        if not self.should_compress():
            return messages

        # 保留最近的消息
        recent_count = min(10, len(messages) // 4)
        recent_messages = messages[-recent_count:]
        old_messages = messages[:-recent_count]

        # 生成摘要
        summary = await self._generate_summary(old_messages)

        # 更新压缩摘要
        if self.compressed_summary:
            self.compressed_summary = f"{self.compressed_summary}\n{summary}"
        else:
            self.compressed_summary = summary

        # 重置历史，只保留最近消息
        self.history = []
        self.total_tokens = 0
        for msg in recent_messages:
            self.add_message(msg)

        return self.get_history()

    async def _generate_summary(self, messages: List[Dict[str, str]]) -> str:
        """生成消息摘要"""
        # 这里会调用 LLM 生成摘要
        # 简化版本：直接拼接关键信息
        summary_parts = []
        for msg in messages:
            if msg["role"] == "user":
                summary_parts.append(f"用户：{msg['content'][:100]}")
            elif msg["role"] == "assistant":
                summary_parts.append(f"助手：{msg['content'][:100]}")

        return "；".join(summary_parts[-5:])  # 只保留最后5条

    def _count_tokens(self, text: str) -> int:
        """估算 token 数量"""
        # 简化版本：按字符数估算
        # 实际应该使用 tiktoken 或其他 tokenizer
        return len(text) // 4

    def clear(self):
        """清空上下文"""
        self.history = []
        self.compressed_summary = None
        self.total_tokens = 0

    def get_token_count(self) -> int:
        """获取总 token 数"""
        return self.total_tokens

    def export_history(self) -> str:
        """导出历史为 JSON"""
        return json.dumps([
            {"role": msg.role, "content": msg.content}
            for msg in self.history
        ], ensure_ascii=False, indent=2)

    def import_history(self, json_str: str):
        """从 JSON 导入历史"""
        messages = json.loads(json_str)
        self.clear()
        for msg in messages:
            self.add_message(msg)
