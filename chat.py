#!/usr/bin/env python3
"""
Red Queen 交互对话脚本
用法: python3 chat.py
输入文字，红皇后用语音回复（流式播放，低延迟）。
quit 退出, reset 重置对话, voice 切换语音
"""

import yaml
from skills.llm import LLM
from skills.tts import TTS


def detect_camera():
    """检测摄像头是否可用"""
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


def build_system_prompt(persona: dict, has_camera: bool) -> str:
    """根据硬件状态构建 system prompt"""
    base = persona["system_prompt"]

    if has_camera:
        hardware_note = (
            "\n\n## 硬件状态\n"
            "- 摄像头：已连接，你可以通过摄像头看到面前的人\n"
            "- 麦克风：已连接\n"
            "- 音箱：已连接"
        )
    else:
        hardware_note = (
            "\n\n## 硬件状态\n"
            "- 摄像头：**未连接**，你没有视觉能力，看不到面前的人\n"
            "- 当用户问你在看什么或描述画面时，诚实回答你看不到\n"
            "- 不要编造摄像头画面描述\n"
            "- 麦克风：已连接\n"
            "- 音箱：已连接"
        )

    return base + hardware_note


def main():
    config = yaml.safe_load(open("config.yaml"))
    persona = yaml.safe_load(open("personas/red_queen.yaml"))
    api = config["api"]

    llm = LLM(api["base_url"], api["api_key"], config["models"]["llm"])
    tts = TTS(api["base_url"], api["api_key"], config["models"]["tts"])

    # 检测摄像头
    has_camera = detect_camera()
    system_prompt = build_system_prompt(persona, has_camera)
    llm.set_system_prompt(system_prompt)

    voices = ["冰糖", "茉莉", "苏打", "白桦"]
    voice_idx = 0

    cam_status = "✅ 已连接" if has_camera else "❌ 未连接"
    print("=" * 40)
    print("  Red Queen 交互对话 (流式TTS)")
    print(f"  摄像头: {cam_status}")
    print("  输入文字, 红皇后语音回复")
    print("  quit=退出 reset=重置 voice=换语音")
    print("=" * 40)
    print()

    while True:
        try:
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

        # LLM 回复
        try:
            reply = llm.chat(user_input)
        except Exception as e:
            print(f"[LLM 错误] {e}\n")
            continue

        print(f"红皇后: {reply}")

        # TTS 流式播放
        try:
            tts.speak(reply, voice=voices[voice_idx])
        except Exception as e:
            print(f"[TTS 错误] {e}")

        print()


if __name__ == "__main__":
    main()
