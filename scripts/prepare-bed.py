"""验证四季原图、3440 宽图和 5120 共用拼接图，并生成季节缩略图。

用法：python scripts/prepare-bed.py
原图：assets/pond-runtime.png、pond-summer-runtime.png、pond-autumn-runtime.png、
      pond-winter-runtime.png（3840×2160，无损 PNG）
宽图：assets/pond-spring-wide-runtime.png 等四张（3440×1440，无损 PNG）
共用：assets/pond-spring-shared-runtime.png 等四张（5120×1440，无损 PNG）
产物：assets/pond-*-thumb.jpg（320×180）

构建只读取并验证现有 PNG，不重编码、不缩放、不改写底图。
宽图中央保留原图，两侧各增加 440 像素边缘镜像，不移动池中任何元素。
各平台通过 embed.mjs 自动运行本脚本，再同步 PNG 与离线内嵌数据。
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SOURCES = {
    "spring": ("pond-runtime.png", "pond-spring-wide-runtime.png", "pond-spring-shared-runtime.png", "pond-spring-thumb.jpg"),
    "summer": ("pond-summer-runtime.png", "pond-summer-wide-runtime.png", "pond-summer-shared-runtime.png", "pond-summer-thumb.jpg"),
    "autumn": ("pond-autumn-runtime.png", "pond-autumn-wide-runtime.png", "pond-autumn-shared-runtime.png", "pond-autumn-thumb.jpg"),
    "winter": ("pond-winter-runtime.png", "pond-winter-wide-runtime.png", "pond-winter-shared-runtime.png", "pond-winter-thumb.jpg"),
}
BED = (3840, 2160)
WIDE = (3440, 1440)
SHARED = (5120, 1440)
THUMB = (320, 180)

# Validate every source before updating any thumbnails; a stale/malformed bed must fail the build.
for season, (source, runtime, shared, thumbnail) in SOURCES.items():
    with Image.open(ASSETS / source) as image:
        if image.format != "PNG" or image.size != BED:
            raise ValueError(f"{source}: 必须为 {BED[0]}×{BED[1]} 的无损 PNG")
        image.verify()
    with Image.open(ASSETS / runtime) as image:
        if image.format != "PNG" or image.size != WIDE:
            raise ValueError(f"{runtime}: 必须为 {WIDE[0]}×{WIDE[1]} 的无损 PNG")
        image.verify()
    with Image.open(ASSETS / shared) as image:
        if image.format != "PNG" or image.size != SHARED:
            raise ValueError(f"{shared}: 必须为 {SHARED[0]}×{SHARED[1]} 的无损 PNG")
        image.verify()

for season, (source, runtime, shared, thumbnail) in SOURCES.items():
    with Image.open(ASSETS / source) as image:
        image.convert("RGB").resize(THUMB, Image.Resampling.LANCZOS).save(
            ASSETS / thumbnail, format="JPEG", quality=88
        )
    print(
        f"{season}: validated {source} {BED}, {runtime} {WIDE}, {shared} {SHARED}, "
        f"{thumbnail}"
    )
