# ===========================
# AI Cover Studio - 引擎基类
# ===========================
from abc import ABC, abstractmethod
from typing import Optional, Callable, Dict, Any
from app.models.models import VoiceProfile


class BaseEngine(ABC):
    """AI 翻唱引擎基类"""

    name: str = "base"
    description: str = ""

    @abstractmethod
    def process(
        self,
        input_song_path: str,
        voice_profile: Optional[VoiceProfile],
        params: Dict[str, Any],
        output_dir: str,
        progress_callback: Optional[Callable[[int, str], None]] = None,
    ) -> str:
        """
        处理翻唱任务

        Args:
            input_song_path: 输入歌曲文件路径
            voice_profile: 音色配置（可选）
            params: 引擎参数字典
            output_dir: 输出目录
            progress_callback: 进度回调函数 (progress: int, message: str)

        Returns:
            str: 输出文件路径
        """
        pass

    @abstractmethod
    def get_available_models(self) -> list:
        """获取可用模型列表"""
        pass

    @abstractmethod
    def health_check(self) -> dict:
        """健康检查"""
        pass
