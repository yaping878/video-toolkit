# API Platforms Guide

## 视频生成平台API获取指南

### 1. 可灵AI (Kling) - 国产推荐 ⭐⭐⭐⭐⭐

**官网**: https://klingai.kuaishou.com

**特点**:
- 快手出品，国产最强
- 支持中文提示词
- 高质量视频输出
- 价格亲民

**获取API Key**:
1. 访问官网注册账号
2. 进入开发者中心
3. 创建应用获取API Key
4. 免费额度：每天10次生成

**价格**:
- 标准版：¥0.5/次
- 高清版：¥1.5/次
- 月费套餐：¥99/月（无限次）

**API限制**:
- 单次最大时长：10秒
- 并发限制：3个任务
- 支持分辨率：720p, 1080p

---

### 2. Runway ML - 国际顶级 ⭐⭐⭐⭐⭐

**官网**: https://runwayml.com

**特点**:
- Gen-3 Alpha模型
- 电影级质量
- 支持图生视频
- Motion Brush功能

**获取API Key**:
1. 注册Runway账号
2. 订阅计划（必须）
3. 访问 API Dashboard
4. 生成API Key

**价格**:
- Standard: $15/月（125积分）
- Pro: $35/月（625积分）
- Enterprise: 定制

**API限制**:
- 1积分 ≈ 1秒视频
- 最大时长：18秒
- 并发：2个任务

---

### 3. HeyGen - 数字人专家 ⭐⭐⭐⭐

**官网**: https://www.heygen.com

**特点**:
- 超逼真数字人
- 多语言支持
- 口型同步
- 表情自然

**获取API Key**:
1. 注册账号
2. 订阅Creator或Business计划
3. 访问Settings > API
4. 生成API Key

**价格**:
- Creator: $29/月（15分钟）
- Business: $89/月（90分钟）
- Enterprise: $449/月

**API限制**:
- 按分钟计费
- 支持自定义数字人
- 最大时长：10分钟/视频

---

### 4. Pika Labs - 创意神器 ⭐⭐⭐⭐

**官网**: https://pika.art

**特点**:
- 动画风格
- 艺术化输出
- Lip Sync功能
- 社区活跃

**获取方式**:
- 目前主要通过Discord使用
- API访问需要加入waitlist

**价格**:
- 免费版：每天30积分
- Pro: $8/月（500积分）
- Pro+: $28/月（2000积分）

---

### 5. Google Veo 3.1 - 科技巨头 ⭐⭐⭐⭐⭐

**官网**: https://cloud.google.com/vertex-ai

**特点**:
- 最高质量
- 2分钟长视频
- 4K输出
- 深度集成Google Cloud

**获取方式**:
- 需要Google Cloud账号
- 申请Vertex AI访问权限
- API通过gcloud CLI

**价格**:
- 按使用量计费
- 约$0.05/秒
- 需要Google Cloud项目

---

### 6. 国内其他平台

#### 即梦AI (字节)
- 官网: https://jimeng.jianying.com
- 免费，适合入门
- 支持中文

#### MuseMove (昆仑万维)
- 官网: https://musemove.com
- 免费内测中
- 质量不错

#### Vidu (生数科技)
- 官网: https://www.vidu.studio
- 长视频支持
- 国内领先

---

## 配置文件示例

创建 `~/.openclaw/video-toolkit/.env`:

```env
# 可灵AI
KLING_API_KEY=sk_xxxxxxxxxxxxxxxxxx
KLING_API_URL=https://api.klingai.com

# Runway
RUNWAY_API_KEY=key_xxxxxxxxxxxxxxxxxx

# HeyGen
HEYGEN_API_KEY=Nxxxxxxxxxxxxxxxxxxxxxxxxxx

# OpenAI (用于脚本改写)
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# Google Cloud (用于Veo)
GOOGLE_CLOUD_PROJECT=my-project
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
```

---

## API使用建议

### 成本优化
1. 优先使用可灵AI（国产最便宜）
2. 批量生成时使用月费套餐
3. 先用低质量预览，满意后再生成高清版
4. 合理利用免费额度

### 质量优先
1. 重要项目使用Runway或Veo
2. 数字人视频用HeyGen
3. 艺术风格用Pika

### 批量生产
1. 建立标准化提示词模板
2. 批量生成使用API而非手动
3. 后期统一处理（去重、加水印等）

---

## 常见问题

### Q: API Key在哪里查看？
A: 各平台开发者中心或设置页面

### Q: 免费额度用完怎么办？
A: 等待次日刷新或升级付费计划

### Q: 生成失败怎么办？
A: 检查提示词合规性、余额、网络连接

### Q: 如何提高生成质量？
A: 
1. 使用更详细的提示词
2. 提供参考图片
3. 选择更高质量档位
4. 多次生成选最优

---

## 更新日期
2026-03-14

价格和功能可能随时变化，请以官网为准。
