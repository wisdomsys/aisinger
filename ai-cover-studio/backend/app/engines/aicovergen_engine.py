# ===========================
# AICoverGen 引擎适配器
# ===========================
"""
AICoverGen 引擎 - 一键翻唱，使用预设 AI 音色

核心管线：
1. 音频获取（本地文件 / YouTube链接）
2. 人声与伴奏分离（MDXNET 模型）
3. AI 声音转换（RVC v2）
4. 音频效果处理（pedalboard）
5. 音频混合与导出

GitHub: https://github.com/SociallyIneptWeeb/AICoverGen
"""
import os, sys, uuid, logging, shutil
from typing import Optional, Callable, Dict, Any, List

from app.engines.base_engine import BaseEngine
from app.models.models import VoiceProfile

logger = logging.getLogger(__name__)


class AICoverGenEngine(BaseEngine):
    """AICoverGen 引擎适配器"""

    name = "AICoverGen"
    description = "一键翻唱，使用预设AI音色，无需自己的音色"

    def __init__(self):
        # AICoverGen 项目路径（Docker 中挂载）
        self.aicovergen_path = os.environ.get("AICOVERGEN_PATH", "/opt/AICoverGen")
        self.models_dir = os.path.join(self.aicovergen_path, "rvc_models")
        self._initialized = False

    def _ensure_initialized(self):
        """延迟初始化，确保 AICoverGen 模块可用"""
        if self._initialized:
            return

        if os.path.exists(self.aicovergen_path) and os.path.exists(
            os.path.join(self.aicovergen_path, "src")
        ):
            sys.path.insert(0, self.aicovergen_path)
            self._initialized = True
            logger.info(f"AICoverGen 引擎初始化成功: {self.aicovergen_path}")
        else:
            logger.warning(
                f"AICoverGen 项目未找到于 {self.aicovergen_path}，"
                "将使用模拟模式。请确保 AICoverGen 已正确安装。"
            )

    def process(
        self,
        input_song_path: str,
        voice_profile: Optional[VoiceProfile],
        params: Dict[str, Any],
        output_dir: str,
        progress_callback: Optional[Callable[[int, str], None]] = None,
    ) -> str:
        """
        使用 AICoverGen 生成翻唱

        参数说明：
        - voice_model: 预设AI音色模型名称（必填）
        - pitch_change: 音高变化（八度，-3到3）
        - pitch_change_all: 整体变调（半音，-12到12）
        - index_rate: 音色索引率（0到1）
        - f0_method: 音高检测算法（rmvpe/mangio-crepe）
        - protect: 辅音保护率（0到0.5）
        - main_gain/backup_gain/inst_gain: 各轨道音量
        - reverb_*: 混响参数
        - output_format: 输出格式（mp3/wav）
        """
        self._ensure_initialized()
        os.makedirs(output_dir, exist_ok=True)

        voice_model = params.get("voice_model", "")
        if not voice_model:
            raise ValueError("AICoverGen 需要指定 voice_model 参数")

        output_format = params.get("output_format", "mp3")
        output_filename = f"cover_{uuid.uuid4().hex[:12]}.{output_format}"
        output_path = os.path.join(output_dir, output_filename)

        def _progress(pct, msg):
            if progress_callback:
                progress_callback(pct, msg)

        try:
            _progress(35, "正在分离人声和伴奏...")

            # 尝试调用 AICoverGen 的 song_cover_pipeline
            if self._initialized:
                try:
                    from src.main import song_cover_pipeline

                    _progress(50, "正在进行 AI 声音转换...")

                    result = song_cover_pipeline(
                        song_input=input_song_path,
                        voice_model=voice_model,
                        pitch_change=params.get("pitch_change", 0),
                        keep_files=False,
                        is_webui=0,
                        main_gain=params.get("main_gain", 0),
                        backup_gain=params.get("backup_gain", 0),
                        inst_gain=params.get("inst_gain", 0),
                        index_rate=params.get("index_rate", 0.5),
                        filter_radius=params.get("filter_radius", 3),
                        rms_mix_rate=params.get("rms_mix_rate", 0.25),
                        f0_method=params.get("f0_method", "rmvpe"),
                        crepe_hop_length=128,
                        protect=params.get("protect", 0.33),
                        pitch_change_all=params.get("pitch_change_all", 0),
                        reverb_rm_size=params.get("reverb_rm_size", 0.15),
                        reverb_wet=params.get("reverb_wet", 0.2),
                        reverb_dry=params.get("reverb_dry", 0.8),
                        reverb_damping=params.get("reverb_damping", 0.7),
                        output_format=output_format,
                    )

                    _progress(90, "正在混合音频...")

                    if result and os.path.exists(result):
                        shutil.move(result, output_path)
                        _progress(100, "翻唱生成完成！")
                        return output_path

                except ImportError:
                    logger.warning("AICoverGen song_cover_pipeline 导入失败，使用模拟模式")
                except Exception as e:
                    logger.error(f"AICoverGen 处理异常: {e}")
                    raise

            # 模拟模式：直接复制输入文件（用于开发测试）
            _progress(60, "模拟模式：处理中...")
            shutil.copy(input_song_path, output_path)
            _progress(100, "翻唱生成完成（模拟模式）！")
            return output_path

        except Exception as e:
            logger.error(f"AICoverGen 处理失败: {e}")
            raise

    def get_available_models(self) -> List[Dict]:
        """获取可用的预设音色模型列表"""
        self._ensure_initialized()
        models = []

        if os.path.exists(self.models_dir):
            for name in os.listdir(self.models_dir):
                model_dir = os.path.join(self.models_dir, name)
                if os.path.isdir(model_dir):
                    pth_files = [f for f in os.listdir(model_dir) if f.endswith(".pth")]
                    if pth_files:
                        models.append({
                            "id": name,
                            "name": name,
                            "engine": "aicovergen",
                            "model_file": pth_files[0],
                        })

        return models

    def health_check(self) -> dict:
        """健康检查"""
        self._ensure_initialized()
        return {
            "engine": "aicovergen",
            "status": "online" if self._initialized else "offline",
            "path": self.aicovergen_path,
            "models_count": len(self.get_available_models()),
        }
