"""Chapter 10. Local write timing, using the repository's teaching model."""
import json
from math import exp
from pathlib import Path


_EVENTS = json.loads((Path(__file__).resolve().parents[2] /
                     "study/results/timing_events.json").read_text(encoding="utf-8"))
MODEL = _EVENTS["model"]
CTRL, PATH, MET = MODEL["controller"], MODEL["paths"], _EVENTS["metrics"]
N, F = PATH["N"], PATH["F"]
WHITE, MUTED, RULE, GRID = "#f4f8ff", "#9fb9cc", "#648199", "#1b3951"
NEAR, FAR, OK, BAD = "#77baff", "#ffb267", "#57ebcf", "#ff8488"
COLORS = {"N": NEAR, "F": FAR}
TINT = {NEAR: "#1a4265", FAR: "#4e3628", OK: "#124640", BAD: "#552c3b", WHITE: "#284458"}


def _txt(g, x, y, label, c=WHITE, size=26, anchor="mm", maxw=None, bold=True):
    g.text(x, y, str(label), size, c, anchor=anchor, maxw=maxw, bold=bold)


def _title(g, name, detail="教学时间  /  u"):
    _txt(g, 26, 32, name, WHITE, 31, "lm", 760)
    _txt(g, 1090, 32, detail, MUTED, 24, "rm", 290)


def _bottom(g, label, c=WHITE):
    g.rect(21, 515, 1099, 574, TINT[c], r=12)
    _txt(g, 560, 544, label, c, 27, maxw=1044)


def _scale(start, stop, x0=228, x1=1040):
    return lambda t: round(x0 + (x1 - x0) * (t - start) / (stop - start))


def _axis(g, x, ticks, top=98, bottom=490):
    g.arrow(x(ticks[0]) - 8, top, x(ticks[-1]) + 44, top, RULE, 3)
    for t in ticks:
        g.line([(x(t), top + 1), (x(t), bottom)], GRID, 2)
        g.line([(x(t), top - 6), (x(t), top + 6)], RULE, 2)
        _txt(g, x(t), top - 23, t, MUTED, 24, bold=False)


def _dashed(g, x, y0, y1, c):
    for y in range(y0, y1, 13):
        g.line([(x, y), (x, min(y1, y + 7))], c, 3)


def _span(g, x, y, pair, color, label, height=42, strong=True):
    a, b = map(x, pair)
    g.rect(a, y - height // 2, b, y + height // 2, TINT[color],
           color if strong else RULE, 4 if strong else 2, r=5)
    _txt(g, (a + b) // 2, y, label, color if strong else WHITE, 25, maxw=b - a - 12)


def _pulse(g, x, y, pair, color, a, b, label, strong=True):
    l, r = map(x, pair)
    lo, hi = y + 19, y - 19
    g.line([(x(a), lo), (l, lo), (l, hi), (r, hi), (r, lo), (x(b), lo)],
           color, 5 if strong else 3)
    _txt(g, (l+r)//2, y+5, label, color if strong else MUTED, 25)


def _dim(g, x0, x1, y, label, c=OK, height=12):
    g.line([(x0, y), (x1, y)], c, 3)
    for end in (x0, x1):
        g.line([(end, y-height), (end, y+height)], c, 4)
    _txt(g, (x0+x1)//2, y-23, label, c, 25)


def _writepath(g, phase, p):
    _title(g, "写 0   ·   数据有效，目标字节允许写入")
    x = _scale(100, 190)
    _axis(g, x, range(100, 191, 10))
    ref = CTRL["wen_high_write"][0]
    for t in ref:
        _dashed(g, x(t), 118, 195, RULE)
        _dashed(g, x(t), 232, 348, RULE)
    pairs = [("控制器 w_en", ref, WHITE), ("N  本地 WEN", N["wen_local_high"][0], NEAR),
             ("F  本地 WEN", F["wen_local_high"][0], FAR)]
    for i, (label, pair, color) in enumerate(pairs):
        y = 146 + i * 82
        _txt(g, 26, y, label, color, 25, "lm")
        a, b = pair
        _pulse(g, x, y, pair, color, 100, 190, f"{a} – {b}     /     高电平 {b-a} u",
               (phase == 0) == (i == 0))
        if i:
            _txt(g, x(a)-8, y-16, f"+{a-ref[0]}", color, 24, "rm")
            _txt(g, x(b)+8, y-16, f"+{b-ref[1]}", color, 24, "lm")
    g.line([(24, 354), (1082, 354)], RULE, 2)
    for i, tag in enumerate("NF"):
        y, c = 398 + i*72, COLORS[tag]
        a, b = PATH[tag]["write_support"]
        _txt(g, 26, y, tag+"  写支持", c, 25, "lm")
        _span(g, x, y, (a, b), c, f"{a} – {b}     /     条件成立 {b-a} u", strong=phase == 2)
    _bottom(g, ("控制器使能持续 64 u，点线标出它的两个边沿",
                "同一信号的分发延迟   ·   N 两沿各晚 4 u，F 两沿各晚 10 u",
                "两个使能脉冲同宽，单元端的写支持却相差 4 u")[phase])


def _support(g, phase, p):
    _title(g, "单元端的电平，与保证写入的条件", "电压示意  /  时间 u")
    x = _scale(100, 190)
    _axis(g, x, range(100, 191, 10), bottom=490)
    _txt(g, 26, 146, "F  右位线 BR", FAR, 25, "lm")
    _txt(g, 26, 229, "F  左位线 BL", FAR, 25, "lm")
    # The voltage sketch is illustrative, not extracted data. In particular
    # the low line does not jump high as soon as the driver is switched off.
    low = lambda t: 156 + 83 / (1 + exp(-(t-121)/1.8)) - 12 / (1 + exp(-(t-186)/1.4))
    high = lambda t: 135 + 5 * exp(-((t-122)/4)**2)
    for curve, active in ((low, phase == 0), (high, phase == 1)):
        g.line([(x(t/4), round(curve(t/4))) for t in range(400, 761)], FAR, 5 if active else 3)
    _txt(g, x(154), 185, "写 0   /   放电需要时间", MUTED, 24)
    for i, tag in enumerate("NF"):
        y = 322 + i * 118
        d = PATH[tag]
        c = COLORS[tag]
        w0,w1 = d["wen_local_high"][0]
        s0,s1 = d["write_support"]
        _txt(g, 26, y-12, tag+"  写支持", c, 26, "lm")
        _txt(g, 26, y+20, f"{s0} – {s1}", MUTED, 24, "lm", bold=False)
        _span(g, x, y, (s0,s1), c, f"写入条件成立     {s1-s0} u")
        g.line([(x(w0), y-39), (x(w1), y-39)], c, 3)
        g.line([(x(w0), y-48), (x(w0), y-30)], c, 3)
        _txt(g, x(w0)-9, y-39, f"开 {w0}", c, 24, "rm")
        g.line([(x(w1), y-47), (x(w1), y+19)], OK, 3)
        _txt(g, x(w1)+12, y-39, f"关 {w1}", OK, 24, "lm")
        _txt(g, x(s1)+9, y+8, f"+{s1-w1} u", OK, 24, "lm")
        _txt(g, x(s0)-10, y+5, f"+{s0-w0} u", c, 24, "rm")
    _bottom(g, ("驱动器开启后，近端再等 4 u，远端再等 8 u",
                "线段表示本地 WEN，色带表示单元端写支持",
                "释放后的 1 u 为教学假设，需按实际负载和波形标定")[phase], OK if phase == 2 else WHITE)


def _overlap(g, phase, p):
    _title(g, "单元处的字线和写支持，必须同时有效")
    x = _scale(100, 240)
    _axis(g, x, range(100, 241, 20))
    for i, tag in enumerate("NF"):
        y, d, m, c = 140 + i*198, PATH[tag], MET[tag], COLORS[tag]
        a,b = m["write_start"], m["write_end"]
        g.rect(x(a), y-29, x(b), y+142, "#11343f", r=4)
        for j,(name,pair) in enumerate((("单元 WL",d["wl_high"][-1]),("写支持",d["write_support"]))):
            _txt(g, 26, y+56*j, tag+"  "+name, c, 25, "lm")
            _span(g, x, y+56*j, pair, c, f"{pair[0]} – {pair[1]}", 38, strong=False)
        for k, edge in enumerate((a,b)):
            c_edge = OK if phase == 2 or k == phase else RULE
            if not k:
                _dashed(g, x(edge), y-29, y+141, c_edge)
            else:
                # Keep the end guide away from the WL label.
                _dashed(g, x(edge), y-29, y-18, c_edge)
                _dashed(g, x(edge), y+19, y+141, c_edge)
        _txt(g, 26, y+114, "交集", OK, 25, "lm")
        _span(g, x, y+114, (a,b), OK, f"{a} – {b}   /   {b-a} u", 42)
        _txt(g, x(b)+16, y+114, f"{b} − {a} = {b-a}", OK, 25, "lm")
    g.line([(25, 293), (1080, 293)], RULE, 2)
    _bottom(g, ("等到最后一个条件成立   ·   近端从 118 开始，远端从 130 开始",
                "第一个条件消失就结束   ·   近端止于 177，远端止于 183",
                "远端有效时间 53 u   ·   直接使用控制器脉宽会高估 11 u")[phase])


def _writebudget(g, phase, p):
    _title(g, "相同写支持，改变远端字线开启时刻")
    x = _scale(110, 190)
    _axis(g, x, range(110, 191, 10))
    for i,(tag,shift) in enumerate((("N",0),("F",0),("F",11))):
        y, c = 150 + i*134, COLORS[tag]
        m = MET[tag]
        a, b, need = m["write_start"]+shift, m["write_end"], PATH[tag]["write_required"]
        margin=b-a-need
        _txt(g, 26, y, ["N  原始","F  原始","F  字线晚开"][i], c, 26, "lm")
        _txt(g, 26, y+46, f"{a} – {b}", MUTED, 24, "lm")
        _span(g, x, y, (a, min(b,a+need)), c, f"临界需求   {need} u" if margin>=0 else f"可用 {b-a} u   /   需 {need} u",
              48, strong=phase == 0 or i == 2)
        if margin > 0:
            _span(g, x, y, (a+need,b), OK, f"+{margin}", 48, strong=phase == 1)
        else:
            g.rect(x(b), y-26, x(a+need), y+26, BAD)
            _txt(g, x(a+need)+9, y, "−1", BAD, 26, "lm")
            g.arrow(x(a-shift), y, x(a)-7, y, FAR, 4)
            _txt(g, (x(a-shift)+x(a))//2, y-25, "+11", FAR, 24)
        _txt(g, (x(a)+x(b))//2, y+56, f"{b-a} − {need} = {margin:+d} u".replace("-", "−"),
             OK if margin >= 0 else BAD, 26)
    _bottom(g, ("示意需求   ·   固定电压、边沿与初态，用通过侧估算",
                "写窗余量   ·   近端 19 u，远端 10 u",
                "远端字线推迟到 141，写支持仍止于 183，差 1 u")[phase], (WHITE, OK, BAD)[phase])


def _tail(g, phase, p):
    _title(g, "远端写 0   ·   放大驱动释放后的时间段")
    x = _scale(170,240)
    _axis(g, x, range(170,241,10),bottom=401)
    stop = F["wl_high"][-1][1]
    end = F["write_support"][1]
    off = F["wen_local_high"][0][1]
    g.rect(x(end),117,x(stop),395,"#392f2b")
    _dashed(g,x(stop),104,405,FAR)
    for i,(t,label) in enumerate(((off,"F  本地 WEN"),(end,"F  写支持"),(stop,"F  单元 WL"))):
        y = 166+i*95
        _txt(g,26,y,label,FAR,25,"lm")
        if i == 1:
            g.rect(x(170),y-17,x(t),y+17,TINT[FAR],FAR,3)
        else:
            g.line([(x(170),y-18),(x(t),y-18),(x(t),y+18),(x(240),y+18)],FAR,5)
        _txt(g,x(t)-10,y+42,t,FAR,24,"rm")
        if i < 2:
            _dim(g,x(t),x(stop),y+4,f"{stop} − {t} = {stop-t} u", WHITE if not i else OK)
    _txt(g,(x(stop)+x(end))//2,365,"访问管仍导通，检查回翻和读扰",FAR,25)
    for i,txt in enumerate(("撤写驱动","关闭字线","恢复预充","同址重读")):
        px = 26 + 275*i
        c = OK if i == min(phase + int(phase == 2 and p>.83),3) else WHITE
        g.rect(px,432,px+225,488,TINT[c],r=8)
        _txt(g,px+112,460,txt,c)
        if i < 3:
            g.arrow(px+232,460,px+266,460,RULE,4)
    _bottom(g, ("起点只差 1 u   ·   使能下降在 182，写支持止于 183",
                "写支持结束时，距离字线关闭仍有 47 u",
                "两种写入方向都需重读，还要核对同一行的半选数据")[phase])


def _recovery(g, phase, p):
    _title(g, "连续访问   ·   三项间隔和一次反例", "示意时间 u  /  分段放大")
    x = _scale(220,244,250,1020)
    _axis(g,x,range(220,245,4),bottom=294)
    latest = max(path["wl_high"][-1][1] for path in (N,F))
    earliest = min(path["precharge_high"][-1][0] for path in (N,F))
    for i,shift in enumerate((0,-6)):
        y=151+i*90
        t=earliest+shift
        _txt(g,26,y,("原始包络","预充提前 6 u")[i],WHITE,25,"lm")
        _span(g,x,y,(220,latest),FAR,f"最晚关 WL   {latest}")
        _span(g,x,y,(t,244),NEAR,f"最早开预充   {t}")
        if t > latest:
            _dim(g,x(latest),x(t),y+14,f"+{t-latest} u",OK)
        else:
            g.rect(x(t),y-24,x(latest),y+24,BAD)
            _txt(g,(x(t)+x(latest))//2,y+45,"重叠 1 u",BAD,24)
    g.line([(24,312),(1083,312)],RULE,2)
    if phase == 2:
        for i, tag in enumerate("NF"):
            d = PATH[tag]
            a,b = d["wl_high"][-1][1],d["precharge_high"][-1][0]
            y = 365+i*82
            _txt(g,26,y,tag+"   同位线配对",COLORS[tag],25,"lm")
            _txt(g,271,y,f"{b} − {a} = {b-a} u",WHITE,26,"lm")
            _txt(g,645,y,f"若也提前 6 u，余 {b-a-6} u",OK,25,"lm")
    else:
        x = _scale(55,125,250,1020)
        _axis(g,x,range(55,126,10),top=361,bottom=495)
        pre = max(d["precharge_high"][0][1] for d in (N,F))
        wl = min(d["wl_high"][-1][0] for d in (N,F))
        for i,(title,a,b) in enumerate((("预充关至 WL 开",pre,wl),("门控恢复至访问",CTRL["write_gate_reset"],MODEL["clock"]["B_access_start"]))):
            y=404+i*69
            _txt(g,26,y,title,MUTED,24,"lm")
            _span(g,x,y,(a,b),OK,f"{b} − {a} = {b-a} u",strong=phase == 1)
    _bottom(g, ("包络跨越不同位置   ·   最晚关字线来自 F，最早开预充来自 N",
                "间隔为正，仍须检查预充电平、共模和残余差分",
                "包络报警后，再配对检查同一列、同一条件下的两个边沿")[phase])


_SCENES = dict(writepath=_writepath, support=_support, overlap=_overlap,
               writebudget=_writebudget, tail=_tail, recovery=_recovery)


def paint(g, s, phase, p):
    _SCENES[s["kind"]](g,phase,p)
