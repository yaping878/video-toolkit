# Video Toolkit Skill

完整的AI视频生产工具集，支持生成、去重、改写、混剪全流程。

## 功能模块

### 1. AI视频生成
- 支持6大平台（可灵、Runway、HeyGen、Pika、Veo等）
- 单个/批量生成
- 多种质量控制

### 2. 视频去重
- 基础去重（MD5修改）
- 高级去重（多重变换）
- 批量处理

### 3. 脚本改写
- ASR提取脚本
- 5种改写风格
- 批量处理

### 4. 视频混剪
- 基础顺序混剪
- 智能自动混剪
- 脚本控制混剪

## 快速开始

### 安装依赖

```bash
pip install -r scripts/requirements.txt
# 安装FFmpeg
sudo apt install ffmpeg  # Ubuntu/Debian
brew install ffmpeg      # macOS
```

### 配置API

创建 `~/.openclaw/video-toolkit/.env`:

```env
KLING_API_KEY=your_key_here
RUNWAY_API_KEY=your_key_here
HEYGEN_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
```

### 使用示例

```bash
# 生成视频
python3 scripts/generate_video.py --platform kling --prompt "一只猫在跳舞" --output cat.mp4

# 视频去重
python3 scripts/deduplicate.py --input video.mp4 --output dedup.mp4 --advanced

# 改写脚本
python3 scripts/rewrite_script.py --input script.txt --output new.txt --style casual

# 混剪视频
python3 scripts/mix_videos.py --inputs clip1.mp4 clip2.mp4 --output mix.mp4
```

## 平台支持

| 平台 | 特点 | 价格 |
|------|------|------|
| 可灵AI | 国产最强，中文友好 | ¥0.5-1.5/次 |
| Runway | 电影级质量 | $15-35/月 |
| HeyGen | 数字人专家 | $29-89/月 |
| Pika | 艺术风格 | $8-28/月 |
| Veo 3.1 | 4K输出 | $0.05/秒 |

## 注意事项

⚠️ **安全提醒**:
1. API密钥仅存储在本地
2. 遵守各平台使用规范
3. 尊重原创版权
4. 去重功能仅用于合法创作

## 许可证

MIT License

## 作者

OpenClaw Video Toolkit Team

## 更新日期

2026-03-14
