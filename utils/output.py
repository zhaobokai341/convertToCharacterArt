"""
输出控制模块
处理终端输出、光标移动等功能
"""

import sys
from typing import Optional


def move_cursor_to_home():
    """移动光标到屏幕左上角(不清屏)"""
    # \033[H 移动光标到左上角,类似C代码的SetConsoleCursorPosition
    sys.stdout.write('\033[H')
    sys.stdout.flush()


def output_frame(char_art: list, use_color: bool = False, frame_height: Optional[int] = None):
    """
    输出单帧字符画(使用光标覆盖输出实现流畅动画)

    参数:
        char_art: 二维字符列表
        use_color: 是否使用ANSI颜色
        frame_height: 帧高度(用于清除旧帧残留)
    """
    if not char_art:
        return

    # 构建完整输出字符串(减少系统调用)
    output_parts = ['\033[H']  # 移动光标到左上角

    for row in char_art:
        if use_color and row and isinstance(row[0], tuple):
            # 带颜色输出
            line = ""
            for char, color in row:
                r, g, b = color
                line += f"\033[38;2;{r};{g};{b}m{char}\033[0m"
            output_parts.append(line + '\n')
        else:
            # 普通输出
            if row and isinstance(row[0], tuple):
                output_parts.append(''.join(char for char, _ in row) + '\n')
            else:
                output_parts.append(''.join(row) + '\n')

    # 如果新帧比旧帧短,清除剩余行
    if frame_height and len(char_art) < frame_height:
        clear_lines = '\033[K\n' * (frame_height - len(char_art))
        output_parts.append(clear_lines)

    # 一次性输出整个字符串
    sys.stdout.write(''.join(output_parts))
    sys.stdout.flush()


def save_char_art(char_art: list, output_path: str, use_color: bool = False) -> None:
    """
    将字符画保存到文件

    参数:
        char_art: 二维字符列表
        output_path: 输出文件路径
        use_color: 是否保存ANSI颜色代码
    """
    if use_color:
        with open(output_path, 'w', encoding='utf-8') as f:
            for row in char_art:
                line = ""
                for char, color in row:
                    r, g, b = color
                    line += f"\033[38;2;{r};{g};{b}m{char}\033[0m"
                f.write(line + '\n')
    else:
        with open(output_path, 'w', encoding='utf-8') as f:
            for row in char_art:
                if row and isinstance(row[0], tuple):
                    f.write(''.join(char for char, _ in row) + '\n')
                else:
                    f.write(''.join(row) + '\n')