#!/usr/bin/env python3
"""
Red Queen — 红皇后
基于 MiMo API 的多模态 AI 角色扮演系统
Skills: ASR + VLM + LLM + TTS 全链路

用法:
    python red_queen.py              # 交互模式（语音 + 摄像头）
    python red_queen.py --text       # 纯文字模式
    python red_queen.py --test       # 测试四个 Skill 连通性
"""

import sys
import time
import yaml
import argparse
import numpy as np

from skills.asr import ASR
from skills.vlm import VLM
from skills.llm import LLM
from skills.tts import TTS


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_persona(name: str = "red_queen") -> dict:
    with open(f"personas/{name}.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def test_skills(asr, vlm, llm, tts):
    """测试四个 Skill 的连通性"""
    print("=" * 50)
    print("  Red Queen — Skill 连通性测试")
    print("=" * 50)

    # 1. LLM
    print("\n[1/4] LLM 测试...")
    try:
        llm.set_system_prompt("你是一个测试助手。用一句话回答。")
        reply = llm.chat("你好，请回复'LLM连接正常'")
        print(f"  ✅ LLM: {reply}")
    except Exception as e:
        print(f"  ❌ LLM 失败: {e}")

    # 2. TTS
    print("\n[2/4] TTS 测试...")
    try:
        audio = tts.synthesize("测试语音合成")
        print(f"  ✅ TTS: 生成 {len(audio)} bytes 音频")
    except Exception as e:
        print(f"  ❌ TTS 失败: {e}")

    # 3. ASR (用一段静音测试)
    print("\n[3/4] ASR 测试...")
    try:
        # 生成 1 秒静音测试
        silence = np.zeros(16000, dtype=np.float32)
        text = asr.transcribe(silence)
        print(f"  ✅ ASR: API 响应正常 (静音识别结果: '{text}')")
    except Exception as e:
        print(f"  ❌ ASR 失败: {e}")

    # 4. VLM (需要摄像头)
    print("\n[4/4] VLM 测试...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("  ⚠️ VLM: 摄像头未连接，跳过")
        else:
            ret, frame = cap.read()
            cap.release()
            if ret:
                desc = vlm.describe(frame, "简单描述你看到什么")
                print(f"  ✅ VLM: {desc}")
            else:
                print("  ⚠️ VLM: 摄像头读取失败")
    except Exception as e:
        print(f"  ❌ VLM 失败: {e}")

    print("\n" + "=" * 50)


def run_text_mode(asr, vlm, llm, tts, persona):
    """纯文字交互模式"""
    print("\n🔴 Red Queen 已激活 — 纯文字模式")
    print("输入 'quit' 退出, 'reset' 重置对话\n")

    llm.set_system_prompt(persona["system_prompt"])

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n🔴 Red Queen 已关闭。")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("🔴 Red Queen 已关闭。")
            break
        if user_input.lower() == "reset":
            llm.reset()
            llm.set_system_prompt(persona["system_prompt"])
            print("🔴 对话已重置。\n")
            continue

        try:
            reply = llm.chat(user_input)
            print(f"红皇后: {reply}\n")
        except Exception as e:
            print(f"[错误] {e}\n")


def run_full_mode(asr, vlm, llm, tts, persona, config):
    """完整交互模式：语音 + 摄像头 + 文字"""
    import cv2
    import sounddevice as sd

    print("\n🔴 Red Queen 已激活 — 全感官模式")
    print("说话或打字交互，输入 'quit' 退出\n")

    llm.set_system_prompt(persona["system_prompt"])

    audio_cfg = config["audio"]
    cam_cfg = config["camera"]

    # 初始化摄像头
    cap = cv2.VideoCapture(cam_cfg["device"])
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, cam_cfg["width"])
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cam_cfg["height"])

    if not cap.isOpened():
        print("[警告] 摄像头未打开，VLM 将跳过")

    print(f"录音: {audio_cfg['record_seconds']}秒/次, {audio_cfg['sample_rate']}Hz")
    print("按 Enter 开始录音，或直接输入文字...\n")

    while True:
        try:
            user_input = input("[Enter录音 | 输入文字 | quit退出]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n🔴 Red Queen 已关闭。")
            break

        if user_input.lower() == "quit":
            print("🔴 Red Queen 已关闭。")
            break
        if user_input.lower() == "reset":
            llm.reset()
            llm.set_system_prompt(persona["system_prompt"])
            print("🔴 对话已重置。\n")
            continue

        # 语音输入
        if not user_input:
            print("🎤 录音中...")
            audio = sd.rec(
                int(audio_cfg["record_seconds"] * audio_cfg["sample_rate"]),
                samplerate=audio_cfg["sample_rate"],
                channels=audio_cfg["channels"],
                dtype="float32",
            )
            sd.wait()
            print("🎤 录音结束，识别中...")

            try:
                user_input = asr.transcribe(audio, audio_cfg["sample_rate"])
                print(f"  [ASR] {user_input}")
            except Exception as e:
                print(f"  [ASR 错误] {e}")
                continue

            if not user_input:
                print("  未识别到语音，请重试。\n")
                continue

        # 拍照
        visual_context = None
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                try:
                    visual_context = vlm.describe(frame)
                    print(f"  [VLM] {visual_context}")
                except Exception as e:
                    print(f"  [VLM 错误] {e}")

        # LLM 生成回复
        try:
            reply = llm.chat(user_input, visual_context)
            print(f"红皇后: {reply}\n")
        except Exception as e:
            print(f"  [LLM 错误] {e}\n")
            continue

        # TTS 播放
        try:
            tts.speak(reply)
        except Exception as e:
            print(f"  [TTS 错误] {e}\n")

    cap.release()


def main():
    parser = argparse.ArgumentParser(description="Red Queen — 红皇后 AI 系统")
    parser.add_argument("--text", action="store_true", help="纯文字模式")
    parser.add_argument("--test", action="store_true", help="测试 Skill 连通性")
    parser.add_argument("--config", default="config.yaml", help="配置文件路径")
    args = parser.parse_args()

    # 加载配置
    config = load_config(args.config)
    persona = load_persona(config.get("persona", "red_queen"))

    api = config["api"]
    models = config["models"]

    # 初始化 Skills
    asr = ASR(api["base_url"], api["api_key"], models["asr"])
    vlm = VLM(api["base_url"], api["api_key"], models["vlm"])
    llm = LLM(api["base_url"], api["api_key"], models["llm"])
    tts = TTS(api["base_url"], api["api_key"], models["tts"])

    if args.test:
        test_skills(asr, vlm, llm, tts)
    elif args.text:
        run_text_mode(asr, vlm, llm, tts, persona)
    else:
        run_full_mode(asr, vlm, llm, tts, persona, config)


if __name__ == "__main__":
    main()
