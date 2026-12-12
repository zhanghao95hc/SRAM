"""Diagrams for the yield, test, coding and banking lessons."""
import math


INK = "#f4f8ff"
SUB = "#9fb9cc"
RULE = "#648199"
TEAL = "#57ebcf"
ORANGE = "#ffb267"
BLUE = "#77baff"
PANEL = "#142f47"
DEEP = "#0c2033"
OK = "#164549"
ALERT = "#4d352a"


def _foot(g, tag, detail, color):
    g.line([(32, 493), (1088, 493)], RULE, 2)
    g.text(34, 534, tag, 28, color, anchor="lm", bold=True, maxw=305)
    g.text(1084, 534, detail, 27, INK, anchor="rm", maxw=725)


def _gauss(g, phase, p):
    # The drawn density is a conceptual margin distribution, not an estimate
    # of the binomial confidence limit printed below it.
    g.text(34, 34, "裕量分布示意", 29, INK, anchor="lm", bold=True)
    g.text(1085, 34, "曲线面积不对应下方的数值算例", 24, SUB, anchor="rm")
    y0, cut, center, sigma = 390, 356, 628, 126

    def curve(x, mu):
        return y0 - 275 * math.exp(-0.5 * ((x - mu) / sigma) ** 2)

    base = [(x, round(curve(x, center))) for x in range(60, 1061, 2)]
    g.poly([(60, y0)] + base + [(1060, y0)], "#143b50")
    tail = [(60, y0)] + [xy for xy in base if xy[0] <= cut] + [(cut, y0)]
    g.poly(tail, ORANGE)
    g.line(base, TEAL, 5)
    g.line([(cut, 88), (cut, y0)], ORANGE, 3)
    g.dot(cut, round(curve(cut, center)), 6, ORANGE)
    g.arrow(57, y0, 1080, y0, RULE, 3)
    g.text(cut, 419, "0", 25, ORANGE, bold=True)
    g.text(1065, 424, "裕量 M", 26, INK, anchor="rm")
    g.text(180, 437, "M < 0    失效", 26, ORANGE, bold=True)
    g.text(662, 437, "M > 0    通过", 26, TEAL, bold=True)
    g.line([(812, 118), (857, 118)], TEAL, 5)
    g.text(875, 118, "原始分布 f", 25, INK, anchor="lm")
    if phase == 2:
        # Shift the proposal towards the failure boundary, with the same
        # width here so the diagram preserves the relative density scales.
        a = min(1.0, max(0.0, (p - 0.66) * 6.0))
        proposal = center - (center - cut) * (0.55 + 0.45 * a)
        for x in range(60, 1056, 20):
            g.line([(x, round(curve(x, proposal))),
                    (x + 11, round(curve(x + 11, proposal)))], BLUE, 4)
        g.line([(812, 164), (830, 164)], BLUE, 4)
        g.line([(840, 164), (857, 164)], BLUE, 4)
        g.text(875, 164, "抽样分布 q", 25, INK, anchor="lm")
        g.text(174, 107, "加大尾部抽样", 25, BLUE, bold=True)
        _foot(g, "重要性抽样", "按 f / q 加权，再统计失效事件", BLUE)
    else:
        g.text(184, 191, "左尾失效区域", 27, ORANGE, bold=True)
        g.arrow(198, 221, 334, 371, ORANGE, 3)
        g.text(628, 235, "裕量分布", 27, INK, bold=True)
        if phase == 0:
            _foot(g, "一万次独立试验", "P(零次失败) = (1 − p)^10000", TEAL)
        else:
            _foot(g, "95% 单侧置信上限", "1 − 0.05^(1/10000) ≈ 0.000300", ORANGE)


def _march(g, phase, p):
    # State at the end of each pass on a healthy four-address bit array.
    seq = (("写 0", 0), ("读 0，写 1", 1), ("读 1，写 0", 0),
           ("读 0，写 1", 1), ("读 1，写 0", 0), ("读 0", 0))
    which = (0 if p < 0.15 else 1 if p < 0.29 else 2 if p < 0.56
             else 3 if p < 0.70 else 4 if p < 0.84 else 5)
    for x, text in ((66, "趟次"), (256, "地址顺序"), (520, "每址操作"),
                    (796, "正常终值  A0 至 A3"), (1032, "次数")):
        g.text(x, 35, text, 25, SUB)
    for i, (command, final) in enumerate(seq):
        y = 94 + i * 69
        active = i == which
        descending = i in (3, 4)
        tone = ORANGE if descending else TEAL
        if active:
            g.rect(24, y - 30, 1096, y + 30, ALERT if descending else OK, tone, 2, 10)
        elif i % 2 == 0:
            g.rect(24, y - 29, 1096, y + 29, PANEL, r=9)
        g.text(66, y, str(i + 1), 28, tone if active else SUB, bold=active)
        for j in range(4):
            x = 150 + j * 70
            g.text(x, y, str(3 - j if descending else j), 25, INK)
            if j < 3:
                g.arrow(x + 16, y, x + 53, y, tone, 3)
        g.text(519, y, command, 26, INK, bold=active)
        for j in range(4):
            x = 688 + 72 * j
            g.rect(x - 26, y - 21, x + 26, y + 21, DEEP,
                   BLUE if active else RULE, 2, 7)
            g.text(x, y, str(final), 26, BLUE if final else INK, bold=True)
        g.text(1032, y, "4" if i in (0, 5) else "8", 26, tone if active else INK)
    if which == 2:
        _foot(g, "A2 无法写入 1", "第 3 趟先读   ·   期望 1   /   实测 0", ORANGE)
    elif phase == 0:
        _foot(g, "先初始化，再逐址读写", "一个地址内按顺序执行，完成后再换地址", TEAL)
    elif which < 5:
        _foot(g, "换方向再测", "先后关系反转，检查方向相关的耦合", ORANGE)
    else:
        _foot(g, "N = 4", "4 + 8 + 8 + 8 + 8 + 4 = 40 次操作", TEAL)


def _ecc(g, phase, p):
    # Encode positions in the usual ascending order, with checks at 1,2,4.
    # For the two-error example the syndrome is 3 xor 5 = 6, NOT bit 6.
    bad = () if phase == 0 else (5,) if phase == 1 else (8,) if p < 0.86 else (3, 5)
    syndrome = 0
    for pos in bad:
        if pos < 8:
            syndrome ^= pos
    g.text(34, 34, "扩展汉明码   (8, 4)", 29, INK, anchor="lm", bold=True)
    caption = "偶校验覆盖关系" if not bad else "翻转位置   " + "、".join(map(str, bad))
    g.text(1086, 34, caption, 27, ORANGE if bad else TEAL, anchor="rm", bold=True)
    g.text(35, 100, "位置编号", 24, SUB, anchor="lm")
    g.text(35, 156, "码字结构", 24, SUB, anchor="lm")
    tags = ("P1", "P2", "D1", "P4", "D2", "D3", "D4", "P")
    for pos, label in enumerate(tags, 1):
        x = 211 + (pos - 1) * 98
        broken = pos in bad
        color = ORANGE if broken else BLUE if label.startswith("P") else TEAL
        if broken:
            g.rect(x - 43, 76, x + 43, 464, ALERT, ORANGE, 2, 9)
        g.text(x, 100, str(pos), 27, ORANGE if broken else SUB, bold=broken)
        g.rect(x - 39, 129, x + 39, 184, DEEP if broken else PANEL, color, 2, 8)
        g.text(x, 156, label, 26, color, bold=True)
    g.text(1024, 157, "结果", 25, SUB)
    for i, check in enumerate((1, 2, 4, 8)):
        y = 237 + 66 * i
        wrong = (len(bad) % 2) if check == 8 else (syndrome & check)
        g.text(35, y, "总校验" if check == 8 else f"校验 {check}", 25, INK, anchor="lm")
        g.line([(174, y), (935, y)], RULE, 2)
        for pos in range(1, 9):
            x = 211 + (pos - 1) * 98
            if pos & check or check == 8:
                tone = ORANGE if pos in bad else BLUE if check < 8 else TEAL
                g.dot(x, y, 13, tone)
            else:
                g.dot(x, y, 4, RULE)
        status = "失败" if wrong else "通过"
        g.text(1024, y, status, 25, ORANGE if wrong else TEAL, bold=True)
    if not bad:
        _foot(g, "圆点表示参与校验", "P 为校验位，D 为数据位   ·   假设最多两位错", BLUE)
    else:
        interpretation = {(5,): "总校验失败，翻回第 5 位", (8,): "仅总校验位错，数据完好",
                          (3, 5): "总校验通过，报告双错，禁止翻第 6 位"}
        _foot(g, f"综合征   {syndrome:03b}", interpretation[bad], ORANGE)


def _banks(g, phase, p):
    stride = (1, 4, 5)[phase]
    addresses = [i * stride for i in range(4)]
    conflict = phase == 1
    tone = ORANGE if conflict else TEAL
    g.text(34, 34, f"四个并发读请求   ·   步长 {stride} 个字", 28, INK,
           anchor="lm", bold=True)
    g.text(1085, 34, "每个存储体每拍最多接收一个请求", 25, SUB, anchor="rm")
    centers = [262, 498, 734, 970]
    g.text(35, 108, "字地址", 25, SUB, anchor="lm")
    for j, word in enumerate(addresses):
        x = centers[j]
        g.rect(x - 64, 79, x + 64, 135, PANEL, BLUE, 2, 10)
        g.text(x, 107, str(word), 28, INK, bold=True)
        destination = centers[word % 4] + (j * 45 - 67 if conflict else 0)
        g.arrow(x, 136, destination, 222, tone, 4)
    g.text(35, 257, "存储体", 25, SUB, anchor="lm")
    for i in range(4):
        x = centers[i]
        enabled = not conflict or i == 0
        color = tone if enabled else RULE
        g.rect(x - 100, 228, x + 100, 282,
               (ALERT if conflict else OK) if enabled else PANEL, color, 2, 9)
        g.text(x, 255, f"Bank {i}", 27, color, bold=True)
        queue = [w for w in addresses if w % 4 == i]
        for j in range(4):
            y = 315 + j * 46
            if j < len(queue):
                g.rect(x - 99, y - 20, x + 99, y + 20, ALERT if conflict else OK, r=7)
                g.text(x, y, f"字 {queue[j]}", 25, color, bold=True)
            else:
                g.line([(x - 13, y), (x + 13, y)], RULE, 2)
    for i in range(4):
        g.text(35, 315 + i * 46, f"第 {i + 1} 拍", 24, SUB, anchor="lm")
    if conflict:
        _foot(g, "全都访问 Bank 0", "四个请求至少分四拍接收", ORANGE)
    elif phase == 2:
        _foot(g, "每行多放一个空字", "0、5、10、15  分别落在四个体，一拍接收", TEAL)
    else:
        _foot(g, "连续四个字", "分给四个存储体，一拍接收全部请求", TEAL)


def paint(g, s, phase, p):
    """Draw one of four supporting diagrams on a 1,120 x 580 canvas."""
    drawer = {"gauss": _gauss, "march": _march, "ecc": _ecc, "banks": _banks}.get(s["kind"])
    if drawer:
        drawer(g, phase, p)
