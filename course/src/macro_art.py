"""Vector teaching diagrams for the bank and its periphery. Canvas: 1120 x 580."""

BG, INK, SUB, EDGE = "#0c2033", "#f4f8ff", "#9fb9cc", "#648199"
TEAL, GOLD, BLUE = "#57ebcf", "#ffb267", "#77baff"
PANEL, GRID, STEEL, AMBER = "#142f48", "#294961", "#134842", "#52382b"


def _box(g, x, y, right, bottom, name, col=SUB, fill=PANEL, size=25):
    g.rect(x, y, right, bottom, fill, col, 2, 6)
    if name:
        g.text((x + right) // 2, (y + bottom) // 2, name, size, col,
               bold=col != SUB, maxw=right - x - 10)


def _grid(g, x0, y0, x1, y1, nx, ny):
    g.rect(x0, y0, x1, y1, PANEL, EDGE, 2)
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i // nx
        g.line([(x, y0), (x, y1)], GRID, 2)
    for i in range(1, ny):
        y = y0 + (y1 - y0) * i // ny
        g.line([(x0, y), (x1, y)], GRID, 2)


def _walk(g, x0, y0, x1, y1, color, p):
    """A moving marker on a directional signal path."""
    g.arrow(x0, y0, x1, y1, color, 4)
    f = 0.08 + 0.79 * ((p * 3) % 1)
    g.dot(round(x0 + f * (x1 - x0)), round(y0 + f * (y1 - y0)), 6, INK)


def _chip(g, phase, p):
    for i, color in enumerate((GOLD, TEAL)):
        x = 32 + 545 * i
        g.text(x + 254, 30, "引脚背向接收端" if i == 0 else "合法调整后朝向接收端", 27, color, bold=True)
        g.rect(x, 63, x + 506, 505, BG, EDGE, 2, 5)
        _box(g, x + 84, 105, x + 409, 160, "数据接收寄存器", INK)
        _grid(g, x + 80, 242, x + 412, 426, 12, 7)
        _box(g, x + 141, 301, x + 349, 365, "SRAM", BLUE, BG, 28)
        for k in range(4):
            a = x + 189 + 37 * k
            b = 242 if i else 426
            g.rect(a - 6, b - 6, a + 6, b + 6, color)
            if i:
                _walk(g, a, b - 6, a, 164, color, p)
            else:
                y, z, right = 461 - k * 8, 183 + k * 8, x + 470 - 10 * k
                g.line([(a, b), (a, y), (right, y), (right, z), (a, z), (a, 160)], color, 3)
        if phase == 1:
            g.arrow(x + 25, 338, x + 76, 338, INK, 3)
            g.text(x + 247, 394, "核查边界与通道", 24, INK)
        if phase == 2:
            g.line([(x + 16, 82), (x + 490, 82)], BLUE, 5)
            for a in (x + 107, x + 387):
                g.line([(a, 82), (a, 416)], BLUE, 4)
                for b in (82, 257, 416):
                    g.rect(a - 7, b - 7, a + 7, b + 7, BLUE, INK, 2)
    g.text(560, 548, ["保持接口不变，比较布线距离", "核对通道宽度与过孔可达性", "电源接入与电流能力需另行检查"][phase], 27, INK)


def _floor(g, s, phase, p):
    if s.get("ch") == 15:
        _chip(g, phase, p)
        return
    overview = s.get("ch") == 7 and "坐标" in s["title"]
    near, far = BLUE, GOLD
    g.text(26, 25, "单端口  /  相对位置", 24, SUB, "lm")
    _box(g, 320, 6, 1090, 44, "行地址寄存器", TEAL if overview and phase == 2 else SUB)
    _grid(g, 320, 58, 1090, 312, 24, 8)
    _box(g, 25, 82, 143, 296, "控制器", TEAL if phase == 2 else SUB)
    _box(g, 166, 58, 296, 312, "", TEAL if phase == 0 else SUB)
    g.text(231, 157, "行译码", 25, INK)
    g.text(231, 209, "字线驱动", 24, INK)
    g.arrow(143, 184, 166, 184, EDGE, 3)
    _box(g, 25, 343, 296, 440, "列译码", TEAL if phase == 1 else SUB)
    g.arrow(296, 378, 320, 378, TEAL if phase == 1 else EDGE, 3)
    g.text(160, 487, "WL  向右选行", 24, TEAL)
    g.text(160, 528, "BL  下接外围", 24, BLUE)
    # Alternate accesses. N and F are not two selected rows in one cycle.
    for x, y, name, color in [(395, 275, "N", near), (1012, 94, "F", far)]:
        active = (name == "N" and phase == 0) or (name == "F" and phase != 0)
        if active:
            _walk(g, 297, y, x - 14, y, color, p)
            _walk(g, x, y + 15, x, 326, color, p)
        else:
            g.arrow(297, y, x - 14, y, color, 3)
            g.arrow(x, y + 15, x, 326, color, 3)
        g.dot(x, y, 14, color)
        g.dot(x, y, 6, BG)
        if name == "N":
            g.text(x + 26, y, "N  近端", 27, color, "lm", True)
        else:
            g.text(x - 24, y + 32, "F  远端", 27, color, "rm", True)
    g.text(345, 127, "近 WL · 远 BL", 24, SUB, "lm")
    g.text(974, 275, "远 WL · 近 BL", 24, SUB, "rm")
    g.rect(506, 150, 911, 224, BG, GRID, 2, 6)
    g.text(708, 171, "数据核心   64 × 128", 26, INK, bold=True)
    g.text(708, 205, "N / F 为两次候选访问", 24, SUB)
    for i, name in enumerate(["预充与均衡", "列复用开关", "感应放大器   SA", "写驱动器   WD", "写掩码逻辑"]):
        y = 325 + i * 37
        col = TEAL if phase == 1 else SUB
        _box(g, 320, y, 1090, y + 33, name, col, PANEL, 24)
    _box(g, 320, 520, 1090, 569, "列地址 · 写数据 · 写掩码寄存器",
         TEAL if phase == 2 else SUB)


def _array(g, s, phase, p):
    if s.get("ch") == 1 and "75" not in s.get("formula", ""):
        _floor(g, s, phase, p)
        return
    write = s.get("focus") == "write"
    # Cropped core windows around the two worked examples.
    addr, bit = (75, 5) if s.get("ch") == 1 else (173, 19)
    row, way = divmod(addr, 4)
    if write:
        row, way, bit = 12, 1, 0
    ncol = 12 if write else 8
    left, top, cw, rh = 252, 104, 816 // ncol, 56
    right, bottom = left + ncol * cw, top + 5 * rh
    mid = top + 2 * rh + rh // 2
    g.text(31, 31, "半选示意  /  局部放大" if write else f"字地址  {addr}    ·    数据位  D[{bit}]",
           29, INK, "lm", True)
    g.text(1074, 31, f"行  {row}     组内选择  {way}", 26, TEAL, "rm", True)
    g.text(212, 80, "列号", 24, SUB, "rm")
    _grid(g, left, top, right, bottom, ncol, 5)
    g.rect(left, mid - 27, right, mid + 27, AMBER if write else STEEL)
    for j in range(ncol):
        x = left + j * cw + cw // 2
        chosen = j % 4 == way
        color = (TEAL if write or j < 4 else BLUE) if chosen else GOLD if write else EDGE
        g.text(x, 80, str(bit * 4 + j), 24, color if chosen else SUB, bold=chosen)
        if j and j % 4 == 0:
            g.line([(left + j * cw, top), (left + j * cw, bottom)], EDGE, 4)
        if chosen and (phase != 0 or write):
            g.line([(x, top), (x, mid - 12)], color, 3)
            if write:
                _walk(g, x, bottom + 21, x, mid + 14, color, p)
            else:
                _walk(g, x, mid + 14, x, bottom + 21, color, p)
        else:
            g.line([(x, top), (x, bottom)], EDGE if not chosen else TEAL, 2)
    for j in range(5):
        y = top + j * rh + rh // 2
        g.text(220, y, str(row + 2 - j), 24, TEAL if j == 2 else SUB, "rm")
    _box(g, 22, 174, 148, 304, "行译码", TEAL if phase == 0 else SUB)
    g.line([(148, mid + 19), (236, mid + 19), (236, mid), (left, mid)], TEAL, 4)
    g.line([(left, mid), (right, mid)], GOLD if write else TEAL, 3)
    for j in range(ncol):
        x = left + j * cw + cw // 2
        chosen = j % 4 == way
        if chosen:
            g.dot(x, mid, 16, TEAL if write or j < 4 else BLUE)
            g.dot(x, mid, 7, BG)
        elif write:
            g.dot(x, mid, 10, GOLD)
    for i in range(ncol // 4):
        x0, x1 = left + i * cw * 4 + 4, left + (i + 1) * cw * 4 - 4
        x = (x0 + x1) // 2
        col = TEAL if write or i == 0 else BLUE
        _box(g, x0, 407, x1, 452, f"4 : 1    D[{bit + i}]", col)
        if write:
            g.arrow(x, 483, x, 452, col, 3)
        else:
            g.arrow(x, 452, x, 483, col, 3)
        g.text(x, 503, "写驱动" if write else "感放", 25, col)
    if write:
        g.dot(220, 552, 10, TEAL)
        g.text(245, 552, "选中写入", 26, TEAL, "lm")
        g.dot(548, 552, 10, GOLD)
        g.text(570, 552, "同一行的未选列也接通访问管", 25, GOLD, "lm")
    else:
        g.text(560, 550, f"{addr} = 4 × {row} + {way}     ·     {bit * 4 + way} = 4 × {bit} + {way}",
               28, TEAL if phase == 2 else INK, bold=True)


def _mux(g, s, phase, p):
    write = s.get("focus") == "write"
    col = GOLD if write else TEAL
    g.text(451, 24, "一组四对位线   /   选择编号 2", 26, INK, bold=True)
    for i, cx in enumerate((112, 326, 540, 754)):
        selected = i == 2
        c = col if selected else EDGE
        for dx, name, rail in [(-54, "BL", 288), (54, "BR", 333)]:
            x = cx + dx
            g.text(x, 67, name, 24, c, bold=selected)
            g.line([(x, 86), (x, 173)], c, 3)
            g.line([(x, 215), (x, rail)], c, 3)
            # Two switch contacts share a single column-select line.
            g.dot(x, 173, 5, c)
            g.dot(x, 215, 5, c)
            g.line([(x, 215), (x if selected else x + 22, 173)], c, 4)
            if selected:
                if write:
                    _walk(g, x, rail - 9, x, 147, c, p)
                else:
                    _walk(g, x, 147, x, rail - 9, c, p)
        _box(g, cx - 84, 92, cx + 84, 137, "预充 / 均衡", SUB, PANEL, 24)
        g.text(cx, 246, f"S{i}", 25, c, bold=selected)
    for y, name in [(288, "BL_out"), (333, "BR_out")]:
        g.line([(38, y), (860, y)], col, 4)
        g.text(889, y, name, 26, col, "lm", True)
        for x in (112, 326, 540, 754):
            g.dot(x + (-54 if y == 288 else 54), y, 6, col)
    # SA and WD are parallel loads on one differential bus, never series.
    for cx, name, enabled in [(245, "感放  SA", not write), (694, "写驱动  WD", write)]:
        c = col if enabled else EDGE
        for x, y in [(cx - 63, 288), (cx + 63, 333)]:
            g.dot(x, y, 6, col)
            g.line([(x, y), (x, 413)], c, 3)
            if enabled:
                if write:
                    _walk(g, x, 408, x, 344, c, p)
                else:
                    _walk(g, x, 344, x, 408, c, p)
        _box(g, cx - 139, 413, cx + 139, 478, name, c, AMBER if write and enabled else STEEL if enabled else PANEL, 28)
        if enabled:
            if write:
                g.arrow(cx, 526, cx, 479, col, 4)
            else:
                g.arrow(cx, 479, cx, 526, col, 4)
            g.text(cx, 552, "DIN = 0" if write else "DOUT", 26, col, bold=True)
        else:
            g.text(cx, 515, "禁止再生" if write else "输出高阻", 24, SUB)
    g.text(979, 105, "阵列侧", 25, SUB)
    g.text(979, 161, "列选择", 26, INK)
    _box(g, 896, 191, 1062, 240, "S2 = 1", col, PANEL, 26)
    g.text(980, 420, "共用线对", 25, SUB)
    g.text(980, 461, "并联连接", 25, col if phase == 2 else INK)
    if not write and phase == 2:
        g.dot(182, 399, 7, TEAL)
        g.dot(308, 399, 7, TEAL)


def _rbl(g, phase, p):
    a, b, c = [TEAL if phase == n else BLUE for n in range(3)]
    _box(g, 148, 12, 330, 71, "行译码", SUB)
    g.text(72, 40, "行地址", 24, SUB)
    g.arrow(113, 40, 148, 40, SUB, 3)
    g.arrow(238, 71, 238, 130, SUB, 3)
    _box(g, 148, 130, 330, 197, "普通字线驱动", SUB, PANEL, 24)
    _box(g, 148, 334, 330, 401, "副本专用驱动", a, PANEL, 24)
    _box(g, 12, 236, 139, 289, "wl_en", a)
    g.line([(76, 236), (76, 163)], a, 3)
    g.arrow(76, 163, 148, 163, a, 3)
    g.line([(76, 289), (76, 368)], a, 3)
    g.arrow(76, 368, 148, 368, a, 3)
    _grid(g, 522, 62, 1084, 300, 12, 6)
    g.text(804, 31, "普通数据列", 26, INK, bold=True)
    g.text(436, 31, "副本列", 26, GOLD, bold=True)
    g.rect(386, 62, 486, 409, AMBER, GOLD, 2, 5)
    g.rect(521, 329, 1084, 409, PANEL, EDGE, 2, 5)
    g.arrow(330, 163, 1060, 163, SUB, 3)
    g.text(791, 127, "普通字线也进入副本列", 25, INK)
    _walk(g, 330, 368, 1060, 368, a, p)
    g.text(792, 274, "数据位线各自连接读写外围", 24, SUB)
    g.text(804, 350, "副本字线", 25, a, bold=True)
    g.line([(436, 65), (436, 412)], GOLD, 4)
    for y in (91, 128, 163, 201, 239, 277, 368):
        g.rect(422, y - 12, 450, y + 12, GOLD if y in (163, 368) else AMBER, GOLD, 2, 3)
    g.text(310, 456, "副本位线", 27, GOLD, "rm", True)
    g.text(310, 493, "RBL", 26, GOLD, "rm", True)
    _walk(g, 436, 410, 436, 486, GOLD if phase != 1 else b, p)
    g.arrow(436, 486, 519, 486, GOLD, 4)
    _box(g, 520, 445, 790, 524, "奇数级反相延迟链", c, PANEL, 26)
    _walk(g, 790, 486, 899, 486, c, p)
    _box(g, 900, 445, 1079, 524, "反馈  R", c, STEEL, 27)
    g.text(792, 552, "RBL 放电后，R 延迟升高", 24, INK)


def paint(g, s, phase, p):
    kind = s.get("kind")
    if kind == "array":
        _array(g, s, phase, p)
    elif kind == "floor":
        _floor(g, s, phase, p)
    elif kind == "mux":
        _mux(g, s, phase, p)
    elif kind == "rbl":
        _rbl(g, phase, p)
