"""
字符灰度值计算模块
用于测量各个字符的平均灰度值,建立有序的字符-灰度值映射表
"""

from PIL import Image, ImageDraw, ImageFont
import json


def get_all_characters() -> str:
    """
    获取所有需要测量的字符集合
    包括: 数字、大小写字母、常见标点符号和特殊字符
    """
    # 数字
    numbers = "0123456789"
    # 大写字母
    uppercase = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    # 小写字母
    lowercase = "abcdefghijklmnopqrstuvwxyz"
    # 标点符号和特殊字符
    punctuation = "!@#$%^&*()_+-=[]{}|;':\",.<>/?\\~`"
    # 空格
    space = " "

    return numbers + uppercase + lowercase + punctuation + space


def calculate_char_gray_value(char: str, font_size: int = 16) -> int:
    """
    计算单个字符的平均灰度值

    参数:
        char: 要测量的字符
        font_size: 字体大小

    返回:
        字符的平均灰度值 (0-255)
    """
    # 创建白色背景图像 (L模式 = 灰度图)
    img = Image.new('L', (font_size * 2, font_size * 2), 255)
    draw = ImageDraw.Draw(img)

    # 加载默认字体（跨平台兼容）
    font = _load_font(font_size)

    # 绘制字符
    draw.text((0, 0), char, fill=0, font=font)

    # 获取字符的边界框
    text_bbox = draw.textbbox((0, 0), char, font=font)
    left, top, right, bottom = text_bbox

    # 裁剪出只包含字符的区域 (加一点边距避免裁剪太紧)
    padding = 1
    cropped_img = img.crop((
        max(0, left - padding),
        max(0, top - padding),
        min(img.width, right + padding),
        min(img.height, bottom + padding)
    ))

    # 计算字符区域的平均灰度值
    pixels = list(cropped_img.getdata())
    avg_gray = sum(pixels) / len(pixels)

    return int(avg_gray)


def _load_font(font_size: int):
    """
    跨平台加载字体

    参数:
        font_size: 字体大小

    返回:
        ImageFont对象
    """
    # 尝试不同平台的常见字体路径
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
        "/usr/share/fonts/TTF/DejaVuSans.ttf",  # Arch Linux
        "C:/Windows/Fonts/arial.ttf",  # Windows
        "/System/Library/Fonts/Helvetica.ttc",  # macOS
        "/Library/Fonts/Arial.ttf",  # macOS
    ]

    for font_path in font_paths:
        try:
            return ImageFont.truetype(font_path, font_size)
        except (IOError, OSError):
            continue

    # 如果所有字体都失败，使用默认字体
    return ImageFont.load_default()


def build_char_gray_map(font_size: int = 16) -> list[tuple[str, int]]:
    """
    构建字符-灰度值映射表,并按灰度值排序

    参数:
        font_size: 字体大小

    返回:
        按灰度值排序的列表 [(字符, 灰度值), ...]
        灰度值从小到大 (从暗到亮)
    """
    characters = get_all_characters()
    char_gray_list = []

    print(f"开始测量 {len(characters)} 个字符的灰度值...")

    for i, char in enumerate(characters):
        gray_value = calculate_char_gray_value(char, font_size)
        char_gray_list.append((char, gray_value))

        # 显示进度
        if (i + 1) % 10 == 0 or i == len(characters) - 1:
            print(f"进度: {i + 1}/{len(characters)}")

    # 按灰度值排序 (从小到大)
    char_gray_list.sort(key=lambda x: x[1])

    return char_gray_list


def save_char_gray_map(char_gray_list: list[tuple[str, int]], filepath: str) -> None:
    """
    保存字符灰度映射表到JSON文件

    参数:
        char_gray_list: 字符灰度列表
        filepath: 保存路径
    """
    data = {
        "font_size": 16,
        "char_gray_map": char_gray_list
    }

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n字符灰度映射表已保存到: {filepath}")


def load_char_gray_map(filepath: str) -> list[tuple[str, int]]:
    """
    从JSON文件加载字符灰度映射表

    参数:
        filepath: 文件路径

    返回:
        字符灰度列表
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return data["char_gray_map"]


def print_char_gray_report(char_gray_list: list[tuple[str, int]]) -> None:
    """
    打印字符灰度值报告

    参数:
        char_gray_list: 字符灰度列表
    """
    print("\n" + "="*60)
    print("字符灰度值报告 (按灰度值从暗到亮排序)")
    print("="*60)

    # 分组显示
    print("\n【最暗的字符 (灰度值 0-100)】")
    dark_chars = [(c, g) for c, g in char_gray_list if g <= 100]
    for char, gray in dark_chars:
        print(f"  '{char}' (可打印: {char if char.strip() else '空格'}): {gray}")

    print("\n【中等偏暗的字符 (灰度值 101-150)】")
    medium_dark = [(c, g) for c, g in char_gray_list if 100 < g <= 150]
    for char, gray in medium_dark:
        print(f"  '{char}': {gray}")

    print("\n【中等亮度的字符 (灰度值 151-200)】")
    medium_light = [(c, g) for c, g in char_gray_list if 150 < g <= 200]
    for char, gray in medium_light:
        print(f"  '{char}': {gray}")

    print("\n【最亮的字符 (灰度值 201-255)】")
    light_chars = [(c, g) for c, g in char_gray_list if g > 200]
    for char, gray in light_chars:
        print(f"  '{char}' (可打印: {char if char.strip() else '空格'}): {gray}")

    print("\n" + "="*60)
    print(f"总计测量字符数: {len(char_gray_list)}")
    print(f"灰度值范围: {char_gray_list[0][1]} - {char_gray_list[-1][1]}")
    print("="*60)


if __name__ == "__main__":
    # 执行字符灰度值测量
    char_gray_list = build_char_gray_map(font_size=16)

    # 打印报告
    print_char_gray_report(char_gray_list)

    # 保存到文件
    save_char_gray_map(char_gray_list, "char_gray_map.json")

    # 输出前10个和后10个字符作为示例
    print("\n【灰度值最小的10个字符 (最暗)】")
    for char, gray in char_gray_list[:10]:
        display = char if char.strip() else "空格"
        print(f"  '{display}': {gray}")

    print("\n【灰度值最大的10个字符 (最亮)】")
    for char, gray in char_gray_list[-10:]:
        display = char if char.strip() else "空格"
        print(f"  '{display}': {gray}")