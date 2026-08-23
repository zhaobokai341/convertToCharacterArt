"""
尺寸警告检查模块
"""

import shutil


def check_size_warning(
        char_art: list,
        threshold_width: int = 100,
        threshold_area: int = 250000
) -> bool:
    """
    检查字符画尺寸是否过大,如果过大则提示用户确认

    参数:
        char_art: 二维字符列表
        threshold_width: 宽度阈值(终端一行字符数)
        threshold_area: 面积阈值(总字符数)

    返回:
        True: 用户确认继续
        False: 用户取消
    """
    if not char_art:
        return True

    height = len(char_art)
    width = len(char_art[0]) if height > 0 and char_art[0] else 0
    area = width * height

    # 获取终端宽度
    terminal_width = shutil.get_terminal_size().columns

    # 检查是否需要警告
    if width > threshold_width or width > terminal_width or area > threshold_area:
        print("\n⚠️  警告: 字符画尺寸过大")
        print(f"   尺寸: {width} x {height}")
        print(f"   总面积: {area} 字符")
        print(f"   终端宽度: {terminal_width} 字符")
        print()
        response = input("按 Enter 继续, 或输入 'q' 退出: ")
        return response.lower() != 'q'

    return True