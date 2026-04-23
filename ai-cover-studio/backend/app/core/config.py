# ===========================
# AI Cover Studio - 后端配置
# ===========================

# 项目基本信息
PROJECT_NAME: str = "AI Cover Studio"
PROJECT_VERSION: str = "1.0.0"
PROJECT_DESCRIPTION: str = "AI 翻唱工作室 - 集成 AICoverGen / RVC / OpenVoice"

# API 配置
API_V1_PREFIX: str = "/api/v1"

# 服务器配置
HOST: str = "0.0.0.0"
PORT: int = 8000
DEBUG: bool = True

# CORS 配置
CORS_ORIGINS: list = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

# 数据库配置
DATABASE_URL: str = "sqlite:///./ai_cover_studio.db"

# JWT 认证配置
SECRET_KEY: str = "your-secret-key-change-in-production"
ALGORITHM: str = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天

# 文件上传配置
MAX_SONG_SIZE: int = 100 * 1024 * 1024  # 100MB
MAX_VOICE_SIZE: int = 50 * 1024 * 1024   # 50MB
ALLOWED_AUDIO_TYPES: list = [".mp3", ".wav", ".flac", ".ogg", ".m4a"]

# 任务队列配置
CELERY_BROKER_URL: str = "redis://redis:6379/0"
CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"

# 引擎配置
ENGINES = {
    "aicovergen": {
        "name": "AICoverGen",
        "description": "一键翻唱，使用预设AI音色，无需自己的音色",
        "enabled": True,
        "base_url": "http://aicovergen-engine:8001",
    },
    "rvc": {
        "name": "RVC",
        "description": "音色克隆最强，使用自己训练的音色模型",
        "enabled": True,
        "base_url": "http://rvc-engine:8002",
    },
    "openvoice": {
        "name": "OpenVoice",
        "description": "跨语言翻唱、零样本克隆，支持多语言切换",
        "enabled": True,
        "base_url": "http://openvoice-engine:8003",
    },
}

# 模型存储路径
MODELS_DIR: str = "./models"
RVC_MODELS_DIR: str = "./models/rvc"
OPENVOICE_CHECKPOINTS_DIR: str = "./models/openvoice"
