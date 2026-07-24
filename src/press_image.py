from PIL import Image
import os

# 配置参数
"游戏素材/原图片.png"  # 你的图片路径
input_path = 'src\images\new_alien1.png'
"游戏素材/压缩后图片.png"  # 保存路径
output_path = 'src\images\new_alien.png'
target_w, target_h = 30, 37  # 目标宽高，按游戏需求改

# 打开并压缩图片
img = Image.open(input_path)
img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)  # 高清压缩算法
img.save(output_path, quality=5)  # quality=0-95，数字越小压缩率越高
print("压缩完成！")