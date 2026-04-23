# ===========================
# OpenVoice 引擎适配器
# ===========================
"""
OpenVoice 引擎 - 跨语言翻唱、零样本克隆

核心管线：
1. 基础 TTS 合成（MeloTTS / BaseSpeakerTTS）
2. 音色提取（se_extractor）
3. 音色转换（ToneColorConverter）
4. 水印添加（可选）

GitHub: https://github.com/myshell-ai/OpenVoice
"""
import os, sys, uuid, logging, shutil
from typing import Optional, Callable, Dict, Any, List

from app.engines.base_engine import BaseEngine
from app.models.models import VoiceProfile

logger = logging.getLogger(__name__)


class OpenVoiceEngine(BaseEngine):
    """OpenVoice 引擎适配器"""

    name = "OpenVoice"
    description = "跨语言翻唱、零样本克隆，支持多语言切换"

    # 支持的语言列表
    SUPPORTED_LANGUAGES = {
        "EN": "英语",
        "ZH": "中文",
        "JP": "日语",
        "KR": "韩语",
        "ES": "西班牙语",
        "FR": "法语",
    }

    def __init__(self):
        self.openvoice_path = os.environ.get("OPENVOICE_PATH", "/opt/OpenVoice")
        self.checkpoints_dir = os.environ.get(
            "OPENVOICE_CHECKPOINTS", "/opt/OpenVoice/checkpoints_v2"
        )
        self._initialized = False
        self._converter = None

    def _ensure_initialized(self):
        """延迟初始化 OpenVoice"""
        if self._initialized:
            return

        if os.path.exists(self.openvoice_path):
            sys.path.insert(0, self.openvoice_path)
            try:
                import torch
                from openvoice.api import ToneColorConverter

                config_path = os.path.join(
                    self.checkpoints_dir, "converter", "config.json"
                )
                checkpoint_path = os.path.join(
                    self.checkpoints_dir, "converter", "checkpoint.pth"
                )

                if os.path.exists(config_path) and os.path.exists(checkpoint_path):
                    self._converter = ToneColorConverter(
                        config_path=config_path,
                        device="cuda:0" if torch.cuda.is_available() else "cpu",
                    )
                    self._converter.load_ckpt(checkpoint_path)
                    self._initialized = True
                    logger.info(f"OpenVoice 引擎初始化成功: {self.openvoice_path}")
                else:
                    logger.warning("OpenVoice 模型文件未找到，将使用模拟模式")

            except ImportError as e:
                logger.warning(f"OpenVoice 模块导入失败: {e}，将使用模拟模式")
        else:
            logger.warning(
                f"OpenVoice 项目未找到于 {self.openvoice_path}，将使用模拟模式"
            )

    def _extract_tone_color(self, reference_audio_path: str):
        """从参考音频中提取音色嵌入"""
        if not self._converter:
            return None

        try:
            from openvoice import se_extractor
            import torch

            # 检查是否已有缓存的音色嵌入
            cache_path = reference_audio_path.replace(
                os.path.splitext(reference_audio_path)[1], ".se.pth"
            )
            if os.path.exists(cache_path):
                return torch.load(cache_path)

            # 提取音色嵌入
            target_se, _ = se_extractor.get_se(
                reference_audio_path,
                tone_color_converter=self._converter,
                vad=True,
            )

            # 缓存音色嵌入
            torch.save(target_se, cache_path)
            return target_se

        except Exception as e:
            logger.error(f"音色提取失败: {e}")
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
        使用 OpenVoice 进行跨语言翻唱

        参数说明：
        - language: 目标语言（EN/ZH/JP/KR/ES/FR）
        - speed: 语速（0.5到2.0）
        - tau: 转换强度（0到1）
        - enable_watermark: 是否启用水印
        - output_format: 输出格式
        """
        self._ensure_initialized()
        os.makedirs(output_dir, exist_ok=True)

        if not voice_profile or not voice_profile.reference_audio_path:
            raise ValueError("OpenVoice 引擎需要提供参考音频音色")

        output_format = params.get("output_format", "mp3")
        output_filename = f"cover_{uuid.uuid4().hex[:12]}.{output_format}"
        output_path = os.path.join(output_dir, output_filename)

        def _progress(pct, msg):
            if progress_callback:
                progress_callback(pct, msg)

        try:
            language = params.get("language", "ZH")
            speed = params.get("speed", 1.0)
            tau = params.get("tau", 0.3)

            _progress(35, "正在提取参考音色...")

            if self._initialized and self._converter:
                # 提取目标音色
                target_se = self._extract_tone_color(
                    voice_profile.reference_audio_path
                )

                _progress(55, f"正在生成 {self.SUPPORTED_LANGUAGES.get(language, language)} 语音...")

                # 使用 MeloTTS 生成基础语音
                try:
                    from melo.api import TTS
                    import torch

                    tts = TTS(language=language, device="cuda:0" if torch.cuda.is_available() else "cpu")

                    # 从输入歌曲中提取歌词（简化处理：使用文件名作为歌词）
                    # 实际项目中应集成 ASR 模型提取歌词
                    lyrics = os.path.splitext(
                        os.path.basename(input_song_path)
                    )[0]

                    tmp_src_path = os.path.join(output_dir, f"tmp_{uuid.uuid4().hex[:8]}.wav")
                    tts.tts_to_file(lyrics, speaker_id=0, src_path=tmp_src_path, speed=speed)

                    _progress(75, "正在进行音色转换...")

                    # 加载源音色嵌入
                    source_se_path = os.path.join(
                        self.checkpoints_dir, "base_speakers", "ses",
                        f"{language.lower()}-default.pth"
                    )
                    source_se = torch.load(source_se_path) if os.path.exists(source_se_path) else None

                    if source_se is not None:
                        # 执行音色转换
                        self._converter.convert(
                            audio_src_path=tmp_src_path,
                            src_se=source_se,
                            tgt_se=target_se,
                            output_path=output_path,
                            tau=tau,
                            message="@MyShell" if params.get("enable_watermark", True) else None,
                        )

                        # 清理临时文件
                        if os.path.exists(tmp_src_path):
                            os.remove(tmp_src_path)

                        _progress(100, "跨语言翻唱完成！")
                        return output_path

                except ImportError:
                    logger.warning("MeloTTS 未安装，使用模拟模式")
                except Exception as e:
                    logger.error(f"OpenVoice 处理异常: {e}")
                    raise

            # 模拟模式
            _progress(60, "模拟模式：处理中...")
            shutil.copy(input_song_path, output_path)
            _progress(100, "跨语言翻唱完成（模拟模式）！")
            return output_path

        except Exception as e:
            logger.error(f"OpenVoice 处理失败: {e}")
            raise

    def get_available_models(self) -> List[Dict]:
        """获取 OpenVoice 支持的语言列表"""
        return [
            {"id": code, "name": name, "engine": "openvoice"}
            for code, name in self.SUPPORTED_LANGUAGES.items()
        ]

    def health_check(self) -> dict:
        """健康检查"""
        self._ensure_initialized()
        import torch

        return {
            "engine": "openvoice",
            "status": "online" if self._initialized else "offline",
            "path": self.openvoice_path,
            "device": "cuda" if torch.cuda.is_available() else "cpu",
            "supported_languages": list(self.SUPPORTED_LANGUAGES.keys()),
        }
