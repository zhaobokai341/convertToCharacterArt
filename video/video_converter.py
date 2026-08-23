"""
视频转换器模块
将视频转换为字符画帧序列
"""

from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from PIL import Image

from core.config import ConverterConfig
from core.char_gray_map import CharGrayMapManager
from utils.output import save_char_art
from utils.size_warning import check_size_warning


class VideoConverter:
    """视频转换器类"""

    def __init__(self, video_path: str, config: Optional[ConverterConfig] = None):
        """
        初始化视频转换器

        参数:
            video_path: 视频文件路径
            config: 转换器配置
        """
        self.video_path = video_path
        self.config = config or ConverterConfig()

        # 打开视频
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            raise ValueError(f"无法打开视频文件: {video_path}")

        # 获取视频信息
        self.original_fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.original_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.original_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # 使用配置的fps或原始fps
        self.fps = self.config.fps if self.config.fps else self.original_fps
        
        # 计算跳帧参数（用于快放）
        if self.fps > self.original_fps:
            # 用户指定的fps大于原始fps，需要跳帧
            self.frame_skip = max(1, int(self.fps / self.original_fps))
            self.effective_fps = self.original_fps / self.frame_skip
            print(f"  快放模式: 每 {self.frame_skip} 帧处理1帧")
            print(f"  有效帧率: {self.effective_fps:.2f} fps")
        else:
            # 不跳帧或慢放
            self.frame_skip = 1
            self.effective_fps = self.fps

        # 创建图片转换器用于单帧转换
        self.image_converter = None

        # 字符灰度映射表
        self.char_map_manager = CharGrayMapManager()
        self.char_map_manager.load(self.config.char_gray_map_path)

        # 计算输出尺寸
        self.output_width, self.output_height = self._calculate_output_dimensions()

        print("视频信息:")
        print(f"  原始尺寸: {self.original_width} x {self.original_height}")
        print(f"  输出尺寸: {self.output_width} x {self.output_height}")
        print(f"  原始帧率: {self.original_fps:.2f} fps")
        print(f"  使用帧率: {self.fps:.2f} fps")
        print(f"  总帧数: {self.total_frames}")
        print(f"  时长: {self.total_frames / self.original_fps:.2f} 秒")

    def _calculate_output_dimensions(self) -> tuple[int, int]:
        """计算输出尺寸"""
        max_width = self.config.max_width
        max_height = self.config.max_height

        # 如果未指定尺寸,使用原始尺寸
        if max_width is None and max_height is None:
            return self.original_width, self.original_height

        # 如果只指定了一个维度
        if max_width is None:
            max_width = self.original_width
        if max_height is None:
            max_height = self.original_height

        # 如果视频已经在限制范围内
        if self.original_width <= max_width and self.original_height <= max_height:
            return self.original_width, self.original_height

        # 计算缩放比例
        # 直接使用用户指定的宽高限制，不预先压缩高度
        # 字符宽高比校正在输出时自然体现（字符高>宽）
        
        # 计算宽高比
        width_ratio = max_width / self.original_width
        height_ratio = max_height / self.original_height
        scale_ratio = min(width_ratio, height_ratio)

        # 计算新尺寸
        new_width = round(self.original_width * scale_ratio)
        new_height = round(self.original_height * scale_ratio)

        # 确保至少为1且不超过限制
        new_width = max(1, min(new_width, max_width))
        new_height = max(1, min(new_height, max_height))

        return new_width, new_height

    def convert_frame(self, frame_index: int) -> list:
        """
        转换指定帧为字符画

        参数:
            frame_index: 帧索引

        返回:
            二维字符列表
        """
        # 跳转到指定帧
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = self.cap.read()

        if not ret:
            raise ValueError(f"无法读取帧 {frame_index}")

        # 转换BGR到RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # 缩放到目标尺寸
        if frame_rgb.shape[1] != self.output_width or frame_rgb.shape[0] != self.output_height:
            frame_rgb = cv2.resize(frame_rgb, (self.output_width, self.output_height),
                                  interpolation=cv2.INTER_LANCZOS4)

        # 转换为PIL Image
        pil_img = Image.fromarray(frame_rgb)

        # 转换为灰度图(如果需要)
        if self.config.use_color:
            img_gray = pil_img.convert('L')
            img_color = pil_img.convert('RGB')
        else:
            img_gray = pil_img.convert('L')
            img_color = None

        # 转换像素为字符
        return self._convert_pixels_to_chars(img_gray, img_color)

    def _convert_pixels_to_chars(
            self, img_gray: Image.Image, img_color: Optional[Image.Image]
    ) -> list:
        """将像素转换为字符"""
        if self.config.use_numpy:
            return self._convert_with_numpy(img_gray, img_color)
        return self._convert_basic(img_gray, img_color)

    def _convert_with_numpy(self, img_gray: Image.Image, img_color: Optional[Image.Image]) -> list:
        """使用numpy加速转换(全向量化)"""
        gray_array = np.array(img_gray)
        gray_values = self.char_map_manager.gray_values
        chars = self.char_map_manager.chars

        # 批量查找
        positions = np.searchsorted(gray_values, gray_array, side='left')
        positions = np.clip(positions, 0, self.char_map_manager.size - 1)

        # 比较前后字符
        prev_positions = np.clip(positions - 1, 0, self.char_map_manager.size - 1)
        diff_current = np.abs(gray_array.astype(np.int32) - gray_values[positions])
        diff_prev = np.abs(gray_array.astype(np.int32) - gray_values[prev_positions])

        use_prev = diff_prev <= diff_current
        final_positions = np.where(use_prev, prev_positions, positions)

        # 全向量化: 用numpy数组索引替代Python循环
        char_array = np.array(chars)
        char_grid = char_array[final_positions]

        if self.config.use_color:
            color_array = np.array(img_color)
            # 构建(字符, 颜色)元组网格
            char_art = []
            for y in range(char_grid.shape[0]):
                row = [
                    (char_grid[y, x], tuple(color_array[y, x]))
                    for x in range(char_grid.shape[1])
                ]
                char_art.append(row)
        else:
            # 纯字符: 直接转列表
            char_art = char_grid.tolist()

        return char_art

    def _convert_basic(self, img_gray: Image.Image, img_color: Optional[Image.Image]) -> list:
        """基础转换方法(使用numpy数组加速getpixel)"""
        import bisect

        gray_values = self.char_map_manager.gray_values
        chars = self.char_map_manager.chars

        # 使用numpy数组替代慢速的getpixel
        gray_array = np.array(img_gray)
        height, width = gray_array.shape

        char_art = []
        for y in range(height):
            row = []
            for x in range(width):
                pixel_gray = int(gray_array[y, x])

                # 二分查找
                pos = bisect.bisect_left(gray_values, pixel_gray)
                pos = max(0, min(pos, len(chars) - 1))

                if pos > 0:
                    diff_current = abs(pixel_gray - gray_values[pos])
                    diff_prev = abs(pixel_gray - gray_values[pos - 1])
                    if diff_prev <= diff_current:
                        pos -= 1

                char = chars[pos]

                if self.config.use_color:
                    color = tuple(img_color.getpixel((x, y)))
                    row.append((char, color))
                else:
                    row.append(char)

            char_art.append(row)

        return char_art

    def convert_all_frames(self, progress_callback=None) -> list:
        """
        转换所有帧(缓冲模式)

        参数:
            progress_callback: 进度回调函数 callback(current, total)

        返回:
            所有帧的字符画列表
        """
        frame_skip = self.frame_skip
        effective_total = (self.total_frames + frame_skip - 1) // frame_skip
        print(f"\n正在转换所有帧 (共 {self.total_frames} 帧, 跳帧: {frame_skip}, 实际处理: {effective_total} 帧)...\n")

        all_frames = []
        for i in range(0, self.total_frames, frame_skip):
            frame_art = self.convert_frame(i)
            all_frames.append(frame_art)

            # 显示进度(使用\r覆盖输出)
            current = len(all_frames)
            if progress_callback:
                progress_callback(current, effective_total)
            else:
                print(f"\r进度: {current}/{effective_total} 帧", end='', flush=True)

        print()  # 换行
        print("\n所有帧转换完成!")
        return all_frames

    def save_frames(self, output_dir: str) -> None:
        """
        保存所有帧到文件夹

        参数:
            output_dir: 输出目录路径
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        frame_skip = self.frame_skip
        effective_total = (self.total_frames + frame_skip - 1) // frame_skip

        print(f"\n正在保存帧到: {output_path}")
        print(f"共 {self.total_frames} 帧, 跳帧: {frame_skip}, 实际保存: {effective_total} 帧\n")

        saved_count = 0
        for i in range(0, self.total_frames, frame_skip):
            frame_art = self.convert_frame(i)

            # 保存为文件
            frame_filename = output_path / f"frame_{saved_count:05d}.txt"
            save_char_art(frame_art, str(frame_filename), self.config.use_color)
            saved_count += 1

            # 使用\r覆盖输出进度
            print(f"\r进度: {saved_count}/{effective_total} 帧", end='', flush=True)

        print()  # 换行
        print(f"\n所有帧已保存到: {output_path}")

    def check_size_warning(self, char_art: list) -> bool:
        """检查是否需要尺寸警告"""
        return check_size_warning(
            char_art,
            self.config.warning_threshold_width,
            self.config.warning_threshold_area
        )

    def get_video_info(self) -> dict:
        """获取视频信息"""
        return {
            'fps': self.fps,
            'original_fps': self.original_fps,
            'total_frames': self.total_frames,
            'original_width': self.original_width,
            'original_height': self.original_height,
            'output_width': self.output_width,
            'output_height': self.output_height,
            'duration': self.total_frames / self.original_fps if self.original_fps > 0 else 0
        }

    def release(self):
        """释放视频资源"""
        if hasattr(self, 'cap') and self.cap.isOpened():
            self.cap.release()

    def __enter__(self):
        """支持上下文管理器"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文时释放资源"""
        self.release()
        return False