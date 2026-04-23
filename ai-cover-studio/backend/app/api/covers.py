# ===========================
# AI Cover Studio - 翻唱 API（核心业务）
# ===========================
import os, uuid, json, time
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional, List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User, Cover, VoiceProfile, TaskStatus, EngineType
from app.schemas.schemas import (
    CoverCreate, CoverOut, AICoverGenParams, RVCParams, OpenVoiceParams,
    ApiResponse, PaginatedResponse
)
from app.services.cover_service import CoverService

router = APIRouter()
cover_service = CoverService()


@router.post("/create", response_model=CoverOut, summary="创建翻唱任务")
async def create_cover(
    background_tasks: BackgroundTasks,
    title: str = Form(..., description="作品标题"),
    engine_type: str = Form(..., description="引擎类型: aicovergen / rvc / openvoice"),
    song_file: UploadFile = File(..., description="歌曲文件（MP3/WAV/FLAC）"),
    voice_profile_id: Optional[str] = Form(None, description="音色ID"),
    is_public: bool = Form(True, description="是否公开"),
    tags: str = Form("", description="标签，逗号分隔"),
    # AICoverGen 参数
    voice_model: Optional[str] = Form(None, description="AICoverGen预设音色模型"),
    pitch_change: int = Form(0, description="音高变化（八度）"),
    pitch_change_all: int = Form(0, description="整体变调（半音）"),
    index_rate: float = Form(0.5, description="音色索引率"),
    f0_method: str = Form("rmvpe", description="音高检测算法"),
    # RVC 参数
    f0_up_key: int = Form(0, description="RVC音高偏移（半音）"),
    protect: float = Form(0.33, description="辅音保护率"),
    # OpenVoice 参数
    language: str = Form("ZH", description="OpenVoice目标语言"),
    speed: float = Form(1.0, description="语速"),
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """创建翻唱任务

    工作流程：
    1. 上传歌曲文件
    2. 选择翻唱引擎（AICoverGen / RVC / OpenVoice）
    3. 配置引擎参数
    4. 提交任务，后台异步处理
    5. 轮询任务状态获取结果
    """
    # 验证引擎类型
    if engine_type not in [e.value for e in EngineType]:
        raise HTTPException(status_code=400, detail=f"无效的引擎类型: {engine_type}")

    # 保存上传的歌曲文件
    song_dir = "uploads/songs"
    os.makedirs(song_dir, exist_ok=True)
    song_ext = os.path.splitext(song_file.filename)[1] or ".mp3"
    song_filename = f"{uuid.uuid4().hex[:12]}{song_ext}"
    song_path = os.path.join(song_dir, song_filename)

    content = await song_file.read()
    with open(song_path, "wb") as f:
        f.write(content)

    # 构建引擎参数
    engine_params = {}
    if engine_type == "aicovergen":
        if not voice_model:
            raise HTTPException(status_code=400, detail="AICoverGen 需要选择预设音色模型")
        engine_params = {
            "voice_model": voice_model,
            "pitch_change": pitch_change,
            "pitch_change_all": pitch_change_all,
            "index_rate": index_rate,
            "f0_method": f0_method,
            "filter_radius": 3,
            "rms_mix_rate": 0.25,
            "protect": protect,
            "main_gain": 0,
            "backup_gain": 0,
            "inst_gain": 0,
            "reverb_rm_size": 0.15,
            "reverb_wet": 0.2,
            "reverb_dry": 0.8,
            "reverb_damping": 0.7,
            "output_format": "mp3",
        }
    elif engine_type == "rvc":
        if not voice_profile_id:
            raise HTTPException(status_code=400, detail="RVC 需要选择音色配置")
        engine_params = {
            "f0_up_key": f0_up_key,
            "f0_method": f0_method,
            "index_rate": index_rate,
            "filter_radius": 3,
            "rms_mix_rate": 0.25,
            "protect": protect,
            "output_format": "mp3",
        }
    elif engine_type == "openvoice":
        if not voice_profile_id:
            raise HTTPException(status_code=400, detail="OpenVoice 需要选择参考音色")
        engine_params = {
            "language": language,
            "speed": speed,
            "tau": 0.3,
            "enable_watermark": True,
            "output_format": "mp3",
        }

    # 创建翻唱记录
    cover = Cover(
        user_id=user_id,
        title=title,
        original_song_path=song_path,
        original_song_name=song_file.filename,
        engine_type=engine_type,
        voice_profile_id=voice_profile_id,
        engine_params=json.dumps(engine_params, ensure_ascii=False),
        task_status=TaskStatus.PENDING,
        is_public=is_public,
        tags=tags,
    )
    db.add(cover)
    db.commit()
    db.refresh(cover)

    # 添加后台任务
    background_tasks.add_task(
        cover_service.process_cover,
        cover_id=cover.id,
        db_url=None,  # 使用默认数据库
    )

    return CoverOut.model_validate(cover)


@router.get("/list", response_model=PaginatedResponse, summary="获取翻唱列表")
async def list_covers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    engine_type: Optional[str] = Query(None, description="按引擎类型筛选"),
    status: Optional[str] = Query(None, description="按状态筛选"),
    user_id: Optional[str] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取翻唱作品列表"""
    query = db.query(Cover)

    if engine_type:
        query = query.filter(Cover.engine_type == engine_type)
    if status:
        query = query.filter(Cover.task_status == status)

    # 只显示公开的或自己的作品
    if user_id:
        query = query.filter(
            (Cover.is_public == True) | (Cover.user_id == user_id)
        )
    else:
        query = query.filter(Cover.is_public == True)

    total = query.count()
    items = query.order_by(Cover.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[CoverOut.model_validate(item).model_dump() for item in items],
    )


@router.get("/my", response_model=PaginatedResponse, summary="我的翻唱")
async def my_covers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取当前用户的所有翻唱作品"""
    query = db.query(Cover).filter(Cover.user_id == user_id)
    total = query.count()
    items = query.order_by(Cover.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[CoverOut.model_validate(item).model_dump() for item in items],
    )


@router.get("/{cover_id}", response_model=CoverOut, summary="获取翻唱详情")
async def get_cover(cover_id: str, db: Session = Depends(get_db)):
    """获取翻唱作品的详细信息"""
    cover = db.query(Cover).filter(Cover.id == cover_id).first()
    if not cover:
        raise HTTPException(status_code=404, detail="翻唱作品不存在")
    # 增加播放次数
    cover.play_count += 1
    db.commit()
    return CoverOut.model_validate(cover)


@router.get("/{cover_id}/status", summary="获取任务状态")
async def get_cover_status(cover_id: str, db: Session = Depends(get_db)):
    """轮询翻唱任务的实时状态和进度"""
    cover = db.query(Cover).filter(Cover.id == cover_id).first()
    if not cover:
        raise HTTPException(status_code=404, detail="翻唱作品不存在")
    return {
        "cover_id": cover.id,
        "status": cover.task_status.value,
        "progress": cover.task_progress,
        "message": cover.task_message,
        "audio_url": f"/{cover.cover_audio_path}" if cover.cover_audio_path else None,
    }


@router.delete("/{cover_id}", summary="删除翻唱")
async def delete_cover(
    cover_id: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除翻唱作品及其文件"""
    cover = db.query(Cover).filter(
        Cover.id == cover_id,
        Cover.user_id == user_id,
    ).first()
    if not cover:
        raise HTTPException(status_code=404, detail="翻唱作品不存在或无权限")

    # 删除关联文件
    for path in [cover.original_song_path, cover.cover_audio_path]:
        if path and os.path.exists(path):
            os.remove(path)

    db.delete(cover)
    db.commit()
    return ApiResponse(message="翻唱作品已删除")


@router.post("/{cover_id}/like", summary="点赞翻唱")
async def like_cover(
    cover_id: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """为翻唱作品点赞"""
    cover = db.query(Cover).filter(Cover.id == cover_id).first()
    if not cover:
        raise HTTPException(status_code=404, detail="翻唱作品不存在")
    cover.like_count += 1
    db.commit()
    return ApiResponse(message="点赞成功", data={"like_count": cover.like_count})
