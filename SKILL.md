---
name: red-queen
description: 红皇后多模态AI角色扮演系统 — ASR + VLM + LLM + TTS 全链路
version: 0.1.0
author: james
tags: [multimodal, asr, vlm, llm, tts, roleplay, edge-ai]
---

# Red Queen — 红皇后

> 基于 MiMo API 的多模态 AI 角色扮演系统，运行在 RK3588 边缘设备上。

## 这是什么

Red Queen 是一个将四个 AI Skill 串联起来的完整应用：

| Skill | 功能 | 模型 |
|---|---|---|
| `rk-asr` | 语音识别（麦克风输入 → 文字） | mimo-v2.5-asr |
| `rk-vl` | 视觉理解（摄像头画面 → 描述） | mimo-v2-omni |
| `rk-llm` | 对话生成（红皇后人格回复） | mimo-v2.5-pro |
| `rk-tts` | 语音合成（回复文字 → 语音播放） | mimo-v2.5-tts |

## 使用方式

```bash
# 测试连通性
python red_queen.py --test

# 纯文字模式（不需要硬件）
python red_queen.py --text

# 完整模式（需要摄像头 + 麦克风 + 音箱）
python red_queen.py
```

## 架构

```
用户说话 → [ASR] → 文字
摄像头   → [VLM] → 画面描述
              ↓
         [LLM 红皇后] → 回复文字
              ↓
         [TTS] → 语音播放
```

## 配置

编辑 `config.yaml`：
- `api.api_key`: MiMo API Key
- `api.base_url`: MiMo API 地址
- `models`: 各 Skill 使用的模型名

编辑 `personas/red_queen.yaml` 可修改红皇后的性格和说话风格。

## 切换后端

代码设计为可切换后端。当前使用 MiMo 云端 API，未来可切换到本地 RK1828 NPU：
- 修改 `config.yaml` 中的 `base_url` 指向本地 ModelHub
- 其余代码不变
