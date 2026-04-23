# ===========================
# AI Cover Studio - 翻唱业务服务层
# ===========================
import os, json, time, logging
from typing import Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.models import Cover, VoiceProfile, TaskStatus
from app.engines.aicovergen_engine import AICoverGenEngine
from app.engines.rvc_engine import RVCEngine
from app.engines.openvoice_engine import OpenVoiceEngine

logger = logging.getLogger(__name__)


class CoverService:
    """翻唱业务服务 - 协调各引擎完成翻唱任务"""

    def __init__(self):
        self.engines = {
            "aicovergen": AICoverGenEngine(),
            "rvc": RVCEngine(),
            "openvoice": OpenVoiceEngine(),
        }

    def _get_db_session(self, db_url: Optional[str] = None):
        """获取独立的数据库会话（用于后台任务）"""
        from app.core.config import DATABASE_URL
        url = db_url or DATABASE_URL
        engine = create_engine(url, connect_args={"check_same_thread": False})
        Session = sessionmaker(bind=engine)
        return Session()

    def _update_cover_status(self, db, cover_id: str, status: TaskStatus,
                              progress: int = 0, message: str = ""):
        """更新翻唱任务状态"""
        cover = db.query(Cover).filter(Cover.id == cover_id).first()
        if cover:
            cover.task_status = status
            cover.task_progress = progress
            cover.task_message = message
            db.commit()
        return cover

    def process_cover(self, cover_id: str, db_url: Optional[str] = None):
        """
        处理翻唱任务（后台异步执行）

        完整流程：
        1. 读取翻唱记录和参数
        2. 根据引擎类型分发到对应引擎
        3. 引擎处理完成后更新状态和文件路径
        """
        db = self._get_db_session(db_url)
        try:
            cover = db.query(Cover).filter(Cover.id == cover_id).first()
            if not cover:
                logger.error(f"翻唱记录不存在: {cover_id}")
                return

            # 更新状态为处理中
            self._update_cover_status(db, cover_id, TaskStatus.PROCESSING, 10, "任务开始处理...")

            # 解析引擎参数
            params = json.loads(cover.engine_params) if cover.engine_params else {}

            # 获取音色配置（如果需要）
            voice_profile = None
            if cover.voice_profile_id:
                voice_profile = db.query(VoiceProfile).filter(
                    VoiceProfile.id == cover.voice_profile_id
                ).first()

            # 分发到对应引擎
            engine = self.engines.get(cover.engine_type)
            if not engine:
                raise ValueError(f"不支持的引擎类型: {cover.engine_type}")

            self._update_cover_status(db, cover_id, TaskStatus.PROCESSING, 30, f"正在使用 {engine.name} 处理...")

            # 定义进度回调
            def progress_callback(progress: int, message: str):
                self._update_cover_status(db, cover_id, TaskStatus.PROCESSING, progress, message)

            # 执行引擎处理
            output_path = engine.process(
                input_song_path=cover.original_song_path,
                voice_profile=voice_profile,
                params=params,
                output_dir="uploads/covers",
                progress_callback=progress_callback,
            )

            if output_path and os.path.exists(output_path):
                # 获取音频时长
                duration = self._get_audio_duration(output_path)

                cover.cover_audio_path = output_path
                cover.duration = duration
                cover.task_status = TaskStatus.COMPLETED
                cover.task_progress = 100
                cover.task_message = "翻唱生成完成！"
                db.commit()
                logger.info(f"翻唱任务完成: {cover_id} -> {output_path}")
            else:
                self._update_cover_status(
                    db, cover_id, TaskStatus.FAILED, 0, "翻唱生成失败，请重试"
                )

        except Exception as e:
            logger.error(f"翻唱任务异常: {cover_id} - {str(e)}")
            self._update_cover_status(
                db, cover_id, TaskStatus.FAILED, 0, f"处理失败: {str(e)}"
            )
        finally:
            db.close()

    def _get_audio_duration(self, file_path: str) -> float:
        """获取音频文件时长"""
        try:
            from mutagen.mp3 import MP3
            from mutagen.wave import WAVE
            from mutagen.flac import FLAC

            ext = os.path.splitext(file_path)[1].lower()
            if ext == ".mp3":
                audio = MP3(file_path)
            elif ext == ".wav":
                audio = WAVE(file_path)
            elif ext == ".flac":
                audio = FLAC(file_path)
            else:
                return 0.0
            return audio.info.length
        except Exception:
            return 0.0
