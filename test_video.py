"""
测试视频转换和播放功能
"""

from pathlib import Path
from core.config import ConverterConfig
from video.video_converter import VideoConverter
from video.video_player import VideoPlayer


TEMP_DIR = Path("temp")


def test_video_info():
    """测试1: 获取视频信息"""
    print("\n" + "="*60)
    print("测试1: 获取视频信息")
    print("="*60 + "\n")

    video_path = str(TEMP_DIR / "test_video.mp4")
    config = ConverterConfig(use_color=False)
    converter = VideoConverter(video_path, config)

    info = converter.get_video_info()
    print(f"\n视频信息:")
    for key, value in info.items():
        print(f"  {key}: {value}")

    assert info['total_frames'] == 30, f"总帧数应该是30,实际是{info['total_frames']}"
    assert info['fps'] == 10.0, f"帧率应该是10,实际是{info['fps']}"
    print("\n✓ 视频信息测试通过")

    converter.release()


def test_convert_single_frame():
    """测试2: 转换单帧"""
    print("\n" + "="*60)
    print("测试2: 转换单帧")
    print("="*60 + "\n")

    video_path = str(TEMP_DIR / "test_video.mp4")
    config = ConverterConfig(max_width=40, max_height=30, use_color=False)
    converter = VideoConverter(video_path, config)

    # 转换第0帧
    frame_art = converter.convert_frame(0)

    print(f"第0帧转换完成: {len(frame_art[0])}x{len(frame_art)}")
    assert len(frame_art) > 0, "字符画不应该为空"
    assert len(frame_art[0]) <= 40, f"宽度不应该超过40"
    print("✓ 单帧转换测试通过")

    converter.release()


def test_convert_all_frames():
    """测试3: 转换所有帧(缓冲模式)"""
    print("\n" + "="*60)
    print("测试3: 转换所有帧(缓冲模式)")
    print("="*60 + "\n")

    video_path = str(TEMP_DIR / "test_video.mp4")
    config = ConverterConfig(max_width=30, max_height=20, use_color=False)
    converter = VideoConverter(video_path, config)

    all_frames = converter.convert_all_frames()

    print(f"\n转换完成: {len(all_frames)} 帧")
    assert len(all_frames) == 30, f"应该有30帧,实际有{len(all_frames)}"
    print("✓ 所有帧转换测试通过")

    converter.release()


def test_save_frames():
    """测试4: 保存所有帧到文件夹"""
    print("\n" + "="*60)
    print("测试4: 保存所有帧到文件夹")
    print("="*60 + "\n")

    video_path = str(TEMP_DIR / "test_video.mp4")
    config = ConverterConfig(max_width=30, max_height=20, use_color=False)
    converter = VideoConverter(video_path, config)

    output_dir = str(TEMP_DIR / "test_frames")
    converter.save_frames(output_dir)

    # 验证文件数量
    frame_files = list(Path(output_dir).glob("frame_*.txt"))
    print(f"\n保存的帧文件数量: {len(frame_files)}")
    assert len(frame_files) == 30, f"应该有30个帧文件,实际有{len(frame_files)}"
    print("✓ 保存帧测试通过")

    converter.release()


def test_color_video():
    """测试5: 彩色视频转换"""
    print("\n" + "="*60)
    print("测试5: 彩色视频转换")
    print("="*60 + "\n")

    video_path = str(TEMP_DIR / "test_color_video.mp4")
    config = ConverterConfig(max_width=25, max_height=15, use_color=True)
    converter = VideoConverter(video_path, config)

    # 转换第0帧
    frame_art = converter.convert_frame(0)

    # 验证格式
    assert isinstance(frame_art[0][0], tuple), "彩色模式应该返回元组"
    char, color = frame_art[0][0]
    assert isinstance(char, str), "第一个元素应该是字符"
    assert isinstance(color, tuple) and len(color) == 3, "第二个元素应该是RGB元组"

    print(f"✓ 彩色视频转换测试通过")
    print(f"  示例: 字符='{char}', 颜色={color}")

    converter.release()


def test_custom_fps():
    """测试6: 自定义帧率"""
    print("\n" + "="*60)
    print("测试6: 自定义帧率")
    print("="*60 + "\n")

    video_path = str(TEMP_DIR / "test_video.mp4")

    # 使用自定义帧率
    config = ConverterConfig(fps=5.0, use_color=False)
    converter = VideoConverter(video_path, config)

    info = converter.get_video_info()
    print(f"原始帧率: {info['original_fps']}")
    print(f"使用帧率: {info['fps']}")

    assert info['fps'] == 5.0, f"使用帧率应该是5.0,实际是{info['fps']}"
    print("✓ 自定义帧率测试通过")

    converter.release()


def main():
    print("="*60)
    print("视频转换器 - 功能测试")
    print("="*60)
    print(f"测试视频位于: {TEMP_DIR.absolute()}\n")

    # 运行测试
    test_video_info()
    test_convert_single_frame()
    test_convert_all_frames()
    test_save_frames()
    test_color_video()
    test_custom_fps()

    print("\n" + "="*60)
    print("所有视频测试完成!")
    print("="*60)


if __name__ == "__main__":
    main()
