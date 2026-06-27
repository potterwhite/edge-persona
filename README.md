# 🔴 Red Queen — 红皇后

> 生化危机中的红皇后，跑在你的 RK3588 上。

基于 MiMo API 的多模态 AI 角色扮演系统。四个 Skill 全链路：ASR（语音识别）+ VLM（视觉理解）+ LLM（对话生成）+ TTS（语音合成）。

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key
# 编辑 config.yaml，填入你的 MiMo API Key

# 3. 测试连通性
python red_queen.py --test

# 4. 启动
python red_queen.py --text     # 纯文字模式
python red_queen.py            # 完整模式（摄像头+麦克风）
```

## 项目结构

```
red-queen/
├── red_queen.py          # 主程序
├── config.yaml           # API 配置
├── requirements.txt      # Python 依赖
├── SKILL.md              # OpenClaw Skill 文档
├── skills/
│   ├── asr.py            # ASR Skill — 语音识别
│   ├── vlm.py            # VLM Skill — 视觉理解
│   ├── llm.py            # LLM Skill — 对话引擎
│   └── tts.py            # TTS Skill — 语音合成
└── personas/
    └── red_queen.yaml    # 红皇后人格配置
```

## 工作流程

```
┌──────────┐     ┌──────────┐
│  麦克风   │     │  摄像头   │
└────┬─────┘     └────┬─────┘
     ▼                ▼
┌──────────┐     ┌──────────┐
│   ASR    │     │   VLM    │
│ 语音→文字 │     │ 画面→描述 │
└────┬─────┘     └────┬─────┘
     │                │
     └───────┬────────┘
             ▼
      ┌──────────────┐
      │     LLM      │
      │  红皇后人格   │
      └──────┬───────┘
             ▼
      ┌──────────────┐
      │     TTS      │
      │  文字→语音    │
      └──────────────┘
             ▼
        🔊 音箱播放
```

## 自定义人格

编辑 `personas/red_queen.yaml` 可以：
- 修改红皇后的说话风格
- 添加新的角色（贾维斯、MOSS 等）
- 调整 TTS 语速和风格

## 切换推理后端

当前使用 MiMo 云端 API。未来获得 RK1828 后：

```yaml
# config.yaml
api:
  base_url: "http://localhost:8080/v1"  # 指向本地 ModelHub
  api_key: "local"
```

代码无需修改，只改配置。
