"""TTS Skill — 语音合成
调用 MiMo TTS API (chat/completions + audio)
支持流式播放（pcm16）和非流式（wav）
支持预设语音：冰糖(女中), 茉莉(女), 苏打(男), 白桦(男), Mia(英女), Chloe(英女), Milo(英男), Dean(英男)
"""

import base64
import json
import subprocess
import tempfile
import os
import requests


class TTS:
    # 24kHz PCM16LE mono
    SAMPLE_RATE = 24000
    SAMPLE_WIDTH = 2  # 16-bit = 2 bytes
    CHANNELS = 1

    def __init__(self, base_url: str, api_key: str, model: str = "mimo-v2.5-tts"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def synthesize(self, text: str, voice: str = "冰糖", style: str = None) -> bytes:
        """非流式合成，返回 WAV bytes"""
        messages = self._build_messages(text, style)

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "api-key": self.api_key,
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": messages,
                "audio": {"format": "wav", "voice": voice},
            },
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        choices = data.get("choices", [])
        if choices:
            audio_data = choices[0].get("message", {}).get("audio", {})
            if audio_data and "data" in audio_data:
                return base64.b64decode(audio_data["data"])
        raise ValueError("TTS 响应中没有音频数据")

    def speak(self, text: str, voice: str = "冰糖", style: str = None):
        """流式合成并播放（低延迟）"""
        messages = self._build_messages(text, style)

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "api-key": self.api_key,
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": messages,
                "audio": {"format": "pcm16", "voice": voice},
                "stream": True,
            },
            stream=True,
            timeout=60,
        )
        resp.raise_for_status()

        # 启动 aplay 进程，接收 raw PCM 数据
        aplay = subprocess.Popen(
            [
                "aplay",
                "-f", "S16_LE",
                "-r", str(self.SAMPLE_RATE),
                "-c", str(self.CHANNELS),
                "-t", "raw",
                "-q",
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        try:
            for line in resp.iter_lines():
                if not line:
                    continue
                line = line.decode("utf-8")
                if not line.startswith("data: "):
                    continue
                payload = line[6:]
                if payload.strip() == "[DONE]":
                    break
                try:
                    chunk = json.loads(payload)
                    choices = chunk.get("choices", [])
                    if not choices:
                        continue
                    delta = choices[0].get("delta", {})
                    audio = delta.get("audio", {})
                    if audio and "data" in audio:
                        pcm_bytes = base64.b64decode(audio["data"])
                        aplay.stdin.write(pcm_bytes)
                except (json.JSONDecodeError, KeyError, IndexError, OSError):
                    continue
        finally:
            aplay.stdin.close()
            aplay.wait()

    def _build_messages(self, text: str, style: str = None) -> list:
        """构建 TTS 请求消息"""
        messages = []
        if style:
            messages.append({"role": "user", "content": style})
        else:
            messages.append({
                "role": "user",
                "content": "用平静、冷酷、命令式的语气说话，语速稍慢。"
            })
        messages.append({"role": "assistant", "content": text})
        return messages
