"""LLM Skill — 红皇后对话引擎
调用 MiMo API (OpenAI-compatible) 生成角色回复
"""

import requests
from typing import Optional


class LLM:
    def __init__(self, base_url: str, api_key: str, model: str = "mimo-v2.5-pro"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.conversation_history: list[dict] = []

    def set_system_prompt(self, prompt: str):
        """设置系统人格 prompt"""
        self.conversation_history = [{"role": "system", "content": prompt}]

    def chat(self, user_text: str, visual_context: Optional[str] = None) -> str:
        """发送消息，获取红皇后的回复"""
        # 如果有视觉上下文，拼接到用户消息里
        content = user_text
        if visual_context:
            content = f"[摄像头画面描述: {visual_context}]\n\n用户说: {user_text}"

        self.conversation_history.append({"role": "user", "content": content})

        # 保持对话历史不超过 20 轮，避免 token 过长
        if len(self.conversation_history) > 41:  # 1 system + 20 rounds * 2
            self.conversation_history = (
                self.conversation_history[:1] + self.conversation_history[-40:]
            )

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "api-key": self.api_key,
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": self.conversation_history,
                "temperature": 0.7,
                "max_tokens": 512,
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        reply = data["choices"][0]["message"]["content"]
        self.conversation_history.append({"role": "assistant", "content": reply})
        return reply

    def reset(self):
        """重置对话历史（保留 system prompt）"""
        if self.conversation_history:
            self.conversation_history = self.conversation_history[:1]
        else:
            self.conversation_history = []
