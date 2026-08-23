"""
图片/视频转字符画主程序
"""

import argparse
from pathlib import Path

from core.config import ConverterConfig
from image.image_converter import ImageConverter
from video.video_converter import VideoConverter
from video.video_player import VideoPlayer
from utils.output import output_frame


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="将图片或视频转换为字符画")
    parser.add_argument("input_path", help="输入文件或视频路径")
    parser.add_argument("-o", "--output", help="输出文件路径 (图片模式) 或目录 (视频模式)")
    parser.add_argument("-W", "--max-width", type=int, default=None, help="最大输出宽度 (默认: 使用原始尺寸)")
    parser.add_argument("-H", "--max-height", type=int, default=None, help="最大输出高度 (默认: 使用原始尺寸)")
    parser.add_argument("--no-aspect-ratio", action="store_true", help="禁用字符宽高比校正")
    parser.add_argument("--no-cache", action="store_true", help="禁用缓存优化")
    parser.add_argument("--no-numpy", action="store_true", help="禁用numpy加速")
    parser.add_argument("--no-color", action="store_true", help="禁用彩色字符画")

    # 视频专用参数
    parser.add_argument("--fps", type=float, default=None, help="视频播放帧率 (默认: 使用视频原始帧率)")
    parser.add_argument("--mode", choices=["streaming", "buffered"], default="streaming",
                       help="视频播放模式: streaming=流式, buffered=缓冲 (默认: streaming)")
    parser.add_argument("--save-frames", action="store_true", help="保存视频所有帧到文件夹")

    args = parser.parse_args()

    # 创建配置
    config = ConverterConfig(
        max_width=args.max_width,
        max_height=args.max_height,
        use_aspect_ratio_correction=not args.no_aspect_ratio,
        use_cache=not args.no_cache,
        use_numpy=not args.no_numpy,
        use_color=not args.no_color,
        fps=args.fps,
        play_mode=args.mode
    )

    # 判断输入类型
    input_path = Path(args.input_path)
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm'}

    if input_path.suffix.lower() in video_extensions:
        # 视频模式
        print(f"📹 检测到视频文件: {input_path}")
        handle_video(args.input_path, config, args.output, args.save_frames)
    else:
        # 图片模式
        print(f"🖼️  检测到图片文件: {input_path}")
        handle_image(args.input_path, config, args.output)


def handle_image(image_path: str, config: ConverterConfig, output_path: str = None):
    """处理图片转换"""
    # 创建转换器
    converter = ImageConverter(image_path, config)

    # 转换
    char_art = converter.convert()

    # 检查尺寸警告
    if not converter.check_size_warning():
        print("\n操作已取消")
        return

    # 输出
    output_frame(char_art, config.use_color)

    # 保存
    if output_path:
        converter.save(output_path)
    else:
        image_name = Path(image_path).stem
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        output_file = output_dir / f"{image_name}.txt"
        converter.save(str(output_file))


def handle_video(video_path: str, config: ConverterConfig, output_path: str = None, save_frames: bool = False):
    """处理视频转换"""
    # 创建转换器
    converter = VideoConverter(video_path, config)

    try:
        # 保存帧模式
        if save_frames:
            if output_path:
                converter.save_frames(output_path)
            else:
                video_name = Path(video_path).stem
                converter.save_frames(f"output_frames/{video_name}")
            return

        # 播放模式
        player = VideoPlayer(converter)
        player.play(config.play_mode)

    finally:
        converter.release()


if __name__ == "__main__":
    main()
