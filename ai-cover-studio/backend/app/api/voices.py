# ===========================
# AI Cover Studio - 音色管理 API
# ===========================
import os, uuid, shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import User, VoiceProfile, EngineType
from app.schemas.schemas import (
    VoiceProfileCreate, VoiceProfileUpdate, VoiceProfileOut,
    ApiResponse, PaginatedResponse
)

router = APIRouter()


@router.post("/", response_model=VoiceProfileOut, summary="创建音色")
async def create_voice_profile(
    name: str = Form(...),
    description: str = Form(""),
    engine_type: str = Form(...),
    is_public: bool = Form(False),
    voice_file: Optional[UploadFile] = File(None),
    rvc_model: Optional[UploadFile] = File(None),
    rvc_index: Optional[UploadFile] = File(None),
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """创建新的音色配置

    - AICoverGen: 无需上传文件，选择预设模型即可
    - RVC: 需要上传 RVC 模型文件(.pth)和索引文件(.index)
    - OpenVoice: 需要上传参考音频文件
    """
    # 验证引擎类型
    if engine_type not in [e.value for e in EngineType]:
        raise HTTPException(status_code=400, detail=f"无效的引擎类型: {engine_type}")

    profile = VoiceProfile(
        user_id=user_id,
        name=name,
        description=description,
        engine_type=engine_type,
        is_public=is_public,
    )

    # 根据引擎类型处理上传文件
    voice_dir = f"uploads/voices/{profile.id}"
    os.makedirs(voice_dir, exist_ok=True)

    if engine_type == "rvc":
        if rvc_model:
            model_path = os.path.join(voice_dir, f"model_{uuid.uuid4().hex[:8]}.pth")
            with open(model_path, "wb") as f:
                shutil.copyfileobj(rvc_model.file, f)
            profile.rvc_model_path = model_path
        if rvc_index:
            index_path = os.path.join(voice_dir, f"index_{uuid.uuid4().hex[:8]}.index")
            with open(index_path, "wb") as f:
                shutil.copyfileobj(rvc_index.file, f)
            profile.rvc_index_path = index_path

    elif engine_type == "openvoice":
        if voice_file:
            ref_path = os.path.join(voice_dir, f"reference_{uuid.uuid4().hex[:8]}.wav")
            with open(ref_path, "wb") as f:
                shutil.copyfileobj(voice_file.file, f)
            profile.reference_audio_path = ref_path

    db.add(profile)
    db.commit()
    db.refresh(profile)
    return VoiceProfileOut.model_validate(profile)


@router.get("/", response_model=PaginatedResponse, summary="获取音色列表")
async def list_voice_profiles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    engine_type: Optional[str] = Query(None, description="按引擎类型筛选"),
    user_id: Optional[str] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取音色列表，支持按引擎类型筛选"""
    query = db.query(VoiceProfile)

    if engine_type:
        query = query.filter(VoiceProfile.engine_type == engine_type)

    # 只显示公开的或自己的音色
    if user_id:
        query = query.filter(
            (VoiceProfile.is_public == True) | (VoiceProfile.user_id == user_id)
        )
    else:
        query = query.filter(VoiceProfile.is_public == True)

    total = query.count()
    items = query.order_by(VoiceProfile.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return PaginatedResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[VoiceProfileOut.model_validate(item).model_dump() for item in items],
    )


@router.get("/{profile_id}", response_model=VoiceProfileOut, summary="获取音色详情")
async def get_voice_profile(
    profile_id: str,
    db: Session = Depends(get_db),
):
    """获取指定音色的详细信息"""
    profile = db.query(VoiceProfile).filter(VoiceProfile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="音色不存在")
    return VoiceProfileOut.model_validate(profile)


@router.put("/{profile_id}", response_model=VoiceProfileOut, summary="更新音色")
async def update_voice_profile(
    profile_id: str,
    data: VoiceProfileUpdate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新音色配置"""
    profile = db.query(VoiceProfile).filter(
        VoiceProfile.id == profile_id,
        VoiceProfile.user_id == user_id,
    ).first()
    if not profile:
        raise HTTPException(status_code=404, detail="音色不存在或无权限")

    if data.name is not None:
        profile.name = data.name
    if data.description is not None:
        profile.description = data.description
    if data.is_public is not None:
        profile.is_public = data.is_public

    db.commit()
    db.refresh(profile)
    return VoiceProfileOut.model_validate(profile)


@router.delete("/{profile_id}", summary="删除音色")
async def delete_voice_profile(
    profile_id: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除音色及其相关文件"""
    profile = db.query(VoiceProfile).filter(
        VoiceProfile.id == profile_id,
        VoiceProfile.user_id == user_id,
    ).first()
    if not profile:
        raise HTTPException(status_code=404, detail="音色不存在或无权限")

    # 删除关联文件
    voice_dir = f"uploads/voices/{profile_id}"
    if os.path.exists(voice_dir):
        shutil.rmtree(voice_dir)

    db.delete(profile)
    db.commit()
    return ApiResponse(message="音色已删除")
