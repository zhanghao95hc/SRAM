"""Draw a source-derived, non-scaled floorplan diagram, not a generated GDS."""

import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parent / "results" / "floorplan_near_far.png"


def find_cjk_font(explicit=None):
    """Find a usable CJK font without assuming a Windows installation."""
    if explicit:
        candidates = [Path(explicit).expanduser()]
    else:
        windows_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        candidates = [
            windows_fonts / "msyh.ttc",
            windows_fonts / "simhei.ttf",
            windows_fonts / "simsun.ttc",
            Path("/System/Library/Fonts/PingFang.ttc"),
            Path("/System/Library/Fonts/STHeiti Light.ttc"),
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
            Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
            Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
            Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
        ]
        # Include user-installed CJK fonts, with a stable search order.
        for directory in (Path.home() / ".local/share/fonts", Path.home() / "Library/Fonts"):
            if directory.is_dir():
                candidates.extend(sorted(
                    path for path in directory.rglob("*")
                    if path.suffix.lower() in {".ttf", ".ttc", ".otf"}
                ))
    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            font = ImageFont.truetype(str(candidate), 22)
            missing = bytes(font.getmask("\uffff"))
            if all(bytes(font.getmask(character)) != missing for character in "中文阵列译码驱动时序"):
                return str(candidate)
        except OSError:
            continue
    raise ValueError(
        "找不到可用的中文字体。请安装 Noto Sans CJK / 思源黑体，"
        "或使用 --font /path/to/CJK-font.ttf 指定支持中文的字体文件。"
    )


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--font", help="支持中文的 TTF、TTC 或 OTF 字体文件路径")
args = parser.parse_args()
try:
    FONT = find_cjk_font(args.font)
except ValueError as error:
    parser.error(str(error))
im = Image.new("RGB", (1280, 980), "#ffffff")
d = ImageDraw.Draw(im)
normal = ImageFont.truetype(FONT, 22)
small = ImageFont.truetype(FONT, 19)
title = ImageFont.truetype(FONT, 31)
fg, line = "#243344", "#7b8b9c"


def text(x, y, value, font=normal, fill=fg):
    d.multiline_text((x, y), value, font=font, fill=fill, spacing=8)


def block(box, label, fill="#edf2f7"):
    d.rectangle(box, fill=fill, outline=line, width=2)
    bounds = d.textbbox((0, 0), label, font=normal)
    x = (box[0] + box[2] - bounds[2]) / 2
    y = (box[1] + box[3] - (bounds[3] - bounds[1])) / 2 - bounds[1]
    text(x, y, label)


def arrow(a, b, color, width=4):
    import math
    d.line([a, b], fill=color, width=width)
    angle = math.atan2(b[1] - a[1], b[0] - a[0])
    points = [b]
    for delta in (-0.48, 0.48):
        points.append((b[0] - 14 * math.cos(angle + delta), b[1] - 14 * math.sin(angle + delta)))
    d.polygon(points, fill=color)


text(40, 22, "OpenRAM 单端口相对布局与远近端", title)
text(40, 70, "按源码绘制的布局示意，不是 GDS 截图；尺寸不按比例，数据核心不含边界与 strap。", small)
block((130, 112, 340, 145), "行地址 DFF")
block((130, 170, 340, 510), "行译码 / WL driver")
block((370, 170, 415, 510), "")
text(373, 270, "RBL", small)
d.rectangle((430, 170, 1220, 510), fill="#f4f7fa", outline=line, width=2)
for x in range(430 + 39, 1220, 39):
    d.line((x, 170, x, 510), fill="#dfe6ed", width=1)
for y in range(170 + 34, 510, 34):
    d.line((430, y, 1220, y), fill="#dfe6ed", width=1)
text(690, 245, "主数据核心（网格仅为示意）")

for x, y, label in [(443, 182, "WL近 / BL远"), (1040, 182, "WL远 / BL远"),
                    (443, 470, "WL近 / BL近"), (1040, 470, "WL远 / BL近")]:
    d.rectangle((x - 3, y - 2, x + 166, y + 29), fill="#ffffff")
    text(x, y, label)
arrow((345, 350), (1200, 350), "#367c65")
d.rectangle((670, 313, 928, 344), fill="#f4f7fa")
text(680, 314, "WL：从左端驱动", fill="#28634f")
arrow((980, 220), (980, 555), "#a26329")
d.rectangle((994, 365, 1198, 427), fill="#f4f7fa")
text(1000, 370, "BL：向下连接\n感放 / 写驱动", small, "#865021")

d.line((370, 537, 1220, 537), fill="#8294a9", width=2)
d.rectangle((610, 523, 866, 553), fill="#ffffff")
text(620, 528, "专用 replica WL 对应结构", small)
block((430, 580, 1220, 625), "Precharge / equalize")
block((430, 645, 1220, 690), "Column mux")
block((430, 710, 1220, 755), "Sense amplifiers")
block((430, 775, 1220, 820), "Write drivers")
block((430, 840, 1220, 885), "Write-mask logic / 输入 DFF 区域")
block((130, 580, 340, 755), "Control logic")
block((130, 775, 340, 820), "列译码")
arrow((340, 797), (420, 668), "#60758c", 3)
text(40, 927, "SA / WD 的上下位置是几何排列；电气上接列 mux 后同一对数据线。", small)
OUT.parent.mkdir(parents=True, exist_ok=True)
im.save(OUT)
print(OUT)
