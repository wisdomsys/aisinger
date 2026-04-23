# ===========================
# AI Cover Studio - SQLAlchemy 数据模型
# ===========================
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class EngineType(str, enum.Enum):
    AICOVERGEN = "aicovergen"
    RVC = "rvc"
    OPENVOICE = "openvoice"


# ==================== 用户模型 ====================
class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    avatar = Column(String(500), default="")
    bio = Column(String(500), default="")
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    voice_profiles = relationship("VoiceProfile", back_populates="user", cascade="all, delete-orphan")
    covers = relationship("Cover", back_populates="user", cascade="all, delete-orphan")


# ==================== 音色模型 ====================
class VoiceProfile(Base):
    __tablename__ = "voice_profiles"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(500), default="")
    engine_type = Column(SAEnum(EngineType), nullable=False)
    # RVC 专用字段
    rvc_model_path = Column(String(500), default="")
    rvc_index_path = Column(String(500), default="")
    # OpenVoice 专用字段
    reference_audio_path = Column(String(500), default="")
    tone_color_embedding_path = Column(String(500), default="")
    # 通用字段
    is_public = Column(Boolean, default=False)
    cover_image = Column(String(500), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="voice_profiles")


# ==================== 翻唱作品模型 ====================
class Cover(Base):
    __tablename__ = "covers"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    original_song_path = Column(String(500), nullable=False)
    original_song_name = Column(String(200), default="")
    cover_audio_path = Column(String(500), default="")
    cover_image = Column(String(500), default="")
    engine_type = Column(SAEnum(EngineType), nullable=False)
    voice_profile_id = Column(String, ForeignKey("voice_profiles.id"), nullable=True)
    # 任务状态
    task_status = Column(SAEnum(TaskStatus), default=TaskStatus.PENDING)
    task_progress = Column(Integer, default=0)
    task_message = Column(String(500), default="")
    # 引擎参数（JSON 字符串存储）
    engine_params = Column(Text, default="{}")
    # 统计
    play_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    duration = Column(Float, default=0)
    # 元信息
    is_public = Column(Boolean, default=True)
    tags = Column(String(500), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="covers")
    voice_profile = relationship("VoiceProfile")


# ==================== 歌曲收藏/点赞 ====================
class CoverLike(Base):
    __tablename__ = "cover_likes"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    cover_id = Column(String, ForeignKey("covers.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        # 确保一个用户只能点赞一次
        {"sqlite_autoincrement": True},
    )
