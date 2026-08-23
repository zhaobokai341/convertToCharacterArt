from PIL import Image, ImageDraw, ImageFont

# 创建一个白色背景的图片
width, height = 400, 200
image = Image.new('RGB', (width, height), 'white')
draw = ImageDraw.Draw(image)

# 设置字体和大小
try:
    font = ImageFont.truetype("arial.ttf", 60)
except:
    font = ImageFont.load_default()

# 计算文本位置使其居中
text = "114514"
# 使用textbbox获取文本边界框
bbox = draw.textbbox((0, 0), text, font=font)
text_width = bbox[2] - bbox[0]
text_height = bbox[3] - bbox[1]
position = ((width - text_width) / 2, (height - text_height) / 2)

# 在图片上绘制文本
draw.text(position, text, fill='black', font=font)

# 保存图片
image.save('output.png')
