"""Synchronous interface, 1RW controller and local read timing in teaching units."""
import json
from pathlib import Path

_DATA = json.loads((Path(__file__).resolve().parents[2] / "study/results/timing_events.json").read_text("utf-8"))
M = _DATA["model"]
C, CLK, PATHS = M["controller"], M["clock"], M["paths"]
N, F = PATHS["N"], PATHS["F"]
SETUP = M["read_budget"]["sa_setup"]
UNCERT = M["read_budget"]["uncertainty"]
GUARD = SETUP + UNCERT
END = CLK["deadline"]
BG, INK, SUB, GRID = "#0c2033", "#f4f8ff", "#9fb9cc", "#294962"
BLUE, GOLD, TEAL, RED, VIOLET = "#77baff", "#ffb267", "#57ebcf", "#ff767e", "#c5a8ff"
DEEP, COOL, WARM, PASS, BAD = "#152f47", "#184267", "#503728", "#13483f", "#592937"


def _axis(start, end, left=185, right=1076):
    return lambda t: round(left + (right - left) * (t - start) / (end - start))


def _dash(g, x, y1, y2, col=GRID, width=2):
    for y in range(y1, y2, 15):
        g.line([(x, y), (x, min(y+8, y2))], col, width)


def _key(g, text):
    g.text(27, 27, text, 27, INK, "lm", True)
    g.text(1092, 27, "示意时间  /  u", 24, SUB, "rm")


def _caption(g, line, color=INK):
    g.line([(28, 508), (1092, 508)], GRID, 2)
    g.text(560, 547, line, 27, color, bold=True, maxw=1050)


def _rail(g, x, y, lo, hi, spans, color, invert=False, height=16, width=4):
    """Draw active spans. Clip the steady-state continuation at the left edge."""
    level = -height if invert else height
    path = [(x(lo), y + level)]
    for a, b in spans:
        if a >= hi or b <= lo:
            continue
        if a > lo:
            path.extend([(x(a)-2, y + level), (x(a)+2, y - level)])
        else:
            path[0] = (x(lo), y - level)
        if b < hi:
            path.extend([(x(b)-2, y - level), (x(b)+2, y + level)])
        else:
            path.append((x(hi), y - level))
    if path[-1][0] < x(hi):
        path.append((x(hi), y + level))
    g.line(path, color, width)


def _bus(g, x0, x1, y, caption, color):
    g.line([(x0, y), (x0 + 12, y-22), (x1-12, y-22), (x1, y),
            (x1-12, y+22), (x0+12, y+22), (x0, y)], color, 3)
    if caption:
        g.text((x0+x1)//2, y, caption, 24, color, bold=True, maxw=x1-x0-30)


def _wave(g, s, phase, p):
    g.text(27, 28, "同步读示例  /  行为模型", 27, INK, "lm", True)
    g.text(1090, 28, "相对时刻示意", 24, SUB, "rm")
    x = _axis(-28, 108)
    for t, txt, col in [(0, "采样请求", TEAL), (50, "发起读出", GOLD), (100, "下一拍", SUB)]:
        g.text(x(t), 80, txt, 24, col, bold=True)
        _dash(g, x(t), 99, 490, col)
    for label, y in [("CLK", 130), ("csb", 201), ("web", 270), ("ADDR", 348), ("DOUT", 443)]:
        g.text(30, y, label, 26, INK, "lm", True)
    g.rect(x(-6), 167, x(6), 380, "#1a4648" if phase == 1 else DEEP)
    _dash(g, x(0), 167, 380, TEAL)
    _rail(g, x, 130, -28, 108, [(0, 50), (100, 108)], INK)
    _rail(g, x, 201, -28, 108, [(-14, 82)], TEAL, True)
    _rail(g, x, 270, -28, 108, [(-14, 82)], BLUE)
    g.text(x(24), 193, "0  选中", 24, TEAL)
    g.text(x(24), 277, "1  读", 24, BLUE)
    _bus(g, x(-28), x(-14), 348, "", SUB)
    _bus(g, x(-14), x(82), 348, "地址 A", BLUE)
    _bus(g, x(82), x(108), 348, "", SUB)
    _bus(g, x(-28), x(5), 443, "前值", SUB)
    _bus(g, x(5), x(65), 443, "X   未知", GOLD)
    _bus(g, x(65), x(105), 443, "存储字 D[A]", TEAL)
    g.dot(x(50), 130, 7, GOLD)
    g.dot(x(0), 130, 7, TEAL)
    g.dot(x(65), 443, 7, TEAL)
    g.line([(x(50), 391), (x(65), 391)], GOLD, 3)
    g.text(x(65) + 12, 391, "DELAY", 24, GOLD, "lm")
    g.dot(x(-28 + p * 136), 495, 5, TEAL)
    _caption(g, ["csb 低有效    ·    web 为 1 读，为 0 写", "采样沿前后，地址和控制信号都要稳定",
                 "等待读数据有效，跳过行为模型中的未知区间"][phase])


def _ctrl(g, s, phase, p):
    x = _axis(0, 225, 215, 1081)
    focus = s.get("focus")
    stale = "清零" in s.get("title", "")
    c = C["precharge_low"][0]
    r = C["R_high"][1][0]
    if stale:
        labels = ["正常周期作对照  ·  检查高电平是否足够", "若旧 R = 1，读使能可能过早出现",
                  "若旧 R = 1，写驱动可能被抑制"]
        highlights = [(0, 100), (100, 167), (100, 172)]
    elif focus == "precharge":
        labels = ["连续访问的初态  ·  上一拍已使 R 升高", "预充低有效  ·  副本位线随之充高",
                  "反馈 R 下降后，预充脉冲结束"]
        highlights = [(0, 30), (30, 63), (63, 100)]
    elif focus == "write":
        labels = ["低半周期启动选中字线和副本字线", "读操作  ·  R 上升后发出 s_en",
                  "写操作  ·  R 上升后撤销 w_en，WL 仍有效"]
        highlights = [(100, 150), (r, 207), (r, 212)]
    else:
        labels = ["上升沿采样  ·  初态继承上一拍", "高半周期准备预充和译码", "低半周期访问  ·  读写分两次示意"]
        highlights = [(0, 30), (0, 100), (100, 200)]
    _key(g, "默认 1RW  /  正常连续访问，读写分开叠示")
    a, b = highlights[phase]
    g.rect(x(a), 87, x(b), 497, DEEP)
    for t in (0, 50, 100, 150, 200):
        g.text(x(t), 65, str(t), 24, SUB)
        _dash(g, x(t), 86, 496, SUB if t in (100, 200) else GRID)
    rows = [("CLK", [(0, 100), (200, 225)], INK),
            ("p_en_bar", C["precharge_low"], TEAL),
            ("wl_en", C["wl_high"], BLUE),
            ("RBL", C["rbl_high"], GOLD),
            ("R", C["R_high"], VIOLET),
            ("s_en   读", C["sen_high_read"], BLUE),
            ("w_en   写", C["wen_high_write"], GOLD)]
    for j, (name, spans, col) in enumerate(rows):
        y = 110 + j*60
        g.text(30, y, name, 26, col, "lm", True)
        _rail(g, x, y, -8 if j == 0 else 0, 225, spans, col, j == 1, 15)
    g.text(x(sum(c)/2), 159, "预充", 24, TEAL, bold=True)
    for t, y, col in [(c[0],170,TEAL), (c[1],170,TEAL), (r,350,VIOLET),
                       (C["sen_high_read"][1][0],410,BLUE), (C["wen_high_write"][0][1],470,GOLD)]:
        g.dot(x(t), y, 5, col)
    g.line([(x(r),350), (x(C["sen_high_read"][1][0]),410),
            (x(C["wen_high_write"][0][1]),470)], VIOLET, 2)
    g.dot(x(a+(b-a)*((p*3)%1)), 86, 6, INK)
    _caption(g, labels[phase], RED if stale and phase > 0 else INK)


def _readpath(g, s, phase, p):
    _key(g, "共同参考  /  时钟上升沿为 0，局部放大")
    x = _axis(92, 199, 213, 1081)
    for t in [100,120,140,160,180]:
        g.text(x(t), 68, str(t), 24, SUB)
        _dash(g, x(t), 88, 496)
    wl, sa = C["wl_high"][1][0], C["sen_high_read"][1][0]
    edges = [("CLK", CLK["fall"][0], INK), ("wl_en", wl, TEAL),
             ("N  单元 WL", N["wl_high"][1][0], BLUE),
             ("F  单元 WL", F["wl_high"][1][0], GOLD),
             ("s_en", sa, TEAL), ("N  本地 SAE", N["sae_high"][1][0], BLUE),
             ("F  本地 SAE", F["sae_high"][1][0], GOLD)]
    for idx, (name,t,col) in enumerate(edges):
        y = 108 + 60 * idx
        active = idx <= 1 if phase == 0 else idx in ((2,5) if phase == 1 else (3,6))
        if active:
            g.rect(15, y-26, 1090, y+26, DEEP)
        g.text(29,y,name,25,col,"lm",True)
        _rail(g,x,y,92,199,[(t,199)],col,idx==0,15,5 if active else 3)
        g.dot(x(t),y,6,col)
        g.text(x(t)+14, y+(9 if idx else -9), str(t),24,col,"lm",True)
        if idx in (2,3,5,6):
            ref = wl if idx < 4 else sa
            _dash(g,x(ref),y-24,y+23,TEAL,2)
            g.line([(x(ref),y-12),(x(t)-5,y-12)], col, 3)
            g.text(x(ref)-14,y-9,f"+{t-ref} u",24,col,"rm",True)
    g.dot(x(92+107*p),492,5,TEAL)
    _caption(g, ["共同发令  ·  wl_en 在 112，s_en 在 171",
                 "近端分发  ·  WL 延迟 6 u，SAE 延迟 4 u",
                 "远端分发  ·  WL 延迟 18 u，SAE 延迟 10 u"][phase])


def _diff(g, s, phase, p):
    _key(g, "列开关之后  /  正向输入差分 ÷ 所需差分")
    x = _axis(115, 186, 116, 1071)
    y = lambda v: round(429-185*v)
    for value in [0, 0.5, 1, 1.5]:
        g.text(85, y(value), str(value), 24, TEAL if value == 1 else SUB, "rm")
        if value != 1:
            g.line([(116,y(value)),(1071,y(value))],GRID,2)
        else:
            for i in range(116,1069,19):
                g.line([(i,y(value)),(i+9,y(value))],TEAL,3)
    g.text(122,y(1)-24,"需求 = 1",24,TEAL,"lm",True)
    for t in [120,130,140,150,160,170,180]:
        g.text(x(t),467,str(t),24,SUB)
    for tag,path,col in [("N",N,BLUE),("F",F,GOLD)]:
        start, ready, enable = path["read_diff_start"], path["read_ready"], path["sae_high"][1][0]
        pts = [(115,0),(start,0),((start+ready)/2,0.52),(ready,1),(enable,1.72)]
        _dash(g,x(ready),y(1),y(0),col,2)
        g.line([(x(t), y(v)) for t,v in pts],col,5)
        g.dot(x(ready),y(1),8,col)
        g.text(x(ready)-8,y(1)-32,f"{tag}  {ready}",25,col,"rm",True)
        g.dot(x(enable),y(1.72),6,col)
        tt = 115 + 68*p
        for (t0,v0),(t1,v1) in zip(pts,pts[1:]):
            if t0 <= tt < t1:
                g.dot(x(tt),y(v0+(v1-v0)*(tt-t0)/(t1-t0)),7,INK)
                break
    g.text(151,82,"读 0   BR − BL",25,INK,"lm",True)
    g.text(424,82,"读 1   BL − BR",25,INK,"lm",True)
    g.text(711,82,"N 近",24,BLUE,"lm",True)
    g.text(810,82,"F 远",24,GOLD,"lm",True)
    _caption(g, ["差分按预期数据极性取正，保留错误方向", "以感放输入为准  ·  归一化值 1 不代表一伏",
                 "近端 145，远端 161  ·  数据就绪相差 16 u"][phase])


def _bar(g, x, a, b, y, col, fill, text=None, high=22):
    g.rect(x(a),y-high,x(b),y+high,fill,col,2,3)
    if text:
        g.text((x(a)+x(b))//2,y,text,25,col,bold=True,maxw=x(b)-x(a)-6)


def _readbudget(g, s, phase, p):
    _key(g, "从差分就绪到本地使能  /  两个独立访问")
    x = _axis(140,185,176,1071)
    for t in [140,150,160,170,180]:
        _dash(g,x(t),95,416)
        g.text(x(t),70,str(t),24,SUB)
    for tag,path,col,y in [("N",N,BLUE,173),("F",F,GOLD,349)]:
        a, b = path["read_ready"], path["sae_high"][1][0]
        g.text(29,y,f"{tag}  {'近端' if tag=='N' else '远端'}",27,col,"lm",True)
        g.text(x(a),y-52,f"就绪 {a}",24,col,bold=True)
        g.text(x(b),y-52,f"SAE {b}",24,col,bold=True)
        if phase == 0:
            _bar(g,x,a,b,y,col,COOL if tag=="N" else WARM,f"原始间隔  {b-a} u")
        else:
            _bar(g,x,a,a+SETUP,y,VIOLET,"#382d55",str(SETUP))
            _bar(g,x,a+SETUP,a+GUARD,y,INK,"#344356",str(UNCERT))
            _bar(g,x,a+GUARD,b,y,TEAL,PASS,f"净裕量  {b-a-GUARD} u")
        expr = f"{b} − {a} = {b-a} u" if phase == 0 else f"{b} − {a} − {GUARD} = {b-a-GUARD} u"
        g.text((x(a)+x(b))//2,y+55,expr,25,col,bold=True)
        g.dot(x(a + (b-a)*((p*3)%1)),y+24,5,INK)
    g.text(555,468,"示例预算    建立 4 u   +   不确定性 2 u",25,VIOLET,bold=True)
    _caption(g, ["近端原始间隔 30 u，远端只有 20 u", "感放建立和不确定性合计占去 6 u",
                 "数据晚 16 u，使能只晚 6 u  ·  净裕量减少 10 u"][phase])


def _deadline(g,s,phase,p):
    _key(g, "从本地感放使能到有效输出")
    x = _axis(158,202,166,1082)
    g.text(x(END), 76, f"截止 {END}", 24, INK, bold=True)
    _dash(g,x(END),96,300,INK,2)
    for label,path,col,y in [("N  近端",N,BLUE,137),("F  远端",F,GOLD,254)]:
        start = path["sae_high"][1][0]
        valid = path["dout_valid"]
        g.text(28,y,label,26,col,"lm",True)
        g.text(x(start),y-47,f"SAE {start}",24,col,bold=True)
        _bar(g,x,start,valid,y,col,COOL if path is N else WARM,f"输出路径 {valid-start}")
        _bar(g,x,valid,END,y,TEAL,PASS,f"+{END-valid} u")
        g.text(x(valid),y+45,f"有效 {valid}",24,col,bold=True)
        g.dot(x(start+(END-start)*((p*3)%1)),y+23,5,INK)
    g.line([(28,321),(1090,321)],GRID,2)
    low, now = F["read_ready"]+GUARD, F["sae_high"][1][0]
    high = END-(F["dout_valid"]-now)
    g.text(29,403,"F  允许开启区间",25,GOLD,"lm",True)
    _bar(g,x,low,high,405,TEAL,PASS)
    g.line([(x(now),370),(x(now),438)],GOLD,5)
    g.text(x(now),351,f"原使能 {now}",24,GOLD,bold=True)
    g.text(x(low),459,f"最早 {low}",24,TEAL,bold=True)
    g.text(x(high),459,f"最晚 {high}",24,TEAL,bold=True)
    g.text((x(now)+x(low))//2,405,f"早侧 {now-low} u",24,TEAL,bold=True)
    g.text((x(now)+x(high))//2,405,f"{high-now} u",24,TEAL,bold=True)
    _caption(g, ["最早开启  ·  161 + 6 = 167", "固定输出路径为 12 u，最晚开启为 198 − 12 = 186",
                 "远端 SAE 在 181  ·  提前最多 14 u，推迟最多 5 u"][phase])


def _failread(g,s,phase,p):
    _key(g, "远端反例  /  只让数据再晚 15 u")
    x = _axis(175,188,208,1064)
    ready = F["read_ready"]+15
    old = F["sae_high"][1][0]
    new = old+3
    earliest = ready + GUARD
    delay = F["dout_valid"] - old
    latest = END-delay
    g.text(550,82,f"数据就绪   {F['read_ready']} → {ready}        允许使能   {earliest} 至 {latest}",27,GOLD,bold=True)
    for t in [176,178,180,182,184,186,188]:
        g.text(x(t),133,str(t),24,SUB)
        _dash(g,x(t),153,438,TEAL if t in (earliest,latest) else GRID)
    g.text(31,197,"新约束",25,INK,"lm",True)
    _bar(g,x,ready,earliest,197,VIOLET,"#382d55",f"建立与不确定性  {GUARD} u")
    _bar(g,x,earliest,latest,197,TEAL,PASS,"可用窗口")
    g.text(31,300,"原使能",25,RED,"lm",True)
    _bar(g,x,old,earliest,300,RED,BAD,"−1")
    g.text(x(old)-19,300,f"SAE {old}",25,RED,"rm",True)
    g.text(x(earliest)+19,300,"过早，读错风险",25,RED,"lm",True)
    g.line([(x(old),269),(x(old),331)],RED,5)
    if phase == 2:
        g.text(31,408,"尝试后调",25,TEAL,"lm",True)
        g.text(x(earliest)-16,408,f"SAE {new}",25,GOLD,"rm",True)
        _bar(g,x,earliest,new,408,TEAL,PASS,"早 2 u")
        _bar(g,x,new,latest,408,TEAL,PASS,"晚 2 u")
        g.line([(x(new),377),(x(new),438)],GOLD,5)
        g.text(558,470,f"输出有效 {new} + {delay} = {new+delay}     ·     截止 {END}",25,INK,bold=True)
    else:
        g.text(553,410,"181 − 176 − 6 = −1 u",32,RED,bold=True)
    g.dot(x(ready+(latest-ready)*p),154,5,INK)
    _caption(g, ["最早安全时刻推迟到 182，原使能仍在 181",
                 "预算不满足  ·  实际判决结果还需瞬态和失配验证",
                 "仅局部使能后调 3 u 的假设  ·  仍需重新验证"][phase],RED if phase==1 else INK)


_SCENES = {"wave":_wave, "ctrl":_ctrl, "readpath":_readpath, "diff":_diff,
           "readbudget":_readbudget, "deadline":_deadline, "failread":_failread}


def paint(g,s,phase,p):
    diagram = _SCENES.get(s["kind"])
    if diagram:
        diagram(g,s,phase,p)
