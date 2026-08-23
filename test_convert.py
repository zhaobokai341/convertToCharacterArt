"""
测试脚本: 测试所有优化功能
"""

from pathlib import Path
from PIL import Image, ImageDraw
from image_to_chars import (
    load_char_gray_map,
    convert_image_to_chars,
    print_char_art,
    save_char_art,
    calculate_resize_dimensions,
    CharGrayMapCache
)

# 测试图片存放目录
TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)


def create_gradient_image(filename: str, width: int = 200, height: int = 150) -> str:
    """创建灰度渐变测试图片"""
    output_path = TEMP_DIR / filename
    img = Image.new('L', (width, height))
    draw = ImageDraw.Draw(img)

    for x in range(width):
        for y in range(height):
            gray_value = int((x / width) * 255)
            draw.point((x, y), fill=gray_value)

    img.save(output_path)
    print(f"灰度渐变图片已创建: {output_path}")
    return str(output_path)


def create_color_image(filename: str, width: int = 100, height: int = 80) -> str:
    """创建彩色渐变测试图片"""
    output_path = TEMP_DIR / filename
    img = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(img)

    for x in range(width):
        for y in range(height):
            # 创建彩虹渐变效果
            r = int((x / width) * 255)
            g = int((y / height) * 255)
            b = int(((x + y) / (width + height)) * 255)
            draw.point((x, y), fill=(r, g, b))

    img.save(output_path)
    print(f"彩色渐变图片已创建: {output_path}")
    return str(output_path)


def test_aspect_ratio_correction():
    """测试1: 字符宽高比校正"""
    print("\n" + "="*60)
    print("测试1: 字符宽高比校正")
    print("="*60 + "\n")

    # 使用长方形图片测试
    # 校正系数0.5: 字符高>宽,有效max_height=40*0.5=20,所以高度限制更严格
    w1, h1 = calculate_resize_dimensions(200, 100, 40, 40, 0.5)
    print(f"校正系数0.5: 200x100 -> {w1}x{h1}")

    # 校正系数1.0: 无校正
    w2, h2 = calculate_resize_dimensions(200, 100, 40, 40, 1.0)
    print(f"校正系数1.0: 200x100 -> {w2}x{h2}")

    # 验证校正效果: 使用校正时高度应该更大(因为有效max_height变小了)
    assert h1 != h2, f"校正系数应该产生不同的行数: {h1} vs {h2}"
    print(f"✓ 宽高比校正测试通过: 校正后行数{h1}, 无校正行数{h2}")


def test_cache_optimization():
    """测试2: 缓存优化"""
    print("\n" + "="*60)
    print("测试2: 缓存优化")
    print("="*60 + "\n")

    cache = CharGrayMapCache()
    cache.load("char_gray_map.json")

    assert cache.is_loaded, "缓存应该已加载"
    assert cache.size == 95, f"应该有95个字符,实际有{cache.size}"
    assert len(cache.chars) == cache.size, "字符数量应该匹配"
    assert len(cache.gray_values) == cache.size, "灰度值数量应该匹配"

    print(f"✓ 缓存加载成功: {cache.size} 个字符")
    print(f"✓ 灰度值范围: {cache.gray_values[0]} - {cache.gray_values[-1]}")


def test_numpy_acceleration():
    """测试3: numpy加速转换"""
    print("\n" + "="*60)
    print("测试3: numpy加速转换")
    print("="*60 + "\n")

    image_path = create_gradient_image("test_numpy.png", width=100, height=80)
    char_gray_list = load_char_gray_map("char_gray_map.json")

    # 使用numpy
    import time
    start = time.time()
    char_art_numpy = convert_image_to_chars(
        image_path, char_gray_list, max_width=40, max_height=40,
        use_numpy=True, use_cache=True, use_aspect_ratio_correction=False, use_color=False
    )
    time_numpy = time.time() - start

    print(f"✓ numpy转换完成: {len(char_art_numpy[0])}x{len(char_art_numpy)}")
    print(f"✓ 耗时: {time_numpy:.4f}秒")


def test_color_conversion():
    """测试4: 彩色字符画转换"""
    print("\n" + "="*60)
    print("测试4: 彩色字符画转换")
    print("="*60 + "\n")

    image_path = create_color_image("test_color.png", width=80, height=60)
    char_gray_list = load_char_gray_map("char_gray_map.json")

    # 使用彩色模式
    char_art_color = convert_image_to_chars(
        image_path, char_gray_list, max_width=30, max_height=20,
        use_numpy=True, use_cache=True, use_aspect_ratio_correction=True, use_color=True
    )

    # 验证返回格式
    assert isinstance(char_art_color[0][0], tuple), "彩色模式应该返回元组格式"
    assert len(char_art_color[0][0]) == 2, "元组应该包含字符和颜色"

    char, color = char_art_color[0][0]
    assert isinstance(char, str), "第一个元素应该是字符"
    assert isinstance(color, tuple) and len(color) == 3, "第二个元素应该是RGB元组"

    print(f"✓ 彩色转换完成: {len(char_art_color[0])}x{len(char_art_color)}")
    print(f"✓ 示例字符: '{char}', 颜色: {color}")

    # 保存彩色输出
    save_char_art(char_art_color, str(TEMP_DIR / "test_color_output.txt"), use_color=True)


def test_all_features_combined():
    """测试5: 所有功能组合测试"""
    print("\n" + "="*60)
    print("测试5: 所有功能组合测试")
    print("="*60 + "\n")

    image_path = create_color_image("test_combined.png", width=150, height=100)
    char_gray_list = load_char_gray_map("char_gray_map.json")

    # 测试不同配置组合
    configs = [
        {"use_aspect_ratio_correction": True, "use_cache": True, "use_numpy": True, "use_color": False, "name": "黑白+校正+缓存+numpy"},
        {"use_aspect_ratio_correction": False, "use_cache": True, "use_numpy": True, "use_color": False, "name": "黑白+无校正+缓存+numpy"},
        {"use_aspect_ratio_correction": True, "use_cache": True, "use_numpy": True, "use_color": True, "name": "彩色+校正+缓存+numpy"},
        {"use_aspect_ratio_correction": False, "use_cache": False, "use_numpy": False, "use_color": False, "name": "黑白+无优化(基准)"},
    ]

    for config in configs:
        name = config["name"]
        print(f"\n测试配置: {name}")

        # 复制配置并移除name字段
        convert_config = {k: v for k, v in config.items() if k != "name"}

        char_art = convert_image_to_chars(
            image_path, char_gray_list, max_width=30, max_height=20,
            **convert_config
        )

        print(f"  ✓ 输出尺寸: {len(char_art[0])}x{len(char_art)}")

        # 保存结果
        safe_name = name.replace("+", "_").replace("(", "").replace(")", "")
        save_char_art(char_art, str(TEMP_DIR / f"test_{safe_name}.txt"), use_color=convert_config.get("use_color", False))


def main():
    print("="*60)
    print("图片转字符画 - 优化功能测试")
    print("="*60)
    print(f"测试文件将保存在: {TEMP_DIR.absolute()}\n")

    # 运行所有测试
    test_aspect_ratio_correction()
    test_cache_optimization()
    test_numpy_acceleration()
    test_color_conversion()
    test_all_features_combined()

    print("\n" + "="*60)
    print("所有测试完成!")
    print(f"测试文件保存在: {TEMP_DIR.absolute()}")
    print("="*60)


if __name__ == "__main__":
    main()
