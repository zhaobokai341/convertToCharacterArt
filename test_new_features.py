"""
测试脚本: 测试图片和视频转换功能
"""

from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

from core.config import ConverterConfig
from image.image_converter import ImageConverter
from utils.output import output_frame


TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)


def create_test_image(filename: str, width: int = 200, height: int = 150) -> str:
    """创建灰度渐变测试图片"""
    output_path = TEMP_DIR / filename
    img = Image.new('L', (width, height))
    draw = ImageDraw.Draw(img)

    for x in range(width):
        for y in range(height):
            gray_value = int((x / width) * 255)
            draw.point((x, y), fill=gray_value)

    img.save(output_path)
    print(f"测试图片已创建: {output_path}")
    return str(output_path)


def create_color_image(filename: str, width: int = 100, height: int = 80) -> str:
    """创建彩色渐变测试图片"""
    output_path = TEMP_DIR / filename
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)

    for x in range(width):
        for y in range(height):
            r = int((x / width) * 255)
            g = int((y / height) * 255)
            b = int(((x + y) / (width + height)) * 255)
            draw.point((x, y), fill=(r, g, b))

    img.save(output_path)
    print(f"彩色测试图片已创建: {output_path}")
    return str(output_path)


def test_image_default_size():
    """测试1: 图片使用原始尺寸(不限制40x40)"""
    print("\n" + "="*60)
    print("测试1: 图片使用原始尺寸")
    print("="*60 + "\n")

    image_path = create_test_image("test_default_size.png", width=80, height=60)

    # 不指定max_width和max_height
    config = ConverterConfig(use_color=False)
    converter = ImageConverter(image_path, config)
    char_art = converter.convert()

    print(f"\n输出尺寸: {len(char_art[0])}x{len(char_art)}")
    assert len(char_art[0]) == 80, f"宽度应该是80,实际是{len(char_art[0])}"
    assert len(char_art) == 60, f"高度应该是60,实际是{len(char_art)}"
    print("✓ 原始尺寸测试通过")


def test_image_custom_size():
    """测试2: 图片使用自定义尺寸"""
    print("\n" + "="*60)
    print("测试2: 图片使用自定义尺寸")
    print("="*60 + "\n")

    image_path = create_test_image("test_custom_size.png", width=200, height=150)

    config = ConverterConfig(max_width=40, max_height=40, use_color=False)
    converter = ImageConverter(image_path, config)
    char_art = converter.convert()

    print(f"\n输出尺寸: {len(char_art[0])}x{len(char_art)}")
    assert len(char_art[0]) <= 40, f"宽度不应该超过40"
    assert len(char_art) <= 40, f"高度不应该超过40"
    print("✓ 自定义尺寸测试通过")


def test_image_color():
    """测试3: 彩色图片转换"""
    print("\n" + "="*60)
    print("测试3: 彩色图片转换")
    print("="*60 + "\n")

    image_path = create_color_image("test_color.png", width=50, height=40)

    config = ConverterConfig(use_color=True)
    converter = ImageConverter(image_path, config)
    char_art = converter.convert()

    # 验证返回格式
    assert isinstance(char_art[0][0], tuple), "彩色模式应该返回元组格式"
    char, color = char_art[0][0]
    assert isinstance(char, str), "第一个元素应该是字符"
    assert isinstance(color, tuple) and len(color) == 3, "第二个元素应该是RGB元组"

    print(f"✓ 彩色转换测试通过")
    print(f"  示例: 字符='{char}', 颜色={color}")


def test_size_warning():
    """测试4: 尺寸警告"""
    print("\n" + "="*60)
    print("测试4: 尺寸警告检查")
    print("="*60 + "\n")

    from utils.size_warning import check_size_warning

    # 创建大尺寸字符画
    large_art = [['w' for _ in range(120)] for _ in range(80)]

    print(f"测试尺寸: 120x80 = {120*80} 字符")
    print("应该触发警告...")

    # 这里不实际测试用户交互,只检查函数能正常运行
    result = check_size_warning(large_art, threshold_width=100, threshold_area=250000)
    print(f"✓ 尺寸警告检查函数正常运行")


def main():
    print("="*60)
    print("图片/视频转换器 - 功能测试")
    print("="*60)
    print(f"测试文件将保存在: {TEMP_DIR.absolute()}\n")

    # 运行测试
    test_image_default_size()
    test_image_custom_size()
    test_image_color()
    test_size_warning()

    print("\n" + "="*60)
    print("所有测试完成!")
    print("="*60)


if __name__ == "__main__":
    main()
