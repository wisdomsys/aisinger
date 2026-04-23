# ===========================
# AI Cover Studio - Pydantic 请求/响应模型
# ===========================
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from enum import Enum


# ==================== 通用响应 ====================
class ApiResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None


class PaginatedResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[dict]


# ==================== 用户相关 ====================
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    password: str = Field(..., min_length=6, max_length=100, description="密码")


class UserLogin(BaseModel):
    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    avatar: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)


class UserOut(BaseModel):
    id: str
    username: str
    email: str
    avatar: str
    bio: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ==================== 音色相关 ====================
class VoiceProfileCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="音色名称")
    description: Optional[str] = Field("", max_length=500, description="音色描述")
    engine_type: str = Field(..., description="引擎类型: aicovergen / rvc / openvoice")
    is_public: Optional[bool] = False


class VoiceProfileUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_public: Optional[bool] = None


class VoiceProfileOut(BaseModel):
    id: str
    user_id: str
    name: str
    description: str
    engine_type: str
    is_public: bool
    cover_image: str
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 翻唱相关 ====================
class CoverCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="作品标题")
    engine_type: str = Field(..., description="引擎类型: aicovergen / rvc / openvoice")
    voice_profile_id: Optional[str] = Field(None, description="音色ID（RVC/OpenVoice需要）")
    is_public: Optional[bool] = True
    tags: Optional[str] = Field("", description="标签，逗号分隔")


class AICoverGenParams(BaseModel):
    """AICoverGen 引擎参数"""
    voice_model: str = Field(..., description="预设AI音色模型名称")
    pitch_change: int = Field(0, ge=-3, le=3, description="音高变化（八度）")
    pitch_change_all: int = Field(0, ge=-12, le=12, description="整体变调（半音）")
    index_rate: float = Field(0.5, ge=0, le=1, description="音色索引率")
    filter_radius: int = Field(3, ge=0, le=7, description="滤波半径")
    rms_mix_rate: float = Field(0.25, ge=0, le=1, description="响度混合率")
    f0_method: str = Field("rmvpe", description="音高检测算法: rmvpe / mangio-crepe")
    protect: float = Field(0.33, ge=0, le=0.5, description="辅音保护率")
    main_gain: float = Field(0, ge=-20, le=20, description="主唱音量(dB)")
    backup_gain: float = Field(0, ge=-20, le=20, description="伴唱音量(dB)")
    inst_gain: float = Field(0, ge=-20, le=20, description="伴奏音量(dB)")
    reverb_rm_size: float = Field(0.15, ge=0, le=1, description="混响房间大小")
    reverb_wet: float = Field(0.2, ge=0, le=1, description="混响湿信号")
    reverb_dry: float = Field(0.8, ge=0, le=1, description="混响干信号")
    reverb_damping: float = Field(0.7, ge=0, le=1, description="混响阻尼")
    output_format: str = Field("mp3", description="输出格式: mp3 / wav")


class RVCParams(BaseModel):
    """RVC 引擎参数"""
    f0_up_key: int = Field(0, ge=-12, le=12, description="音高偏移（半音）")
    f0_method: str = Field("rmvpe", description="音高检测算法: rmvpe/crepe/harvest/pm")
    index_rate: float = Field(0.5, ge=0, le=1, description="检索特征混合比例")
    filter_radius: int = Field(3, ge=0, le=7, description="F0中值滤波半径")
    rms_mix_rate: float = Field(0.25, ge=0, le=1, description="RMS能量包络混合比例")
    protect: float = Field(0.33, ge=0, le=0.5, description="清辅音保护比例")
    output_format: str = Field("mp3", description="输出格式")


class OpenVoiceParams(BaseModel):
    """OpenVoice 引擎参数"""
    language: str = Field("ZH", description="目标语言: EN/ZH/JP/KR/ES/FR")
    speed: float = Field(1.0, ge=0.5, le=2.0, description="语速")
    tau: float = Field(0.3, ge=0, le=1, description="转换强度")
    enable_watermark: bool = Field(True, description="是否启用水印")
    output_format: str = Field("mp3", description="输出格式")


class CoverOut(BaseModel):
    id: str
    user_id: str
    title: str
    original_song_name: str
    cover_audio_path: str
    cover_image: str
    engine_type: str
    voice_profile_id: Optional[str]
    task_status: str
    task_progress: int
    task_message: str
    engine_params: str
    play_count: int
    like_count: int
    duration: float
    is_public: bool
    tags: str
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 引擎相关 ====================
class EngineInfo(BaseModel):
    id: str
    name: str
    description: str
    enabled: bool


class EngineStatus(BaseModel):
    engine_id: str
    status: str  # "online" / "offline" / "busy"
    gpu_usage: Optional[float] = None
    queue_size: int = 0
