"""
创建测试视频
"""

import cv2
import numpy as np
from pathlib import Path

TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)


def create_test_video(output_path: str = "temp/test_video.mp4",
                     width: int = 160,
                     height: int = 120,
                     fps: int = 10,
                     duration: int = 3):
    """
    创建简单的测试视频(渐变动画)

    参数:
        output_path: 输出路径
        width: 视频宽度
        height: 视频高度
        fps: 帧率
        duration: 时长(秒)
    """
    total_frames = fps * duration

    # 创建视频写入器
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    print(f"正在创建测试视频: {output_path}")
    print(f"  尺寸: {width}x{height}")
    print(f"  帧率: {fps} fps")
    print(f"  时长: {duration} 秒")
    print(f"  总帧数: {total_frames}")

    for i in range(total_frames):
        # 创建渐变帧
        frame = np.zeros((height, width, 3), dtype=np.uint8)

        # 水平渐变(随时间移动)
        for x in range(width):
            # 渐变位置随帧变化
            offset = (i * 5) % width
            pos = (x + offset) % width
            color = int((pos / width) * 255)
            frame[:, x] = [color, color, color]

        # 添加帧号
        cv2.putText(frame, f"Frame {i+1}/{total_frames}",
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        out.write(frame)

        if (i + 1) % 10 == 0:
            print(f"  进度: {i+1}/{total_frames} 帧")

    out.release()
    print(f"✓ 测试视频创建完成: {output_path}")
    return output_path


def create_color_test_video(output_path: str = "temp/test_color_video.mp4",
                           width: int = 120,
                           height: int = 90,
                           fps: int = 8,
                           duration: int = 2):
    """创建彩色测试视频"""
    total_frames = fps * duration

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    print(f"\n正在创建彩色测试视频: {output_path}")

    for i in range(total_frames):
        frame = np.zeros((height, width, 3), dtype=np.uint8)

        # 创建彩虹渐变效果
        for x in range(width):
            for y in range(height):
                # 颜色随位置和时间变化
                r = int(((x / width) * 255 + i * 10) % 255)
                g = int(((y / height) * 255 + i * 5) % 255)
                b = int((((x + y) / (width + height)) * 255 + i * 15) % 255)
                frame[y, x] = [b, g, r]  # OpenCV使用BGR

        out.write(frame)

    out.release()
    print(f"✓ 彩色测试视频创建完成: {output_path}")
    return output_path


if __name__ == "__main__":
    create_test_video()
    create_color_test_video()
