"""为 file:// 页面生成普通、3440 宽屏和 5120 共用图的 JPEG q90。

Windows 虚拟域名通过 `?wide=1` 直接加载 3440×1440 宽图；其他 http(s) 页面继续加载普通底图。
file:// 页面需要把两套像素都内嵌成 data URL，WebGL 才能读取。

输出 JSON 到 stdout，由 `scripts/embed.mjs` 写进 `assets/pond-bed.js`。
"""
import base64
import json
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SOURCE_SIZE = (3840, 2160)
WIDE_SIZE = (3440, 1440)
SHARED_SIZE = (5120, 1440)
QUALITY = 90
IMAGES = {
    "spring": ("pond-runtime.png", "pond-spring-wide-runtime.png", "pond-spring-shared-runtime.png"),
    "summer": ("pond-summer-runtime.png", "pond-summer-wide-runtime.png", "pond-summer-shared-runtime.png"),
    "autumn": ("pond-autumn-runtime.png", "pond-autumn-wide-runtime.png", "pond-autumn-shared-runtime.png"),
    "winter": ("pond-winter-runtime.png", "pond-winter-wide-runtime.png", "pond-winter-shared-runtime.png"),
}

def data_url(name, size):
    with Image.open(ASSETS / name) as source:
        image = source.convert("RGB")
    if image.size != size:
        raise ValueError(f"{name}: 必须为 {size[0]}×{size[1]}，请先运行 scripts/prepare-bed.py")
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=QUALITY, optimize=True)
    encoded = "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
    print(f"{name}: JPEG q{QUALITY} {len(encoded)} bytes", file=sys.stderr)
    return encoded

images = {"central": {}, "wide": {}, "shared": {}}
for season, (central, wide, shared) in IMAGES.items():
    images["central"][season] = data_url(central, SOURCE_SIZE)
    images["wide"][season] = data_url(wide, WIDE_SIZE)
    images["shared"][season] = data_url(shared, SHARED_SIZE)

sys.stdout.write(json.dumps(images, separators=(",", ":")))
