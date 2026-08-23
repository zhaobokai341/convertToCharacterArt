"""
图片转字符画模块
将图片转换为字符画,使用预计算的字符灰度映射表进行匹配
支持多种优化功能: 字符宽高比调整、缓存优化、numpy加速、彩色字符画
"""

from PIL import Image
import json
import bisect
import numpy as np
from pathlib import Path
from typing import Optional


class CharGrayMapCache:
    """字符灰度映射表缓存管理器"""

    def __init__(self):
        self._gray_values: Optional[np.ndarray] = None
        self._chars: Optional[list[str]] = None
        self._is_loaded = False

    def load(self, filepath: str) -> None:
        """
        加载字符灰度映射表并预计算缓存

        参数:
            filepath: JSON文件路径
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        char_gray_list = [(char, gray) for char, gray in data["char_gray_map"]]

        # 预计算缓存: 分离字符和灰度值
        self._chars = [char for char, _ in char_gray_list]
        self._gray_values = np.array([gray for _, gray in char_gray_list], dtype=np.int32)
        self._is_loaded = True

    @property
    def is_loaded(self) -> bool:
        """是否已加载"""
        return self._is_loaded

    @property
    def gray_values(self) -> np.ndarray:
        """获取灰度值数组"""
        if not self._is_loaded:
            raise ValueError("缓存未加载")
        return self._gray_values

    @property
    def chars(self) -> list[str]:
        """获取字符列表"""
        if not self._is_loaded:
            raise ValueError("缓存未加载")
        return self._chars

    @property
    def size(self) -> int:
        """获取字符数量"""
        return len(self._chars)


def load_char_gray_map(filepath: str) -> list[tuple[str, int]]:
    """
    从JSON文件加载字符灰度映射表 (兼容旧接口)

    参数:
        filepath: JSON文件路径

    返回:
        按灰度值排序的字符列表 [(字符, 灰度值), ...]
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return [(char, gray) for char, gray in data["char_gray_map"]]


def binary_search_closest_char(gray_value: int, char_gray_list: list[tuple[str, int]]) -> str:
    """
    使用二分查找找到与给定灰度值最匹配的字符 (旧接口)

    参数:
        gray_value: 像素灰度值 (0-255)
        char_gray_list: 已排序的字符灰度列表 [(字符, 灰度值), ...]

    返回:
        最匹配的字符
    """
    gray_values = [gray for _, gray in char_gray_list]
    pos = bisect.bisect_left(gray_values, gray_value)

    if pos == 0:
        return char_gray_list[0][0]
    if pos == len(char_gray_list):
        return char_gray_list[-1][0]

    before_char, before_gray = char_gray_list[pos - 1]
    after_char, after_gray = char_gray_list[pos]

    if abs(gray_value - before_gray) <= abs(gray_value - after_gray):
        return before_char
    else:
        return after_char


def find_closest_char_with_cache(gray_value: int, cache: CharGrayMapCache) -> str:
    """
    使用缓存的二分查找找到最匹配的字符

    参数:
        gray_value: 像素灰度值 (0-255)
        cache: 字符灰度映射表缓存

    返回:
        最匹配的字符
    """
    pos = bisect.bisect_left(cache.gray_values, gray_value)

    if pos == 0:
        return cache.chars[0]
    if pos == cache.size:
        return cache.chars[-1]

    before_gray = cache.gray_values[pos - 1]
    after_gray = cache.gray_values[pos]

    if abs(gray_value - before_gray) <= abs(gray_value - after_gray):
        return cache.chars[pos - 1]
    else:
        return cache.chars[pos]


def calculate_resize_dimensions(
    original_width: int,
    original_height: int,
    max_width: int = 40,
    max_height: int = 40,
    aspect_ratio_correction: float = 0.5
) -> tuple[int, int]:
    """
    根据原始图片尺寸和最大输出限制,计算缩放后的尺寸

    字符通常高>宽(约2:1),所以需要校正以保持视觉比例。
    校正方法: 将高度除以校正系数,使输出行数减少,视觉上更接近原始比例。

    参数:
        original_width: 原始宽度
        original_height: 原始高度
        max_width: 最大输出宽度 (默认40)
        max_height: 最大输出高度 (默认40)
        aspect_ratio_correction: 字符宽高比校正系数 (默认0.5, 因为字符高>宽)

    返回:
        (新宽度, 新高度)
    """
    # 计算缩放比例
    # 直接使用用户指定的宽高限制，不预先压缩高度
    # 字符宽高比校正在输出时自然体现（字符高>宽）
    
    # 计算宽高比
    width_ratio = max_width / original_width
    height_ratio = max_height / original_height

    # 选择较小的缩放比例,确保不超出限制
    scale_ratio = min(width_ratio, height_ratio)

    # 计算新尺寸
    new_width = round(original_width * scale_ratio)
    new_height = round(original_height * scale_ratio)

    # 确保至少为1且不超过限制
    new_width = max(1, min(new_width, max_width))
    new_height = max(1, min(new_height, max_height))

    return new_width, new_height


def convert_image_to_chars(
    image_path: str,
    char_gray_list: list[tuple[str, int]],
    max_width: int = 40,
    max_height: int = 40,
    use_aspect_ratio_correction: bool = True,
    use_cache: bool = True,
    use_numpy: bool = True,
    use_color: bool = False,
    char_gray_map_path: str = "char_gray_map.json"
) -> list[list[str]] | list[list[tuple[str, tuple[int, int, int]]]]:
    """
    将图片转换为二维字符列表

    参数:
        image_path: 图片文件路径
        char_gray_list: 已排序的字符灰度列表
        max_width: 最大输出宽度 (默认40)
        max_height: 最大输出高度 (默认40)
        use_aspect_ratio_correction: 是否使用字符宽高比校正 (默认True)
        use_cache: 是否使用缓存优化 (默认True)
        use_numpy: 是否使用numpy加速 (默认True)
        use_color: 是否保留颜色信息 (默认False)
        char_gray_map_path: 字符灰度映射表路径 (默认"char_gray_map.json")

    返回:
        二维字符列表 list[list[str]] 或带颜色的字符列表 list[list[tuple[str, tuple[int, int, int]]]]
    """
    print(f"正在读取图片: {image_path}")

    # 读取图片
    img_original = Image.open(image_path)
    try:
        if use_color:
            img_gray = img_original.convert('L')
            img_color = img_original.convert('RGB')
        else:
            img_gray = img_original.convert('L')
            img_color = None

        original_width, original_height = img_gray.size
        print(f"原始图片尺寸: {original_width} x {original_height}")

        # 计算缩放后的尺寸
        aspect_ratio_correction = 0.5 if use_aspect_ratio_correction else 1.0
        new_width, new_height = calculate_resize_dimensions(
            original_width, original_height, max_width, max_height, aspect_ratio_correction
        )
        print(f"缩放后尺寸: {new_width} x {new_height}")

        # 缩放图片
        if new_width != original_width or new_height != original_height:
            print("正在缩放图片...")
            img_gray = img_gray.resize((new_width, new_height), Image.Resampling.LANCZOS)
            if img_color:
                img_color = img_color.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # 转换像素为字符
        print("正在转换像素为字符...")

        if use_numpy and use_cache:
            # 使用numpy + 缓存优化
            cache = CharGrayMapCache()
            cache.load(char_gray_map_path)
            char_art = _convert_with_numpy_and_cache(
                img_gray, img_color, cache, use_color
            )
        elif use_numpy:
            # 仅使用numpy
            char_art = _convert_with_numpy(
                img_gray, img_color, char_gray_list, use_color
            )
        elif use_cache:
            # 仅使用缓存
            cache = CharGrayMapCache()
            cache.load(char_gray_map_path)
            char_art = _convert_with_cache(
                img_gray, img_color, cache, use_color
            )
        else:
            # 原始方法
            char_art = _convert_basic(
                img_gray, img_color, char_gray_list, use_color
            )

        print("转换完成!")
    finally:
        img_original.close()
        if img_color:
            img_color.close()

    return char_art


def _convert_with_numpy_and_cache(
    img_gray: Image.Image,
    img_color: Optional[Image.Image],
    cache: CharGrayMapCache,
    use_color: bool
) -> list[list[str]] | list[list[tuple[str, tuple[int, int, int]]]]:
    """使用numpy和缓存优化的转换方法"""
    # 转换为numpy数组
    gray_array = np.array(img_gray)

    # 使用numpy向量化查找
    # 对每个灰度值,找到最接近的字符索引
    gray_values = cache.gray_values
    chars = cache.chars

    # 使用searchsorted进行批量查找
    positions = np.searchsorted(gray_values, gray_array, side='left')

    # 处理边界情况
    positions = np.clip(positions, 0, cache.size - 1)

    # 比较前后字符,选择更接近的
    prev_positions = np.clip(positions - 1, 0, cache.size - 1)
    diff_current = np.abs(gray_array.astype(np.int32) - gray_values[positions])
    diff_prev = np.abs(gray_array.astype(np.int32) - gray_values[prev_positions])

    # 选择差值更小的
    use_prev = diff_prev <= diff_current
    final_positions = np.where(use_prev, prev_positions, positions)

    # 转换为字符
    if use_color:
        color_array = np.array(img_color)
        char_art = []
        for y in range(gray_array.shape[0]):
            row = []
            for x in range(gray_array.shape[1]):
                char = chars[final_positions[y, x]]
                color = tuple(color_array[y, x])
                row.append((char, color))
            char_art.append(row)
    else:
        char_art = [[chars[final_positions[y, x]] for x in range(gray_array.shape[1])]
                    for y in range(gray_array.shape[0])]

    return char_art


def _convert_with_numpy(
    img_gray: Image.Image,
    img_color: Optional[Image.Image],
    char_gray_list: list[tuple[str, int]],
    use_color: bool
) -> list[list[str]] | list[list[tuple[str, tuple[int, int, int]]]]:
    """仅使用numpy的转换方法"""
    gray_array = np.array(img_gray)
    gray_values = np.array([g for _, g in char_gray_list])
    chars = [c for c, _ in char_gray_list]

    positions = np.searchsorted(gray_values, gray_array, side='left')
    positions = np.clip(positions, 0, len(char_gray_list) - 1)

    prev_positions = np.clip(positions - 1, 0, len(char_gray_list) - 1)
    diff_current = np.abs(gray_array.astype(np.int32) - gray_values[positions])
    diff_prev = np.abs(gray_array.astype(np.int32) - gray_values[prev_positions])

    use_prev = diff_prev <= diff_current
    final_positions = np.where(use_prev, prev_positions, positions)

    if use_color:
        color_array = np.array(img_color)
        char_art = []
        for y in range(gray_array.shape[0]):
            row = []
            for x in range(gray_array.shape[1]):
                char = chars[final_positions[y, x]]
                color = tuple(color_array[y, x])
                row.append((char, color))
            char_art.append(row)
    else:
        char_art = [[chars[final_positions[y, x]] for x in range(gray_array.shape[1])]
                    for y in range(gray_array.shape[0])]

    return char_art


def _convert_with_cache(
    img_gray: Image.Image,
    img_color: Optional[Image.Image],
    cache: CharGrayMapCache,
    use_color: bool
) -> list[list[str]] | list[list[tuple[str, tuple[int, int, int]]]]:
    """仅使用缓存优化的转换方法"""
    char_art = []

    for y in range(img_gray.height):
        row = []
        for x in range(img_gray.width):
            pixel_gray = img_gray.getpixel((x, y))
            char = find_closest_char_with_cache(pixel_gray, cache)

            if use_color:
                color = img_color.getpixel((x, y))
                row.append((char, color))
            else:
                row.append(char)

        char_art.append(row)

        if (y + 1) % 50 == 0 or y == img_gray.height - 1:
            print(f"进度: {y + 1}/{img_gray.height} 行")

    return char_art


def _convert_basic(
    img_gray: Image.Image,
    img_color: Optional[Image.Image],
    char_gray_list: list[tuple[str, int]],
    use_color: bool
) -> list[list[str]] | list[list[tuple[str, tuple[int, int, int]]]]:
    """原始转换方法"""
    char_art = []

    for y in range(img_gray.height):
        row = []
        for x in range(img_gray.width):
            pixel_gray = img_gray.getpixel((x, y))
            char = binary_search_closest_char(pixel_gray, char_gray_list)

            if use_color:
                color = img_color.getpixel((x, y))
                row.append((char, color))
            else:
                row.append(char)

        char_art.append(row)

        if (y + 1) % 50 == 0 or y == img_gray.height - 1:
            print(f"进度: {y + 1}/{img_gray.height} 行")

    return char_art


def print_char_art(char_art: list[list[str]] | list[list[tuple[str, tuple[int, int, int]]]],
                   use_color: bool = False) -> None:
    """
    将二维字符列表打印成字符画

    参数:
        char_art: 二维字符列表
        use_color: 是否使用ANSI颜色 (默认False)
    """
    print("\n" + "="*60)
    print("字符画输出")
    print("="*60 + "\n")

    for row in char_art:
        if use_color:
            # 带颜色的输出
            line = ""
            for char, color in row:
                r, g, b = color
                # ANSI 24位颜色
                line += f"\033[38;2;{r};{g};{b}m{char}\033[0m"
            print(line)
        else:
            # 普通输出
            print(''.join(row))

    print("\n" + "="*60)


def save_char_art(char_art: list[list[str]] | list[list[tuple[str, tuple[int, int, int]]]],
                  output_path: str,
                  use_color: bool = False) -> None:
    """
    将字符画保存到文件

    参数:
        char_art: 二维字符列表
        output_path: 输出文件路径
        use_color: 是否保存ANSI颜色代码 (默认False)
    """
    if use_color:
        # 保存带ANSI颜色的文本
        with open(output_path, 'w', encoding='utf-8') as f:
            for row in char_art:
                line = ""
                for char, color in row:
                    r, g, b = color
                    line += f"\033[38;2;{r};{g};{b}m{char}\033[0m"
                f.write(line + '\n')
    else:
        # 保存普通文本
        with open(output_path, 'w', encoding='utf-8') as f:
            for row in char_art:
                # 处理可能的元组格式
                if row and isinstance(row[0], tuple):
                    f.write(''.join(char for char, _ in row) + '\n')
                else:
                    f.write(''.join(row) + '\n')

    print(f"字符画已保存到: {output_path}")


if __name__ == "__main__":
    import argparse

    # 解析命令行参数
    parser = argparse.ArgumentParser(description="将图片转换为字符画")
    parser.add_argument("image_path", help="输入图片路径")
    parser.add_argument("-o", "--output", help="输出文件路径 (默认: output/<图片名>.txt)")
    parser.add_argument("-W", "--max-width", type=int, default=40, help="最大输出宽度 (默认40)")
    parser.add_argument("-H", "--max-height", type=int, default=40, help="最大输出高度 (默认40)")
    parser.add_argument("--no-aspect-ratio", action="store_true", help="禁用字符宽高比校正")
    parser.add_argument("--no-cache", action="store_true", help="禁用缓存优化")
    parser.add_argument("--no-numpy", action="store_true", help="禁用numpy加速")
    parser.add_argument("--no-color", action="store_true", help="禁用彩色字符画")

    args = parser.parse_args()

    # 加载字符灰度映射表
    print("正在加载字符灰度映射表...")
    char_gray_list = load_char_gray_map("char_gray_map.json")
    print(f"已加载 {len(char_gray_list)} 个字符的灰度值\n")

    # 转换图片
    char_art = convert_image_to_chars(
        args.image_path,
        char_gray_list,
        max_width=args.max_width,
        max_height=args.max_height,
        use_aspect_ratio_correction=not args.no_aspect_ratio,
        use_cache=not args.no_cache,
        use_numpy=not args.no_numpy,
        use_color=not args.no_color
    )

    # 打印字符画
    print_char_art(char_art, use_color=not args.no_color)

    # 保存到文件
    if args.output:
        output_path = args.output
    else:
        image_name = Path(args.image_path).stem
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"{image_name}.txt"

    save_char_art(char_art, str(output_path), use_color=not args.no_color)