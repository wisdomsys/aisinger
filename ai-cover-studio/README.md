# 🎵 AI Cover Studio

> 集成 AICoverGen / RVC / OpenVoice 三大 AI 翻唱引擎的前后端分离项目

## 项目简介

AI Cover Studio 是一个 AI 翻唱工作室，集成了三个主流开源 AI 翻唱工具：

| 引擎 | Stars | 特点 | 适用场景 |
|------|-------|------|---------|
| **AICoverGen** | ⭐ 12k+ | 一键翻唱，预设 AI 音色 | 不想用自己的音色，直接选预设模型翻唱 |
| **RVC** | ⭐ 31k+ | 音色克隆最强 | 想用自己的音色翻唱，效果最逼真 |
| **OpenVoice** | ⭐ 35k+ | 跨语言翻唱、零样本克隆 | 想把中文歌唱成英文版，或跨语言翻唱 |

## 技术栈

### 后端
- **FastAPI** - 高性能异步 Web 框架
- **SQLAlchemy** - ORM 数据库操作
- **SQLite** - 默认数据库（可切换 PostgreSQL）
- **JWT** - 用户认证
- **Redis** - 任务队列缓存

### 前端
- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 构建工具
- **Pinia** - 状态管理
- **Element Plus** - UI 组件库
- **Axios** - HTTP 客户端

### 部署
- **Docker** + **Docker Compose** - 一键部署
- **Nginx** - 前端静态服务 + API 反向代理

## 项目结构

```
ai-cover-studio/
├── backend/                    # 后端服务
│   ├── app/
│   │   ├── main.py            # FastAPI 入口
│   │   ├── api/               # API 路由
│   │   │   ├── auth.py        # 认证接口
│   │   │   ├── users.py       # 用户接口
│   │   │   ├── covers.py      # 翻唱接口（核心）
│   │   │   ├── voices.py      # 音色接口
│   │   │   └── engines.py     # 引擎管理接口
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py      # 全局配置
│   │   │   ├── database.py    # 数据库连接
│   │   │   └── security.py    # JWT + 密码
│   │   ├── models/            # SQLAlchemy 数据模型
│   │   │   └── models.py      # User, VoiceProfile, Cover
│   │   ├── schemas/           # Pydantic 请求/响应模型
│   │   │   └── schemas.py
│   │   ├── services/          # 业务逻辑层
│   │   │   └── cover_service.py
│   │   └── engines/           # AI 引擎适配器
│   │       ├── base_engine.py       # 引擎基类
│   │       ├── aicovergen_engine.py # AICoverGen 适配器
│   │       ├── rvc_engine.py        # RVC 适配器
│   │       └── openvoice_engine.py  # OpenVoice 适配器
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── main.js            # 入口文件
│   │   ├── App.vue            # 根组件
│   │   ├── api/               # API 封装
│   │   │   └── index.js
│   │   ├── router/            # 路由配置
│   │   │   └── index.js
│   │   ├── stores/            # Pinia 状态管理
│   │   │   ├── user.js
│   │   │   └── engine.js
│   │   ├── layouts/           # 布局组件
│   │   │   └── MainLayout.vue
│   │   ├── pages/             # 页面组件
│   │   │   ├── HomePage.vue       # 首页
│   │   │   ├── CreateCover.vue    # 创建翻唱（核心）
│   │   │   ├── CoverList.vue      # 作品广场
│   │   │   ├── CoverDetail.vue    # 作品详情
│   │   │   ├── VoiceList.vue      # 音色库
│   │   │   ├── MyCovers.vue       # 我的作品
│   │   │   ├── Profile.vue        # 个人中心
│   │   │   ├── LoginPage.vue      # 登录
│   │   │   └── RegisterPage.vue   # 注册
│   │   ├── components/        # 通用组件
│   │   │   └── CoverCard.vue
│   │   └── styles/            # 全局样式
│   │       └── global.scss
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── engines/                    # AI 引擎项目（需初始化）
│   ├── AICoverGen/
│   ├── RVC/
│   └── OpenVoice/
├── models/                     # AI 模型权重（需下载）
├── scripts/
│   └── setup-engines.sh       # 引擎初始化脚本
├── docker-compose.yml          # Docker 编排
├── .env.example                # 环境变量模板
└── .gitignore
```

## 快速开始

### 环境要求

- **GPU**: NVIDIA GPU，显存 >= 8GB（推荐 12GB+）
- **Docker**: >= 20.10
- **Docker Compose**: >= 2.0
- **NVIDIA Container Toolkit**: 用于 Docker GPU 支持

### 1. 克隆项目

```bash
git clone https://github.com/your-username/ai-cover-studio.git
cd ai-cover-studio
```

### 2. 初始化 AI 引擎

```bash
bash scripts/setup-engines.sh
```

### 3. 下载模型权重

```bash
# AICoverGen 预设模型
# 将 RVC 模型放入 engines/AICoverGen/rvc_models/

# RVC 基础模型
# 下载预训练模型到 engines/RVC/weights/

# OpenVoice 模型
# 下载 checkpoints_v2 到 engines/OpenVoice/checkpoints_v2/
```

### 4. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 修改 SECRET_KEY
```

### 5. 一键启动

```bash
docker-compose up -d
```

### 6. 访问服务

| 服务 | 地址 |
|------|------|
| 前端页面 | http://localhost:3000 |
| 后端 API | http://localhost:8000 |
| API 文档 | http://localhost:8000/docs |

## 核心功能

### 翻唱工作流

```
用户上传歌曲 → 选择翻唱引擎 → 配置参数 → 提交任务 → 后台处理 → 获取结果
```

### 三引擎对比

| 功能 | AICoverGen | RVC | OpenVoice |
|------|-----------|-----|-----------|
| 预设音色 | ✅ 丰富预设 | ❌ 需自训练 | ❌ 需参考音频 |
| 音色克隆 | ✅ 内置 RVC | ✅ 最强克隆 | ✅ 零样本克隆 |
| 跨语言 | ❌ | ❌ | ✅ 中英日韩法西 |
| 自动混音 | ✅ 人声+伴奏 | ❌ 仅音色转换 | ❌ 仅音色转换 |
| 使用难度 | ⭐ 最简单 | ⭐⭐⭐ 需训练 | ⭐⭐ 需参考音频 |

### API 接口

| 模块 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 认证 | POST | /api/v1/auth/register | 用户注册 |
| 认证 | POST | /api/v1/auth/login | 用户登录 |
| 翻唱 | POST | /api/v1/covers/create | 创建翻唱任务 |
| 翻唱 | GET | /api/v1/covers/list | 翻唱列表 |
| 翻唱 | GET | /api/v1/covers/{id}/status | 任务状态轮询 |
| 音色 | POST | /api/v1/voices/ | 上传音色 |
| 音色 | GET | /api/v1/voices/ | 音色列表 |
| 引擎 | GET | /api/v1/engines/list | 引擎列表 |
| 引擎 | GET | /api/v1/engines/{id}/status | 引擎状态 |

## 开发指南

### 本地开发（后端）

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 本地开发（前端）

```bash
cd frontend
npm install
npm run dev
# 访问 http://localhost:3000
```

## 许可证

MIT License

## 致谢

- [AICoverGen](https://github.com/SociallyIneptWeeb/AICoverGen) - AI 歌曲翻唱生成
- [RVC](https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI) - 基于检索的语音转换
- [OpenVoice](https://github.com/myshell-ai/OpenVoice) - 即时语音克隆
