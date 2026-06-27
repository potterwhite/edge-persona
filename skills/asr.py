"""ASR Skill — 语音识别
调用 MiMo ASR API (chat/completions + input_audio)
"""

import base64
import io
import struct
import requests
import numpy as np


class ASR:
    def __init__(self, base_url: str, api_key: str, model: str = "mimo-v2.5-asr"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def _numpy_to_wav_bytes(self, audio: np.ndarray, sample_rate: int = 16000) -> bytes:
        """将 numpy 音频数据转为 WAV bytes"""
        if audio.ndim > 1:
            audio = audio.flatten()
        if audio.dtype == np.float32 or audio.dtype == np.float64:
            audio = (audio * 32767).astype(np.int16)

        buf = io.BytesIO()
        num_samples = len(audio)
        data_size = num_samples * 2
        buf.write(b"RIFF")
        buf.write(struct.pack("<I", 36 + data_size))
        buf.write(b"WAVE")
        buf.write(b"fmt ")
        buf.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
        buf.write(b"data")
        buf.write(struct.pack("<I", data_size))
        buf.write(audio.tobytes())
        return buf.getvalue()

    def transcribe(self, audio: np.ndarray, sample_rate: int = 16000, language: str = "zh") -> str:
        """将音频数据转为文字 — MiMo ASR 走 chat/completions"""
        wav_bytes = self._numpy_to_wav_bytes(audio, sample_rate)
        audio_b64 = base64.b64encode(wav_bytes).decode("utf-8")

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "api-key": self.api_key,
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_audio",
                                "input_audio": {
                                    "data": f"data:audio/wav;base64,{audio_b64}"
                                },
                            }
                        ],
                    }
                ],
                "asr_options": {"language": language},
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()

        # 返回识别出的文字（在 assistant message 的 content 里）
        choices = data.get("choices", [])
        if choices:
            return choices[0].get("message", {}).get("content", "").strip()
        return ""

    def transcribe_file(self, file_path: str, language: str = "zh") -> str:
        """从文件转录"""
        with open(file_path, "rb") as f:
            audio_bytes = f.read()
        audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

        # 判断格式
        mime = "audio/wav" if file_path.endswith(".wav") else "audio/mpeg"

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "api-key": self.api_key,
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_audio",
                                "input_audio": {
                                    "data": f"data:{mime};base64,{audio_b64}"
                                },
                            }
                        ],
                    }
                ],
                "asr_options": {"language": language},
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices", [])
        if choices:
            return choices[0].get("message", {}).get("content", "").strip()
        return ""
