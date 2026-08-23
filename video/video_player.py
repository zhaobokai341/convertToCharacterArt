"""
视频播放器模块
支持流式和缓冲两种播放模式
"""

import time
from typing import Optional

from video.video_converter import VideoConverter
from utils.output import output_frame


class VideoPlayer:
    """视频播放器类"""

    def __init__(self, video_converter: VideoConverter):
        """
        初始化视频播放器

        参数:
            video_converter: 视频转换器实例
        """
        self.converter = video_converter
        self.is_playing = False
        self.is_paused = False

    def play(self, mode: Optional[str] = None):
        """
        播放视频

        参数:
            mode: 播放模式 ("streaming" 或 "buffered"), None使用配置中的值
        """
        play_mode = mode or self.converter.config.play_mode

        if play_mode == "streaming":
            self.play_streaming()
        elif play_mode == "buffered":
            self.play_buffered()
        else:
            raise ValueError(f"不支持的播放模式: {play_mode}")

    def play_streaming(self):
        """流式播放: 逐帧读取→转换→输出"""
        print("\n🎬 流式播放模式")
        print("="*60)

        self.is_playing = True
        self.is_paused = False
        frame_delay = 1.0 / self.converter.fps
        frame_skip = self.converter.frame_skip
        warning_shown = False
        max_frame_height = 0

        try:
            # 使用跳帧逻辑：每隔 frame_skip 帧处理一次
            for i in range(0, self.converter.total_frames, frame_skip):
                if not self.is_playing:
                    print("\n播放已停止")
                    break

                # 处理暂停
                while self.is_paused:
                    time.sleep(0.1)

                # 转换当前帧
                frame_art = self.converter.convert_frame(i)

                # 检查尺寸警告(仅第一帧)
                if not warning_shown:
                    if not self.converter.check_size_warning(frame_art):
                        print("\n播放已取消")
                        return
                    warning_shown = True
                    # 初始清屏
                    print('\033[2J', end='', flush=True)
                    # 记录最大帧高度
                    max_frame_height = len(frame_art)

                # 输出帧(覆盖模式)
                output_frame(frame_art, self.converter.config.use_color, max_frame_height)

                # 控制帧率（使用有效帧率）
                time.sleep(frame_delay)

        except KeyboardInterrupt:
            print("\n\n播放被用户中断")
        finally:
            print("\n播放结束")

    def play_buffered(self):
        """缓冲播放: 全部转换→逐帧输出"""
        print("\n🎬 缓冲播放模式")
        print("="*60)

        # 先转换所有帧
        print("\n正在预转换所有帧...")
        all_frames = self.converter.convert_all_frames()

        if not all_frames:
            print("没有可播放的帧")
            return

        # 检查尺寸警告
        if not self.converter.check_size_warning(all_frames[0]):
            print("\n播放已取消")
            return

        # 播放
        print(f"\n开始播放 (共 {len(all_frames)} 帧)")
        print("按 Ctrl+C 停止播放\n")

        self.is_playing = True
        self.is_paused = False
        frame_delay = 1.0 / self.converter.fps
        max_frame_height = len(all_frames[0])

        # 初始清屏
        print('\033[2J', end='', flush=True)

        try:
            for frame_art in all_frames:
                if not self.is_playing:
                    print("\n播放已停止")
                    break

                # 处理暂停
                while self.is_paused:
                    time.sleep(0.1)

                # 输出帧(覆盖模式)
                output_frame(frame_art, self.converter.config.use_color, max_frame_height)

                # 控制帧率
                time.sleep(frame_delay)

        except KeyboardInterrupt:
            print("\n\n播放被用户中断")
        finally:
            print("\n播放结束")

    def stop(self):
        """停止播放"""
        self.is_playing = False

    def toggle_pause(self):
        """切换暂停/继续"""
        self.is_paused = not self.is_paused
        if self.is_paused:
            print("\n⏸️  已暂停 (按 Enter 继续)")
        else:
            print("\n▶️  继续播放")