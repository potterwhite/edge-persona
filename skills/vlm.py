"""VLM Skill — 视觉理解
调用 MiMo VLM API (OpenAI vision-compatible) 分析摄像头画面
"""

import base64
import cv2
import requests
import numpy as np


class VLM:
    def __init__(self, base_url: str, api_key: str, model: str = "mimo-v2-omni"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def _frame_to_base64(self, frame: np.ndarray) -> str:
        """OpenCV 帧转 base64"""
        _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        return base64.b64encode(buf.tobytes()).decode("utf-8")

    def describe(self, frame: np.ndarray, prompt: str = None) -> str:
        """分析摄像头画面，返回描述"""
        if prompt is None:
            prompt = (
                "你是一个监控AI。用简洁的中文描述你看到的画面。"
                "如果看到人，描述人的特征（身高、穿着、动作）。"
                "如果有异常情况，指出。保持客观、冷静。"
            )

        img_b64 = self._frame_to_base64(frame)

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
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_b64}"
                                },
                            },
                        ],
                    }
                ],
                "max_tokens": 256,
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
