# 图片/视频转字符画工具

注：基本由TRAE AI开发，如有问题请提交issue

将图片或视频转换为字符画的Python工具。支持彩色字符画、Numpy加速、视频播放等功能。

## 功能特性

- ✅ **图片转字符画** - 支持JPG、PNG、BMP等常见格式
- ✅ **视频转字符画** - 支持MP4、AVI、MKV等常见格式
- ✅ **彩色字符画** - ANSI 24位真彩色输出
- ✅ **视频播放** - 流式/缓冲两种播放模式
- ✅ **视频帧保存** - 保存为单个字符画文件
- ✅ **Numpy加速** - 向量化批量处理像素转换
- ✅ **字符校正** - 自动校正字符宽高比(默认系数0.5)
- ✅ **缓存优化** - 预计算字符灰度值映射表
- ✅ **尺寸警告** - 大尺寸输出前提示确认
- ✅ **自定义尺寸** - 指定输出字符画宽高

## 环境要求

- Python 3.7+，支持最新Python版本
- 支持ANSI颜色的终端(Windows Terminal、iTerm2、GNOME Terminal等)

## 安装

### 1. 克隆项目

```bash
git clone https://github.com/zhaobokai341/convertToCharacterArt.git
cd convertToCharacterArt
```

### 2. 创建虚拟环境(推荐)

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# 或
.venv\Scripts\activate     # Windows
```

### 3. 安装依赖

```bash
pip install Pillow numpy opencv-python
```

**依赖说明:**
- `Pillow` - 图片读取和处理
- `numpy` - 向量化加速像素转换
- `opencv-python` - 视频帧读取

### 4. 验证安装

```bash
python main.py --help
```

## 快速开始

### 图片转换

```bash
# 基本用法(使用原始尺寸)
python main.py image.jpg

# 自定义输出尺寸
python main.py image.jpg -W 80 -H 60

# 指定输出文件
python main.py image.jpg -o output.txt

# 禁用彩色(输出黑白字符画)
python main.py image.jpg --no-color
```

### 视频转换

```bash
# 流式播放(逐帧读取→转换→输出)
python main.py video.mp4

# 缓冲播放(全部转换后播放)
python main.py video.mp4 --mode buffered

# 自定义帧率(默认使用视频原始帧率)
python main.py video.mp4 --fps 15

# 保存所有帧到文件夹
python main.py video.mp4 --save-frames

# 保存帧到指定目录
python main.py video.mp4 --save-frames -o my_frames/
```

## 命令行参数详解

### 通用参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `input_path` | - | 输入文件路径(图片或视频) | 必需 |
| `--output` | `-o` | 输出文件路径或目录 | 自动生成 |
| `--max-width` | `-W` | 最大输出字符宽度 | 原始尺寸 |
| `--max-height` | `-H` | 最大输出字符高度 | 原始尺寸 |

### 优化开关

| 参数 | 说明 | 默认状态 |
|------|------|----------|
| `--no-aspect-ratio` | 禁用字符宽高比校正 | ✅ 启用 |
| `--no-cache` | 禁用缓存优化 | ✅ 启用 |
| `--no-numpy` | 禁用numpy加速 | ✅ 启用 |
| `--no-color` | 禁用彩色字符画 | ✅ 启用 |

### 视频专用参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--fps` | 视频播放帧率 | 视频原始帧率 |
| `--mode` | 播放模式: `streaming`(流式) 或 `buffered`(缓冲) | `streaming` |
| `--save-frames` | 保存视频所有帧到文件 | 关闭 |

## 使用示例

### 示例1: 转换图片并保存

```bash
python main.py photo.jpg -W 100 -H 80 -o photo_art.txt
```

### 示例2: 播放视频(自定义帧率)

```bash
python main.py animation.mp4 --fps 20 --mode buffered
```

### 示例3: 保存视频帧并禁用优化

```bash
python main.py video.mp4 --save-frames -o frames/ --no-color --no-numpy
```

### 示例4: 大尺寸图片转换

```bash
# 会触发尺寸警告,按Enter确认后输出
python main.py large_photo.jpg -W 200 -H 150
```

## 播放模式说明

### 流式模式 (streaming)

- **工作原理**: 逐帧读取→转换→输出→下一帧
- **优点**: 内存占用低,适合长视频
- **缺点**: 播放速度受转换速度影响
- **适用场景**: 长视频、内存受限环境

### 缓冲模式 (buffered)

- **工作原理**: 转换所有帧→缓存→逐帧输出
- **优点**: 播放流畅,帧率稳定
- **缺点**: 内存占用高,需要预转换时间
- **适用场景**: 短视频、追求流畅播放体验

## 输出效果

### 终端播放

视频播放时使用ANSI转义码实现覆盖输出,在终端中产生动画效果:

```
\033[H  # 移动光标到左上角
[输出新一帧内容]
\033[K  # 清除行尾残留
```

### 文件保存

- **图片**: 保存为单个`.txt`文件
- **视频帧**: 保存为`frame_00000.txt`, `frame_00001.txt`等文件

## 项目结构

```
convertToCharacterArt/
├── core/                    # 核心模块
│   ├── config.py           # 配置管理(ConverterConfig)
│   └── char_gray_map.py    # 字符灰度映射表管理
├── image/                   # 图片处理
│   └── image_converter.py  # 图片转换器(ImageConverter)
├── video/                   # 视频处理
│   ├── video_converter.py  # 视频转换器(VideoConverter)
│   └── video_player.py     # 视频播放器(VideoPlayer)
├── utils/                   # 工具模块
│   ├── output.py           # 输出控制(清屏、覆盖输出)
│   └── size_warning.py     # 尺寸警告检查
├── main.py                  # 主入口(命令行解析)
├── char_gray_calculator.py  # 字符灰度计算工具
├── char_gray_map.json       # 预计算字符灰度映射表
├── create_test_video.py     # 测试视频生成器
├── test_new_features.py     # 图片功能测试
└── test_video.py            # 视频功能测试
```

## 技术原理

### 字符灰度映射

1. 将每个字符渲染为图像
2. 计算图像平均灰度值
3. 按灰度值排序建立映射表
4. 使用二分查找快速匹配像素

### 性能优化

- **Numpy向量化**: 批量处理像素转换,消除Python循环
- **缓存优化**: 预计算字符灰度值数组,避免重复计算
- **一次性输出**: 构建完整帧字符串后单次`sys.stdout.write()`输出
- **数组替代getpixel**: 使用`np.array(img)`替代慢速的PIL `getpixel()`调用

### 字符宽高比校正

终端字符通常高度大于宽度(约2:1),默认使用0.5系数校正:

```python
校正后高度 = 原始高度 × 0.5
```

## 注意事项

- ⚠️ 大尺寸输出时会触发警告,需按Enter确认
- ⚠️ 视频播放时按`Ctrl+C`可停止
- ⚠️ 彩色字符画需要终端支持ANSI 256色/真彩色
- ⚠️ 管道输出(`|`)会过滤ANSI转义码,无法看到动画效果
- ⚠️ 建议在支持ANSI的终端中直接运行以查看最佳效果

## 常见问题

### Q: 为什么看不到彩色输出?

A: 确保你的终端支持ANSI颜色。Windows用户建议使用Windows Terminal或PowerShell 7+。

### Q: 视频播放不流畅?

A: 尝试使用`--mode buffered`模式,或降低输出尺寸(`-W`和`-H`)。

### Q: 如何加快转换速度?

A: 
1. 确保numpy已安装(默认启用)
2. 降低输出尺寸
3. 禁用彩色(`--no-color`)

### Q: 支持哪些图片/视频格式?

A: 
- **图片**: JPG、PNG、BMP、GIF、TIFF等(Pillow支持的格式)
- **视频**: MP4、AVI、MKV、MOV等(OpenCV支持的格式)

## 许可证

MIT License