# ===========================
# AI Cover Studio - FastAPI 主入口
# ===========================
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import PROJECT_NAME, PROJECT_VERSION, CORS_ORIGINS
from app.api import auth, covers, voices, engines, users
from app.core.database import engine, Base

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=PROJECT_NAME,
    version=PROJECT_VERSION,
    description="AI 翻唱工作室 - 集成 AICoverGen / RVC / OpenVoice 三大 AI 翻唱引擎",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/v1/users", tags=["用户"])
app.include_router(covers.router, prefix="/api/v1/covers", tags=["翻唱"])
app.include_router(voices.router, prefix="/api/v1/voices", tags=["音色"])
app.include_router(engines.router, prefix="/api/v1/engines", tags=["引擎"])

# 确保上传目录存在
os.makedirs("uploads/songs", exist_ok=True)
os.makedirs("uploads/voices", exist_ok=True)
os.makedirs("uploads/covers", exist_ok=True)

# 静态文件服务（音频文件访问）
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/", tags=["健康检查"])
async def root():
    return {
        "name": PROJECT_NAME,
        "version": PROJECT_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    print(f"🚀 {PROJECT_NAME} v{PROJECT_VERSION} 启动中...")
    print(f"📚 API 文档: http://localhost:8000/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    print(f"👋 {PROJECT_NAME} 正在关闭...")
