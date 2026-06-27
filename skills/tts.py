"""TTS Skill — 语音合成
调用 MiMo TTS API (chat/completions + audio)
支持预设语音：冰糖(女中), 茉莉(女), 苏打(男), 白桦(男), Mia(英女), Chloe(英女), Milo(英男), Dean(英男)
"""

import base64
import subprocess
import tempfile
import os
import requests


class TTS:
    def __init__(self, base_url: str, api_key: str, model: str = "mimo-v2.5-tts"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def synthesize(self, text: str, voice: str = "冰糖", style: str = None) -> bytes:
        """文字转语音，返回 WAV bytes

        Args:
            text: 要合成的文字
            voice: 预设语音名 (冰糖/茉莉/苏打/白桦/Mia/Chloe/Milo/Dean)
            style: 风格指令，如 "冷酷、缓慢、命令式"
        """
        messages = []

        # user message: 风格控制（可选）
        if style:
            messages.append({"role": "user", "content": style})
        else:
            messages.append({"role": "user", "content": "用平静、冷酷、命令式的语气说话，语速稍慢。"})

        # assistant message: 要合成的文字
        messages.append({"role": "assistant", "content": text})

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "api-key": self.api_key,
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": messages,
                "audio": {
                    "format": "wav",
                    "voice": voice,
                },
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        # 从 response 中提取 base64 音频
        choices = data.get("choices", [])
        if choices:
            message = choices[0].get("message", {})
            audio_data = message.get("audio", {})
            if audio_data and "data" in audio_data:
                return base64.b64decode(audio_data["data"])

        raise ValueError("TTS 响应中没有音频数据")

    def speak(self, text: str, voice: str = "冰糖", style: str = None):
        """合成并播放语音"""
        audio_bytes = self.synthesize(text, voice, style)

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            tmp_path = f.name

        try:
            for player in ["aplay", "mpv", "ffplay -nodisp -autoexit"]:
                cmd = player.split()
                cmd.append(tmp_path)
                try:
                    subprocess.run(cmd, check=True, capture_output=True)
                    return
                except (FileNotFoundError, subprocess.CalledProcessError):
                    continue
            print("[TTS] 警告: 没有找到音频播放器，请安装 aplay/mpv/ffplay")
        finally:
            os.unlink(tmp_path)
