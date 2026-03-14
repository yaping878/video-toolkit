---
name: video-toolkit
description: Complete AI video production toolkit for OpenClaw. Supports (1) AI video generation via Kling/Runway/HeyGen APIs, (2) Video deduplication with MD5 modification and parameter adjustment, (3) Script rewriting for video content transformation, (4) Batch video mixing and editing. Use when user asks about video creation, video deduplication, content remixing, or automated video production workflows.
---

# Video Toolkit - AI视频生产工具集

完整的AI视频生产工具链，支持生成、去重、改写、混剪全流程。

## 快速开始

### 1. AI视频生成

调用可灵AI/Runway/HeyGen API生成视频：

```bash
# 使用可灵AI生成视频
python3 scripts/generate_video.py --platform kling --prompt "一只猫在跳舞" --output ./output/cat.mp4

# 使用Runway生成视频
python3 scripts/generate_video.py --platform runway --prompt "城市夜景延时" --output ./output/city.mp4

# 使用HeyGen生成数字人视频
python3 scripts/generate_video.py --platform heygen --avatar "avatar_001" --text "欢迎观看" --output ./output/avatar.mp4
```

**支持平台**：
- `kling` - 可灵AI（快手，国产最强）
- `runway` - Runway Gen-3
- `heygen` - HeyGen数字人
- `pika` - Pika Labs
- `veo` - Google Veo 3.1

详见 [references/api-platforms.md](references/api-platforms.md)

### 2. 视频去重

批量处理视频，通过MD5修改+参数调整实现去重：

```bash
# 单个视频去重
python3 scripts/deduplicate.py --input video.mp4 --output video_dedup.mp4

# 批量去重
python3 scripts/deduplicate.py --input ./videos/ --output ./dedup_videos/ --batch

# 高级去重（MD5+帧调整+音频变速）
python3 scripts/deduplicate.py --input video.mp4 --output video_pro.mp4 --advanced
```

**去重策略**：
- MD5值修改
- 随机帧率调整（±5%）
- 随机亮度/对比度调整
- 音频微变速
- 边框裁剪/添加

详见 [scripts/deduplicate.py](scripts/deduplicate.py)

### 3. 视频脚本改写

AI改写视频脚本，生成相似但不同的内容：

```bash
# 从视频提取脚本
python3 scripts/rewrite_script.py --extract video.mp4 --output script.txt

# 改写脚本
python3 scripts/rewrite_script.py --input script.txt --output new_script.txt --style casual

# 改写后生成新视频
python3 scripts/rewrite_script.py --input script.txt --generate --platform kling
```

**改写模式**：
- `keep-meaning` - 保持原意，换表达
- `casual` - 口语化改写
- `formal` - 正式化改写
- `expand` - 扩展内容
- `condense` - 精简内容

### 4. 批量混剪

自动混剪多个视频片段：

```bash
# 基础混剪
python3 scripts/mix_videos.py --inputs clip1.mp4 clip2.mp4 clip3.mp4 --output mix.mp4

# 按脚本混剪
python3 scripts/mix_videos.py --inputs ./clips/ --script mix_script.json --output final.mp4

# 智能混剪（AI选择最佳片段）
python3 scripts/mix_videos.py --inputs ./clips/ --auto --duration 60 --output auto_mix.mp4
```

## 完整工作流示例

### 场景1：搬运视频去重发布

```bash
# 1. 去重处理
python3 scripts/deduplicate.py --input original.mp4 --output dedup.mp4 --advanced

# 2. 批量处理
python3 scripts/deduplicate.py --input ./downloads/ --output ./processed/ --batch
```

### 场景2：原创视频批量生产

```bash
# 1. 提取参考视频脚本
python3 scripts/rewrite_script.py --extract reference.mp4 --output ref_script.txt

# 2. 批量改写
for i in {1..10}; do
  python3 scripts/rewrite_script.py --input ref_script.txt --output script_$i.txt --style casual
done

# 3. 批量生成视频
python3 scripts/generate_video.py --platform kling --batch-scripts ./scripts/ --output ./videos/
```

### 场景3：多平台分发

```bash
# 1. 生成高清主视频
python3 scripts/generate_video.py --platform kling --prompt "科技产品介绍" --quality high --output master.mp4

# 2. 裁剪为多平台尺寸
python3 scripts/resize_for_platforms.py --input master.mp4 --platforms douyin,kuaishou,bilibili

# 3. 去重处理（平台查重）
python3 scripts/deduplicate.py --input ./platform_videos/ --batch --platform-specific
```

## 配置文件

API密钥配置在 `~/.openclaw/video-toolkit/.env`：

```env
# 可灵AI
KLING_API_KEY=your_kling_api_key
KLING_API_URL=https://api.klingai.com

# Runway
RUNWAY_API_KEY=your_runway_api_key

# HeyGen
HEYGEN_API_KEY=your_heygen_api_key

# 语音识别（提取脚本用）
ASR_API_KEY=your_asr_api_key
```

## 依赖安装

```bash
# Python依赖
pip install -r scripts/requirements.txt

# FFmpeg（必需）
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

## API获取指南

详见 [references/api-platforms.md](references/api-platforms.md) 获取各平台API密钥。

## 安全提醒

⚠️ **重要**：
1. API密钥存储在本地，不要上传到GitHub
2. 去重功能仅用于合法内容创作
3. 遵守各平台内容规范
4. 尊重原创版权

## 进阶功能

- **自动发布**：集成抖音/快手/B站API自动发布
- **数据分析**：监控视频播放量、互动率
- **A/B测试**：同一内容多版本测试
- **智能选题**：AI分析热点，推荐创作方向

详见 [references/advanced.md](references/advanced.md)
