"""
配置管理模块
统一管理图片和视频转换器的配置参数
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ConverterConfig:
    """转换器配置类"""

    # 输出尺寸控制 (None表示使用原始尺寸)
    max_width: Optional[int] = None
    max_height: Optional[int] = None

    # 优化功能开关
    use_aspect_ratio_correction: bool = True
    use_cache: bool = True
    use_numpy: bool = True
    use_color: bool = True

    # 字符宽高比校正系数 (默认0.5, 因为字符高>宽)
    aspect_ratio_correction: float = 0.5

    # 视频专用配置
    fps: Optional[float] = None  # None表示使用视频原始fps
    play_mode: str = "streaming"  # "streaming" 或 "buffered"

    # 尺寸警告阈值
    warning_threshold_width: int = 100  # 终端一行字符数
    warning_threshold_area: int = 250000  # 500*500

    # 字符灰度映射表路径
    char_gray_map_path: str = "char_gray_map.json"

    def __post_init__(self):
        """验证配置参数"""
        if self.max_width is not None and self.max_width <= 0:
            raise ValueError("max_width 必须大于0")
        if self.max_height is not None and self.max_height <= 0:
            raise ValueError("max_height 必须大于0")
        if self.fps is not None and self.fps <= 0:
            raise ValueError("fps 必须大于0")
        if self.play_mode not in ["streaming", "buffered"]:
            raise ValueError("play_mode 必须是 'streaming' 或 'buffered'")
        if not 0 < self.aspect_ratio_correction <= 1:
            raise ValueError("aspect_ratio_correction 必须在 (0, 1] 范围内")
