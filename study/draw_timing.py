"""Draw read/write timing illustrations as PNG and vector SVG, not SPICE plots."""

import argparse
import ast
from html import escape
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from timing_model import MODEL, validate


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
# Reuse the tested font finder without executing the floorplan drawing script.
font_source = ROOT / "draw_floorplan.py"
font_tree = ast.parse(font_source.read_text(encoding="utf-8"))
font_function = next(n for n in font_tree.body if isinstance(n, ast.FunctionDef) and n.name == "find_cjk_font")
import os
font_ns = {"Path": Path, "os": os, "ImageFont": ImageFont}
exec(compile(ast.Module(body=[font_function], type_ignores=[]), str(font_source), "exec"), font_ns)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--font", help="中文字体 TTF/TTC/OTF 路径")
args = parser.parse_args()
try:
    FONT = font_ns["find_cjk_font"](args.font)
except ValueError as error:
    parser.error(str(error))

FG, GRID, MUTED = "#243344", "#dce4ec", "#6d7d8e"
N, F, CTRL, RBL = "#176baf", "#b85c17", "#34485d", "#795c9d"
GREEN, RED = "#237151", "#ae403b"
W, X0, X1, TOP, STEP = 1560, 385, 1485, 290, 74


class Figure:
    def __init__(self, title, count):
        self.h = TOP + count * STEP + 185
        self.im = Image.new("RGB", (W, self.h), "white")
        self.d = ImageDraw.Draw(self.im)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{self.h}" viewBox="0 0 {W} {self.h}">',
                    '<rect width="100%" height="100%" fill="white"/>',
                    '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif}</style>']
        self.text(30, 18, title, 36)
        self.text(30, 72, "u 为示意时间单位：不是 ns、不是 SPICE/PEX；正常连续访问，起点继承上一周期。", 25)
        self.text(30, 112, "N=左下候选 + SA/WD jN；F=右上候选 + SA/WD jF。两次备选访问叠图，不同时选中两行。", 25)
        self.text(30, 151, "固定公共控制事件以比较路径差异；真实 RBL 也随地址/PVT/失配变化。斜虚线表示传播关系。", 24, MUTED)
        for value in range(0, 301, 25):
            xx = self.x(value)
            self.line([(xx, TOP - 16), (xx, TOP + count * STEP)], GRID, 1)
            if value % 50 == 0:
                self.text(xx, TOP - 54, str(value), 23, MUTED, anchor="center")
        for value, label in [(0, "↑ 采样"), (100, "↓ 访问"), (200, "↑ 结束 / 恢复")]:
            self.text(self.x(value), TOP - 88, label, 24, CTRL,
                      anchor="center" if value else "left")

    @staticmethod
    def x(t):
        return X0 + (X1 - X0) * t / 300

    @staticmethod
    def y(row):
        return TOP + row * STEP + STEP / 2

    def line(self, points, fill=CTRL, width=3, dash=False):
        if dash:
            # All dashed elements in these figures are horizontal or vertical.
            a, b = points[0], points[-1]
            import math
            length = math.dist(a, b)
            if length:
                for offset in range(0, int(length), 11):
                    end = min(offset + 6, length)
                    self.d.line([(a[0] + (b[0]-a[0])*offset/length, a[1] + (b[1]-a[1])*offset/length),
                                 (a[0] + (b[0]-a[0])*end/length, a[1] + (b[1]-a[1])*end/length)],
                                fill=fill, width=width)
        else:
            self.d.line(points, fill=fill, width=width)
        coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        self.svg.append(f'<polyline points="{coords}" fill="none" stroke="{fill}" stroke-width="{width}"' +
                        (' stroke-dasharray="6 5"' if dash else '') + '/>')

    def rect(self, box, fill, outline=None):
        self.d.rectangle(box, fill=fill, outline=outline)
        x, y, right, bottom = box
        self.svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{right-x:.2f}" height="{bottom-y:.2f}" fill="{fill}"' +
                        (f' stroke="{outline}"' if outline else '') + '/>')

    def text(self, x, y, text, size=26, fill=FG, anchor="left"):
        font = ImageFont.truetype(FONT, size)
        bounds = self.d.textbbox((0, 0), text, font=font)
        if anchor == "center":
            x -= (bounds[2] - bounds[0]) / 2
        if anchor == "right":
            x -= bounds[2] - bounds[0]
        if x < 0 or y < 0 or x + bounds[2] - bounds[0] > W - 8 or y + bounds[3] > self.h:
            raise ValueError(f"Text outside figure bounds: {text}")
        self.d.text((x, y), text, font=font, fill=fill)
        self.svg.append(f'<text x="{x:.2f}" y="{y+size:.2f}" font-size="{size}" fill="{fill}">{escape(text)}</text>')

    def label(self, row, main, sub="", color=FG):
        yy = self.y(row)
        self.text(28, yy - (30 if sub else 18), main, 26, color)
        if sub:
            self.text(28, yy + 4, sub, 21, MUTED)
        self.line([(X0, yy + 31), (X1, yy + 31)], "#edf1f5", 1)

    def digital(self, row, high, color=CTRL, offset=0, amplitude=27, events=()):
        yy = self.y(row) + offset
        lo, hi = yy + amplitude / 2, yy - amplitude / 2
        state = any(a <= 0 < b for a, b in high)
        points = [(self.x(0), hi if state else lo)]
        for t, state_new in sorted([(a, True) for a, _ in high if a > 0] + [(b, False) for _, b in high if b < 300]):
            points.extend([(self.x(t) - 2, hi if state else lo),
                           (self.x(t) + 2, hi if state_new else lo)])
            state = state_new
        points.append((self.x(300), hi if state else lo))
        self.line(points, color, 3)
        for t in events:
            self.text(self.x(t), yy - amplitude / 2 - 26, str(t), 21, color, "center")

    def interval(self, row, start, end, color, text, required=None, offset=0, endpoints=True, text_color=None):
        yy = self.y(row) + offset
        if required is None:
            self.rect((self.x(start), yy - 12, self.x(end), yy + 12), color)
        else:
            self.rect((self.x(start), yy - 12, self.x(start + required), yy + 12), "#ccd5df")
            self.rect((self.x(start + required), yy - 12, self.x(end), yy + 12), color)
        self.text(self.x(end) + 12, yy - 17, text, 23, text_color or color)
        if endpoints:
            if end-start < 16:
                self.text(self.x((start+end)/2), yy + 15, f"{start}→{end}", 20, MUTED, "center")
            else:
                self.text(self.x(start), yy + 15, str(start), 20, MUTED, "center")
                self.text(self.x(end), yy + 15, str(end), 20, MUTED, "center")

    def propagation(self, start_row, start_t, end_row, end_t, start_offset=-13, end_offset=-13):
        self.line([(self.x(start_t), self.y(start_row)+start_offset),
                   (self.x(end_t), self.y(end_row)+end_offset)], "#93a3b6", 1, True)

    def analog(self, row, name):
        p = MODEL["paths"][name]
        color = N if name == "N" else F
        yy = self.y(row)
        start, ready, enable = p["read_diff_start"], p["read_ready"], p["sae_high"][1][0]
        self.line([(self.x(110), yy - 3), (self.x(198), yy - 3)], MUTED, 1, True)
        self.line([(self.x(0), yy + 22), (self.x(start), yy + 22),
                   (self.x((start+ready)/2), yy + 9), (self.x(ready), yy - 3),
                   (self.x(enable), yy - 21)], color, 4)
        self.text(self.x(ready), yy - 35, f"ready {ready}", 21, color, "center")
        self.text(self.x(enable) + 10, yy + 1, "…", 26, MUTED)

    def save(self, name, notes):
        yy = self.h - 155
        for text in notes:
            self.text(30, yy, text, 24, MUTED)
            yy += 39
        self.svg.append("</svg>")
        self.im.save(OUT / (name + ".png"))
        (OUT / (name + ".svg")).write_text("\n".join(self.svg) + "\n", encoding="utf-8")


def common(fig):
    c, p = MODEL["controller"], MODEL["paths"]
    fig.label(0, "外部 CLK", "clk_buf / DFF 采样再延迟 2u")
    fig.digital(0, [[0, 100], [200, 300]])
    fig.label(1, "p_en_bar @ controller", "0 = 请求预充")
    fig.digital(1, [[0, 30], [68, 230], [268, 300]], events=(30, 68, 230))
    fig.label(2, "P_on @ 本地预充器", "蓝N：35–73；橙F：38–76")
    for path, offset in [("N", -13), ("F", 16)]:
        fig.digital(2, p[path]["precharge_high"], N if path == "N" else F, offset, 15)
    fig.label(3, "wl_en @ controller")
    fig.digital(3, c["wl_high"], events=(112, 212))
    fig.label(4, "WL @ cell N", "左下候选；上升传播 6u", N)
    fig.digital(4, p["N"]["wl_high"], N, events=(118, 218))
    fig.label(5, "WL @ cell F", "右上候选；上升传播 18u", F)
    fig.digital(5, p["F"]["wl_high"], F, events=(130, 230))
    fig.label(6, "RBL 电压", "充高 → 访问时放电")
    fig.digital(6, c["rbl_high"], RBL, events=(43, 150, 243))
    fig.label(7, "R = 延迟后的 !RBL", "门控恢复65→B↑104：余39u")
    fig.digital(7, c["R_high"], RBL, events=(63, 167, 263))
    fig.propagation(1, 30, 2, 35, 13, -20)
    fig.propagation(1, 30, 2, 38, 13, 8)
    fig.propagation(3, 112, 4, 118)
    fig.propagation(3, 112, 5, 130)
    fig.propagation(3, 212, 4, 218, 13, 13)
    fig.propagation(3, 212, 5, 230, 13, 13)
    fig.propagation(6, 150, 7, 167, 0, 0)


def draw_read(m):
    fig = Figure("读时序：控制器、局部传播与感放开启窗口", 17)
    common(fig)
    p = MODEL["paths"]
    fig.label(8, "s_en @ controller", "写驱动关闭：本图 w_en=0")
    fig.digital(8, MODEL["controller"]["sen_high_read"], events=(171, 207))
    fig.label(9, "SAE @ SA jN", "从 controller 再传播 4u", N)
    fig.digital(9, p["N"]["sae_high"], N, events=(175, 211))
    fig.label(10, "SAE @ SA jF", "从 controller 再传播 10u", F)
    fig.digital(10, p["F"]["sae_high"], F, events=(181, 217))
    fig.propagation(7, 167, 8, 171)
    fig.propagation(8, 171, 9, 175)
    fig.propagation(8, 171, 10, 181)
    fig.label(11, "ΔV @ SA jN 输入", "正确极性；虚线=假定需求 1", N)
    fig.analog(11, "N")
    fig.label(12, "ΔV @ SA jF 输入", "包含 cell→BL→mux 传播", F)
    fig.analog(12, "F")
    fig.label(13, "DOUT 到达有效判据", "N=185 / F=193；截止=198")
    for name, off in [("N", -15), ("F", 15)]:
        t = p[name]["dout_valid"]
        color = N if name == "N" else F
        yy = fig.y(13) + off
        fig.line([(fig.x(t), yy + 11), (fig.x(t), yy - 11)], color, 4)
        fig.text(fig.x(t) - 8, yy - 17, str(t), 21, color, "right")
    fig.line([(fig.x(198), fig.y(13)-29), (fig.x(198), fig.y(13)+29)], RED, 2, True)
    fig.text(fig.x(198) + 14, fig.y(13)-16, "198 截止", 23, RED)
    for row, name in [(14, "N"), (15, "F")]:
        path = p[name]
        fig.label(row, f"读开启净裕量 {name}", "灰=SA建立4 + 不确定性2；绿=剩余")
        fig.interval(row, path["read_ready"], path["sae_high"][1][0], GREEN,
                     f"M{name} = {m[name]['read_net_margin']}u", required=6)
    fig.label(16, "最晚输出的截止余量", "截止已预留接收端需求")
    fig.interval(16, 193, 198, GREEN, "198 − 193 = 5u")
    fig.save("read_timing_near_far", [
        "读裕量比较：在 SA 实际输入先建立差分，再等本地 SAE；控制器 s_en 不能代替本地 SAE。",
        "N/F 的 SAE 差异来自不同 SA 位置；同一列上下两行共用同一 SA，不存在每个 cell 独立 SAE。",
        "SA 建立/不确定性为假设预算；SA使能后的模拟行为未展开；图中数值不能当作签核结论。",
    ])


def draw_write(m):
    fig = Figure("写时序：局部有效写窗口与写支持结束后的尾窗", 18)
    common(fig)
    p = MODEL["paths"]
    fig.label(8, "w_en @ controller", "本图 s_en=0；R事件结束写驱动")
    fig.digital(8, MODEL["controller"]["wen_high_write"], events=(108, 172))
    fig.label(9, "WEN @ 本地 WD jN/jF", "N 蓝 / F 橙；使能分发与边沿偏斜")
    for name, off in [("N", -13), ("F", 16)]:
        fig.digital(9, p[name]["wen_local_high"], N if name == "N" else F, off, 15)
    fig.propagation(8, 108, 9, 112, -13, -20)
    fig.propagation(8, 108, 9, 118, -13, 8)
    for row, name in [(10, "N"), (11, "F")]:
        fig.label(row, f"写支持 @ cell {name}", "满足BL/BR写入条件的保证区间", N if name == "N" else F)
        fig.digital(row, [p[name]["write_support"]], N if name == "N" else F,
                    events=tuple(p[name]["write_support"]))
    fig.propagation(9, 112, 10, 116, -20, -13)
    fig.propagation(9, 118, 11, 126, 8, -13)
    for row, name in [(12, "N"), (13, "F")]:
        a, b = p[name]["q_transition"]
        color = N if name == "N" else F
        fig.label(row, f"Q / QB @ cell {name}", "写0的期望响应；实线Q / 虚线QB", color)
        yy = fig.y(row)
        fig.line([(fig.x(0), yy-14), (fig.x(a), yy-14), (fig.x(b), yy+14), (fig.x(300), yy+14)], color, 3)
        # Complementary QB is schematic and drawn with a thinner line.
        for aa, bb in [((0, 14), (a, 14)), ((a, 14), (b, -14)), ((b, -14), (300, -14))]:
            fig.line([(fig.x(aa[0]), yy+aa[1]), (fig.x(bb[0]), yy+bb[1])], color, 1, True)
        fig.text(fig.x(b) + 10, yy-30, f"{b}（示意稳定）", 21, color)
    for row, name in [(14, "N"), (15, "F")]:
        fig.label(row, f"有效写窗口 {name}", "灰=假定临界需求；绿=剩余宽度")
        fig.interval(row, m[name]["write_start"], m[name]["write_end"], GREEN,
                     f"{m[name]['write_effective_width']} − {p[name]['write_required']} = {m[name]['write_width_margin']}u",
                     required=p[name]["write_required"])
    fig.label(16, "写支持结束、WL仍高", "有效条件结束后，须验证不回翻")
    fig.interval(16, 177, 218, "#cbddec", "N：177→218（41u）", offset=-15, endpoints=False, text_color=N)
    fig.interval(16, 183, 230, "#f1dccb", "F：183→230（47u）", offset=17, endpoints=False, text_color=F)
    fig.label(17, "下一轮预充非重叠", "最晚WL关=230；最早P_on=235")
    fig.interval(17, 230, 235, GREEN, "保守包络：5u")
    fig.save("write_timing_near_far", [
        "写窗口取本地 WL 与本地 BL/BR 写支持的交集，不能用 controller w_en 的脉宽代替。",
        "“写支持”是有效条件，不是电压方波：WD释放后BL可能仍持电荷，但不再保证相同写能力。",
        "临界写时间40/43u是假设；Q/QB是期望响应，成功还需释放后保持与重读验证。",
    ])


OUT.mkdir(exist_ok=True)
data = validate()
draw_read(data)
draw_write(data)
(OUT / "timing_events.json").write_text(json.dumps({"model": MODEL, "metrics": data},
                                                  ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for filename in ["read_timing_near_far", "write_timing_near_far"]:
    print(OUT / (filename + ".png"))
    print(OUT / (filename + ".svg"))
