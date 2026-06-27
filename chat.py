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


def main():
    config = yaml.safe_load(open("config.yaml"))
    persona = yaml.safe_load(open("personas/red_queen.yaml"))
    api = config["api"]

    llm = LLM(api["base_url"], api["api_key"], config["models"]["llm"])
    tts = TTS(api["base_url"], api["api_key"], config["models"]["tts"])
    llm.set_system_prompt(persona["system_prompt"])

    voices = ["冰糖", "茉莉", "苏打", "白桦"]
    voice_idx = 0

    print("=" * 40)
    print("  Red Queen 交互对话 (流式TTS)")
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
            llm.set_system_prompt(persona["system_prompt"])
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
