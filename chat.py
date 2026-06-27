#!/usr/bin/env python3
"""
Red Queen 交互对话脚本
用法: python3 chat.py          # 纯文字模式
      python3 chat.py --voice  # 语音模式（ASR输入 + TTS输出）
quit 退出, reset 重置对话, voice 切换TTS语音
"""

import sys
import time
import yaml
from skills.llm import LLM
from skills.tts import TTS


def detect_camera():
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, _ = cap.read()
            cap.release()
            return ret
    except Exception:
        pass
    return False


def build_system_prompt(persona: dict, has_camera: bool, input_mode: str) -> str:
    base = persona["system_prompt"]

    cam_note = (
        "- 摄像头：已连接，你可以通过摄像头看到面前的人"
        if has_camera else
        "- 摄像头：**未连接**，你没有视觉能力\n"
        "- 当用户问你在看什么时，诚实回答你看不到\n"
        "- 不要编造摄像头画面描述"
    )

    if input_mode == "asr":
        input_note = "- 用户通过语音（ASR）输入，语音识别可能有错字，结合上下文理解"
    else:
        input_note = "- 用户通过键盘输入"

    return base + f"\n\n## 硬件状态\n{cam_note}\n{input_note}"


def record_asr(asr, tts, voices, voice_idx, config):
    """录音并返回识别文字，同时播放提示音"""
    import sounddevice as sd
    import numpy as np

    audio_cfg = config["audio"]
    print("🎤 录音中...")
    audio = sd.rec(
        int(audio_cfg["record_seconds"] * audio_cfg["sample_rate"]),
        samplerate=audio_cfg["sample_rate"],
        channels=audio_cfg["channels"],
        dtype="float32",
    )
    sd.wait()
    print("🎤 识别中...")

    try:
        text = asr.transcribe(audio, audio_cfg["sample_rate"])
        return text
    except Exception as e:
        print(f"[ASR 错误] {e}")
        return None


def main():
    # 解析参数
    voice_mode = "--voice" in sys.argv

    config = yaml.safe_load(open("config.yaml"))
    persona = yaml.safe_load(open("personas/red_queen.yaml"))
    api = config["api"]

    llm = LLM(api["base_url"], api["api_key"], config["models"]["llm"])
    tts = TTS(api["base_url"], api["api_key"], config["models"]["tts"])

    has_camera = detect_camera()
    input_mode = "asr" if voice_mode else "keyboard"
    system_prompt = build_system_prompt(persona, has_camera, input_mode)
    llm.set_system_prompt(system_prompt)

    voices = ["冰糖", "茉莉", "苏打", "白桦"]
    voice_idx = 0

    # ASR（仅语音模式）
    asr = None
    if voice_mode:
        from skills.asr import ASR
        asr = ASR(api["base_url"], api["api_key"], config["models"]["asr"])

    cam_status = "✅ 已连接" if has_camera else "❌ 未连接"
    mode_label = "语音 (ASR+TTS)" if voice_mode else "键盘 (text+TTS)"

    print("=" * 45)
    print("  Red Queen 交互对话")
    print(f"  摄像头: {cam_status}")
    print(f"  输入模式: {mode_label}")
    print("  quit=退出 reset=重置 voice=换TTS语音")
    print("=" * 45)
    print()

    while True:
        try:
            if voice_mode:
                user_input = record_asr(asr, tts, voices, voice_idx, config)
                if not user_input:
                    print("  未识别到语音，请重试。\n")
                    continue
                print(f"  [ASR] {user_input}")
            else:
                user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见。")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Red Queen 已关闭。")
            break
        if user_input.lower() == "reset":
            llm.reset()
            llm.set_system_prompt(system_prompt)
            print("[对话已重置]\n")
            continue
        if user_input.lower() == "voice":
            voice_idx = (voice_idx + 1) % len(voices)
            print(f"[切换语音: {voices[voice_idx]}]\n")
            continue

        # 计时开始
        t0 = time.time()

        # LLM 回复
        try:
            reply = llm.chat(user_input)
        except Exception as e:
            print(f"[LLM 错误] {e}\n")
            continue

        # 第一个文字出现的时间
        t1 = time.time()
        latency = t1 - t0
        print(f"红皇后: {reply}")
        print(f"  ⏱ {latency:.1f}s")

        # TTS 流式播放
        try:
            tts.speak(reply, voice=voices[voice_idx])
        except Exception as e:
            print(f"[TTS 错误] {e}")

        print()


if __name__ == "__main__":
    main()
