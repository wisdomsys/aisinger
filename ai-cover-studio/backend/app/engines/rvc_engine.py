# ===========================
# RVC 引擎适配器
# ===========================
"""
RVC (Retrieval-based Voice Conversion) 引擎 - 音色克隆最强

核心管线：
1. HuBERT/ContentVec 特征提取
2. FAISS 检索 + 特征混合
3. F0 (音高) 提取 (RMVPE/CREPE)
4. VITS 生成器推理
5. 后处理 (RMS能量包络混合)

GitHub: https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI
"""
import os, sys, uuid, logging, shutil
from typing import Optional, Callable, Dict, Any, List

from app.engines.base_engine import BaseEngine
from app.models.models import VoiceProfile

logger = logging.getLogger(__name__)


class RVCEngine(BaseEngine):
    """RVC 引擎适配器"""

    name = "RVC"
    description = "音色克隆最强，使用自己训练的音色模型"

    def __init__(self):
        self.rvc_path = os.environ.get("RVC_PATH", "/opt/RVC")
        self._initialized = False
        self._vc = None

    def _ensure_initialized(self):
        """延迟初始化 RVC"""
        if self._initialized:
            return

        if os.path.exists(self.rvc_path):
            sys.path.insert(0, self.rvc_path)
            try:
                from infer.modules.vc.modules import VC
                from configs.config import Config

                config = Config()
                self._vc = VC(config)
                self._initialized = True
                logger.info(f"RVC 引擎初始化成功: {self.rvc_path}")
            except ImportError as e:
                logger.warning(f"RVC 模块导入失败: {e}，将使用模拟模式")
        else:
            logger.warning(
                f"RVC 项目未找到于 {self.rvc_path}，将使用模拟模式"
            )

    def _load_voice_model(self, voice_profile: VoiceProfile):
        """加载 RVC 音色模型"""
        if not self._vc or not voice_profile:
            return

        model_path = voice_profile.rvc_model_path
        index_path = voice_profile.rvc_index_path

        if model_path and os.path.exists(model_path):
            try:
                # 设置模型路径
                self._vc.config.weight_root = os.path.dirname(model_path)
                self._vc.get_vc(sid=0)
                logger.info(f"RVC 模型加载成功: {model_path}")
            except Exception as e:
                logger.error(f"RVC 模型加载失败: {e}")
                raise

    def process(
        self,
        input_song_path: str,
        voice_profile: Optional[VoiceProfile],
        params: Dict[str, Any],
        output_dir: str,
        progress_callback: Optional[Callable[[int, str], None]] = None,
    ) -> str:
        """
        使用 RVC 进行音色转换

        参数说明：
        - f0_up_key: 音高偏移（半音，-12到12）
        - f0_method: 音高检测算法（rmvpe/crepe/harvest/pm）
        - index_rate: 检索特征混合比例（0到1）
        - filter_radius: F0中值滤波半径（0到7）
        - rms_mix_rate: RMS能量包络混合比例（0到1）
        - protect: 清辅音保护比例（0到0.5）
        - output_format: 输出格式
        """
        self._ensure_initialized()
        os.makedirs(output_dir, exist_ok=True)

        if not voice_profile:
            raise ValueError("RVC 引擎需要提供音色配置")

        output_format = params.get("output_format", "mp3")
        output_filename = f"cover_{uuid.uuid4().hex[:12]}.{output_format}"
        output_path = os.path.join(output_dir, output_filename)

        def _progress(pct, msg):
            if progress_callback:
                progress_callback(pct, msg)

        try:
            _progress(35, "正在加载 RVC 音色模型...")
            self._load_voice_model(voice_profile)

            _progress(50, "正在进行音色转换...")

            if self._initialized and self._vc:
                try:
                    import soundfile as sf
                    import numpy as np

                    info, (sr, audio) = self._vc.vc_single(
                        sid=0,
                        input_audio_path=input_song_path,
                        f0_up_key=params.get("f0_up_key", 0),
                        f0_method=params.get("f0_method", "rmvpe"),
                        file_index=voice_profile.rvc_index_path or "",
                        file_index2="",
                        index_rate=params.get("index_rate", 0.5),
                        filter_radius=params.get("filter_radius", 3),
                        resample_sr=0,
                        rms_mix_rate=params.get("rms_mix_rate", 0.25),
                        protect=params.get("protect", 0.33),
                    )

                    _progress(85, "正在导出音频...")

                    sf.write(output_path, audio, sr)
                    _progress(100, "音色转换完成！")
                    return output_path

                except Exception as e:
                    logger.error(f"RVC 推理异常: {e}")
                    raise

            # 模拟模式
            _progress(60, "模拟模式：处理中...")
            shutil.copy(input_song_path, output_path)
            _progress(100, "音色转换完成（模拟模式）！")
            return output_path

        except Exception as e:
            logger.error(f"RVC 处理失败: {e}")
            raise

    def get_available_models(self) -> List[Dict]:
        """获取可用的 RVC 模型（从数据库中查询用户上传的音色）"""
        # RVC 模型由用户自行上传和管理，不提供预设模型
        return []

    def health_check(self) -> dict:
        """健康检查"""
        self._ensure_initialized()
        return {
            "engine": "rvc",
            "status": "online" if self._initialized else "offline",
            "path": self.rvc_path,
        }
