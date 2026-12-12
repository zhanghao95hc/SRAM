"""SRAM cell diagrams for the course, in a 1120 x 580 local viewport."""

from math import exp


BG = "#0c2033"
WHITE = "#f4f8ff"
MUTED = "#9fb9cc"
WIRE = "#648199"
ON = "#57ebcf"
HIGH = "#ffb267"
LOW = "#77baff"
DIM = "#37546b"


def _labels(g, x, y, text, color=WHITE, size=26, maxw=None):
    g.text(x, y, text, size, color, bold=True, maxw=maxw)


def _fet(g, x, y, inward, pch, active, gate_color, terminal_top, terminal_bottom):
    """MOS symbol. Terminals lie on x; gate points inward. Bulk omitted."""
    c = ON if active else WIRE
    a, b = x + 20 * inward, x + 33 * inward
    g.line([(x, y - 31), (a, y - 31)], terminal_top, 4)
    g.line([(x, y + 31), (a, y + 31)], terminal_bottom, 4)
    g.line([(a, y - 35), (a, y + 35)], c, 5)
    g.line([(b, y - 33), (b, y + 33)], c, 4)
    g.line([(b + (14 if pch else 0) * inward, y), (x + 76 * inward, y)], gate_color, 4)
    if pch:
        g.dot(b + 7 * inward, y, 8, c)
        g.dot(b + 7 * inward, y, 4, BG)


def _access(g, x, y, wl_on, bl_left, bl_right):
    c = ON if wl_on else WIRE
    g.line([(x, 58), (x, y - 36)], c, 4)
    g.dot(x, 58, 5, c)
    g.line([(x - 32, y - 35), (x + 32, y - 35)], c, 4)
    g.line([(x - 34, y - 21), (x + 34, y - 21)], c, 5)
    g.line([(x - 30, y - 21), (x - 30, y)], bl_left, 4)
    g.line([(x + 30, y - 21), (x + 30, y)], bl_right, 4)


def _ground(g, x):
    for i, w in enumerate((25, 16, 7)):
        g.line([(x - w, 483 + 9 * i), (x + w, 483 + 9 * i)], LOW, 4)


def _footer(g, label):
    g.rect(25, 521, 1095, 572, "#133149", r=10)
    g.text(560, 546, label, 27, WHITE, bold=True, maxw=1020)


def _cell(g, s, phase):
    eight = s["kind"] == "eight"
    focus = s["focus"]
    write = not eight and focus == "write"
    read = not eight and focus == "read"
    pre = read and "怎样把单元接到位线" in s["title"] and phase < 2
    wl = (read and not pre) or (write and phase == 1)
    rwl = eight and phase > 0
    # Write phase 1 depicts the start of contention, before regeneration.
    q = (eight and phase < 2) or (write and phase < 2) or (focus == "hold" and phase == 2)
    left, right = (HIGH, LOW) if q else (LOW, HIGH)
    x0, x1, x2 = (48, 139, 242) if eight else (78, 207, 347)
    x3, x4, x5 = (536, 639, 730) if eight else (773, 913, 1042)
    cx = (x2 + x3) // 2
    if write:
        signals = ("0", "1") if phase < 2 else ("高阻", "高阻")
        bl, br = (LOW, HIGH) if phase < 2 else (WIRE, WIRE)
    elif read:
        signals = ("高", "高") if pre else ("下降", "高")
        bl, br = (HIGH, HIGH) if pre else (ON, HIGH)
    else:
        signals = ("", "")
        bl, br = WIRE, WIRE

    # Horizontal rails. The labels name the external pins separately from Q/QB.
    wc = ON if wl else WIRE
    g.line([(x0 - 10, 58), (x5 + 10, 58)], wc, 4)
    _labels(g, cx, 28, ("WWL" if eight else "WL") + (" = 1" if wl else " = 0"), ON if wl else MUTED)
    _labels(g, cx, 95, "VDD", HIGH)
    g.line([(x2, 163), (x2, 120), (x3, 120), (x3, 163)], HIGH, 4)
    g.line([(x2, 448), (x2, 475), (x3, 475), (x3, 448)], LOW, 4)
    g.line([(cx, 475), (cx, 483)], LOW, 4)
    _ground(g, cx)
    _labels(g, cx + 73, 497, "GND", LOW, 24)
    for x, c, label, suffix in ((x0, bl, "WBL" if eight else "BL", signals[0]),
                                (x5, br, "WBR" if eight else "BR", signals[1])):
        _labels(g, x, 105, label, WHITE)
        g.line([(x, 131), (x, 450)], c, 4)
        g.dot(x, 314, 6, c)
        if suffix:
            _labels(g, x, 480, suffix, c if c != WIRE else MUTED)
    g.line([(x0, 314), (x1 - 30, 314)], bl, 4)
    g.line([(x1 + 30, 314), (x2, 314)], left, 4)
    g.line([(x3, 314), (x4 - 30, 314)], right, 4)
    g.line([(x4 + 30, 314), (x5, 314)], br, 4)
    for x, a, b in ((x1, bl, left), (x4, right, br)):
        _access(g, x, 314, wl, a, b)
        _labels(g, x, 373, "AX", ON if wl else MUTED, 24)

    # The two PMOS bubbles and gate bars face the feedback wiring.
    for x, direction, level, gate, val, name in ((x2, 1, left, right, q, "Q"),
                                                 (x3, -1, right, left, not q, "QB")):
        _fet(g, x, 194, direction, True, val, gate, HIGH, level)
        _fet(g, x, 417, direction, False, not val, gate, level, LOW)
        g.line([(x, 225), (x, 386)], level, 4)
        g.dot(x, 314, 6, level)
        _labels(g, x - 45 * direction, 194, "PU", ON if val else MUTED, 24)
        _labels(g, x - 45 * direction, 417, "PD", ON if not val else MUTED, 24)
        _labels(g, x - 52 * direction, 247, name + " = " + str(int(val)), level, 24, 87)
        gx = x + 76 * direction
        g.line([(gx, 194), (gx, 417)], gate, 4)

    # Horizontal Q and QB feedback wires cross the opposite gate buses.
    # A break in the vertical line denotes a crossing without connection.
    for y, start, other, c, direction in ((345, x2, x3, left, 1), (279, x3, x2, right, -1)):
        far = other - 76 * direction
        g.dot(start + 76 * direction, y, 9, BG)
        g.line([(start, y), (far, y)], c, 4)
        g.dot(start, y, 6, c)
        g.dot(far, y, 6, c)
        g.arrow(cx - direction * 16, y, cx + direction * 16, y, c, 4)
    if eight:
        # The two series NMOS devices sense Q without a conductive path to Q.
        xr = 968
        for cross in (x3, x5):
            g.dot(cross, 345, 9, BG)
        g.line([(x3 - 76, 345), (808, 345), (808, 417), (xr - 76, 417)], left, 4)
        _labels(g, 858, 391, "Q", left)
        rbc = ON if rwl and q else HIGH
        _labels(g, xr, 52, "RBL", WHITE)
        _labels(g, xr, 94, "放电" if rwl and q else "高电平", rbc)
        g.line([(xr, 121), (xr, 163)], rbc, 4)
        g.line([(xr, 225), (xr, 386)], ON if rwl and q else WIRE, 4)
        g.line([(xr, 448), (xr, 483)], LOW, 4)
        _ground(g, xr)
        g.line([(787, 194), (xr - 76, 194)], ON if rwl else WIRE, 4)
        _labels(g, 842, 161, "RWL = " + str(int(rwl)), ON if rwl else MUTED, 24)
        _fet(g, xr, 194, -1, False, rwl, ON if rwl else WIRE, rbc, ON if rwl and q else WIRE)
        _fet(g, xr, 417, -1, False, q, left, ON if rwl and q else WIRE, LOW)
        if rwl and q:
            g.arrow(xr + 40, 252, xr + 40, 352, ON, 5)
        _footer(g, ("独立读口   ·   写字线关闭，先对读位线预充",
                    "读取 1   ·   两管同时导通，读位线放电",
                    "读取 0   ·   下管截止，读位线维持高电平（忽略漏电）")[phase])
    elif read:
        if wl:
            g.arrow(x0 + 31, 185, x0 + 31, 265, ON, 5)
            g.arrow(x1 + 39, 314, x2 - 20, 314, ON, 4)
            g.arrow(x2 + 101, 382, x2 + 101, 454, ON, 5)
        if "怎样把单元接到位线" in s["title"]:
            label = ("字线关闭   ·   位线与存储节点隔离",
                     "预充并均衡   ·   两根位线都接近电源电压",
                     "字线开启   ·   左位线经访问管和下拉管放电")[phase]
        else:
            label = ("读 0   ·   放电通路为 BL → AX → Q → PD → GND",
                     "分压效应   ·   Q 的逻辑值为 0，实际电压会被抬高",
                     "读扰检查   ·   低节点不能被抬高到引发回翻")[phase]
        _footer(g, label)
    elif write:
        if wl:
            g.arrow(x2 - 19, 314, x1 + 38, 314, ON, 4)
            g.arrow(x0 + 30, 350, x0 + 30, 423, ON, 5)
            g.arrow(x2 + 106, 146, x2 + 106, 228, HIGH, 5)
        _footer(g, ("初态 Q = 1   ·   写驱动先拉低 BL，保持 BR 为高",
                    "写入初期   ·   左侧访问管与原本导通的上拉管竞争",
                    "撤去驱动   ·   关闭字线后应保持 Q = 0，再读回验证")[phase])
    else:
        _footer(g, ("PU 上拉管     ·     PD 下拉管     ·     AX 访问管",
                    "保持 0   ·   左侧下拉与右侧上拉维持原有状态",
                    "保持 1   ·   两侧交换状态，正反馈仍然成立")[phase])


def _butterfly(g, s, phase):
    measuring = s["focus"] == "read"
    read_bias = measuring and phase == 2
    x0, y0, span = 97, 501, 427

    def screen(x, y):
        return round(x0 + x * span), round(y0 - y * span)

    def transfer(floor, midpoint, width):
        return lambda v: floor + (1 - floor) / (1 + exp((v - midpoint) / width))

    hold_a = transfer(0.008, 0.52, 0.058)
    hold_b = transfer(0.012, 0.464, 0.066)
    a, b = (transfer(0.107, 0.52, 0.061), transfer(0.149, 0.464, 0.069)) if read_bias else (hold_a, hold_b)

    def square(upper, other):
        # The lower-left corner rests on x = other(y), the upper-right
        # corner on y = upper(x). Both functions are strictly decreasing.
        best = (0, 0, 0)
        for i in range(1001):
            y = i / 1000
            x = other(y)
            lo, hi = 0., 1. - y
            if x >= y or upper(x) < y:
                continue
            for _ in range(15):
                length = (lo + hi) / 2
                if y + length <= upper(x + length):
                    lo = length
                else:
                    hi = length
            if lo > best[0]:
                best = lo, x, y
        return best

    for i in range(1, 5):
        t = i / 5
        g.line([screen(t, 0), screen(t, 1)], "#193950", 2)
        g.line([screen(0, t), screen(1, t)], "#193950", 2)
    g.arrow(x0, y0, x0, 25, WIRE, 3)
    g.arrow(x0, y0, 573, y0, WIRE, 3)
    for x, y, t in [(70, 521, "0"), (55, 74, "VDD"), (524, 531, "VDD"),
                    (211, 32, "V(QB)"), (322, 544, "V(Q)")]:
        _labels(g, x, y, t, MUTED, 24)
    if not measuring:
        for i in range(0, 100, 5):
            g.line([screen(i / 100, i / 100), screen((i + 2) / 100, (i + 2) / 100)], DIM, 3)

    if measuring:
        ul, lr = square(a, b), square(b, a)
        for index, (side, x, y) in enumerate((ul, lr)):
            if index:
                x, y = y, x
            small = side == min(ul[0], lr[0])
            c = HIGH if small and phase > 0 else ON
            p0, p1 = screen(x, y + side), screen(x + side, y)
            g.rect(*p0, *p1, "#443332" if c == HIGH else "#13423f", outline=c, width=3)
            _labels(g, *screen(x + side / 2, y + side / 2), "s" + str(index), c)

    def draw_pair(f, h, c1, c2, w):
        g.line([screen(i / 240, f(i / 240)) for i in range(241)], c1, w)
        g.line([screen(h(i / 240), i / 240) for i in range(241)], c2, w)

    if read_bias:
        draw_pair(hold_a, hold_b, DIM, DIM, 3)
    draw_pair(a, b, ON, LOW, 5)
    if not measuring:
        def delta(v):
            return b(a(v)) - v
        for i in range(100):
            lo, hi = i / 100, (i + 1) / 100
            if delta(lo) * delta(hi) >= 0:
                continue
            for _ in range(18):
                mid = (lo + hi) / 2
                if delta(lo) * delta(mid) > 0:
                    lo = mid
                else:
                    hi = mid
            coord = screen(mid, a(mid))
            g.dot(*coord, 11, BG)
            g.dot(*coord, 7, HIGH if 0.2 < mid < 0.8 else WHITE)

    _labels(g, 841, 92, "读偏置" if read_bias else "保持偏置", WHITE, 32)
    _labels(g, 841, 142, "WL = 1    ·    BL = BR = VDD" if read_bias else "WL = 0", MUTED)
    for y, c, label in [(216, ON, "右反相器    QB = f(Q)"), (276, LOW, "左反相器    Q = g(QB)")]:
        g.line([(630, y), (684, y)], c, 5)
        g.text(706, y, label, 26, WHITE, anchor="lm", maxw=386)
    g.line([(621, 327), (1061, 327)], DIM, 2)
    if measuring:
        msg = ("各叶内接最大正方形", "取两边较小的边长", "暗线为原保持曲线")[phase]
        msg2 = ("两轴的电压刻度相同", "SNM = min(s0, s1)", "读扰抬升低节点电压")[phase]
    else:
        msg = ("保持位线偏置不变", "交换左侧曲线的坐标", "外侧两点稳定")[phase]
        msg2 = ("两侧分别扫输入电压", "横轴 Q，纵轴 QB", "中间橙点不稳定")[phase]
    _labels(g, 841, 382, msg, WHITE, 29)
    _labels(g, 841, 432, msg2, HIGH, 27)
    _labels(g, 841, 517, "归一化示意曲线", MUTED, 24)


def paint(g, s, phase, p):
    """Draw the active explanation step. Geometry is fixed within each step."""
    if s["kind"] in ("cell", "eight"):
        _cell(g, s, phase)
    elif s["kind"] == "butterfly":
        _butterfly(g, s, phase)
