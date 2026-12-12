"""Drawing primitives and the lecture master, 1920 x 1080, all text is editable."""
from functools import lru_cache
import os,math,re,importlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from voice import ROOT,TMP,lesson
BG='#071522'; BOARD='#0c2033'; F='#f4f8ff'; S='#9fb9cc'; R='#648199'; GRID='#223f54'; T='#57ebcf'; O='#ffb267'; B='#77baff'; RED='#ff8379'
C=[T,B,O,'#b9a6ff']
def clean(s):
    return str(s).translate(str.maketrans('₁₀ᵥ₃₂₊','10v32+')).replace('⟶','→').replace('⁻','-').replace('⁺','+').replace('−','−')
@lru_cache(None)
def font(n,bold=False):
    return ImageFont.truetype(os.getenv('ZH_BOLD' if bold else 'ZH_FONT',r'C:\Windows\Fonts\msyhbd.ttc' if bold else r'C:\Windows\Fonts\msyh.ttc'),int(n))
@lru_cache(6000)
def fit(s,size,bold,m):
    f=font(size,bold)
    w=f.getlength(s)
    if m and w>m:
        size=int(size*m/w)
        f=font(size,bold); w=f.getlength(s)
        while w>m:size-=1;f=font(size,bold);w=f.getlength(s)
    return f,w
@lru_cache(1000)
def glyph(s,n,c,b,m):
    f,w=fit(s,n,b,m)
    x,y,x2,y2=f.getbbox(s)
    img=Image.new('RGBA',(x2-x+4,y2-y+4))
    ImageDraw.Draw(img).text((2-x,2-y),s,fill=c,font=f)
    return img
issues=set()
class G:
    def __init__(self,im):
        self.im=im;self.d=ImageDraw.Draw(im)
    def line(self,pts,color,width=3):self.d.line(pts,color,width,joint='curve')
    def dot(self,x,y,r,color):self.d.ellipse((x-r,y-r,x+r,y+r),color)
    def rect(self,x1,y1,x2,y2,fill,outline=None,width=2,r=0):
        if r:self.d.rounded_rectangle((x1,y1,x2,y2),r,fill,outline,width)
        else:self.d.rectangle((x1,y1,x2,y2),fill,outline,width)
    def poly(self,pts,fill):self.d.polygon(pts,fill)
    def arrow(self,x1,y1,x2,y2,color,width=3):
        a=math.atan2(y2-y1,x2-x1);l=10+width*1.6
        self.line([(x1,y1),(x2,y2)],color,width)
        self.poly([(x2,y2)]+[(x2-l*math.cos(a+b),y2-l*math.sin(a+b)) for b in (.45,-.45)],color)
    def text(self,x,y,string,size,color,anchor='mm',bold=False,maxw=None):
        s=clean(string)
        if not s.strip():return
        im=glyph(s,size,color,bold,maxw)
        a=int(x-{'l':0,'m':.5,'r':1}[anchor[0]]*im.width);b=int(y-im.height/2)
        if min(a,b)<-3 or a+im.width>self.im.width+3 or b+im.height>self.im.height+3:issues.add((s,a,b,im.size,self.im.size))
        self.im.paste(im,(a,b),im)
def layout(ch,j):
    a=lesson(ch);s=a['scenes'][j-1];s.update(ch=ch,idx=j)
    return a,s
def panel():
    im=Image.new('RGB',(1120,580),BOARD);g=G(im)
    for x in range(20,1120,40):
        for y in range(10,580,40):g.dot(x,y,1,'#18374b')
    return im
PANEL=panel()
def table(g,s,f,p):
    rows=s['table'];n=len(rows)
    assert all(len(r)==3 for r in rows),rows
    widths=np.array([max(font(32,False).getlength(clean(r[j])) for r in rows) for j in range(3)])+100
    w=1030*widths/widths.sum()
    ys=np.linspace(60,520,n+1)
    for i,row in enumerate(rows):
        from row_cues import ROWS
        selected=i==ROWS[s['ch'],s['idx']][s['line']]
        a=(ys[i]+ys[i+1])/2
        if i==0:g.rect(32,ys[i],1088,ys[i+1],'#183953')
        elif selected:
            g.rect(32,ys[i],1088,ys[i+1],'#114043')
            g.rect(32,ys[i],38,ys[i+1],T)
        else:g.line([(32,ys[i+1]),(1088,ys[i+1])],GRID,2)
        x=45
        for j,z in enumerate(row):
            c=T if selected else (B if not i else F if not j else '#d5e2ed')
            g.text(x+w[j]/2,a,z,31 if i else 28,c,bold=not i or not j,maxw=w[j]-18);x+=w[j]
    g.line([(32,520),(1088,520)],R,2)
def plot(g,s,f,p):
    a=s['plot']
    g.text(40,50,a['y'],28,F,'lm',True,430)
    for i,(lab,seq) in enumerate(a['curves']):
        x=583+259*i
        g.line([(x,50),(x+37,50)],C[i],6);g.text(x+48,50,lab,25,C[i],'lm',True,196)
    low=.8 if s['ch']==2 else 0
    X=lambda u:120+910*u;Y=lambda v:478-358*(v-low)/(1-low)
    for v in np.linspace(low,1,5):
        g.text(100,Y(v),f'{v:.2f}',23,S,'rm');g.line([(120,Y(v)),(1045,Y(v))],GRID,2)
    g.arrow(120,478,1074,478,R);g.arrow(120,478,120,87,R)
    g.text(1055,537,a['x'],25,S,'rm')
    g.text(45,537,'定性示意  /  概念曲线',22,R,'lm')
    g.line([(X(p),103),(X(p),484)],R,2)
    for i,(lab,seq) in enumerate(a['curves']):
        xx=np.linspace(0,1,len(seq));pts=[(X(u),Y(y)) for u,y in zip(xx,seq)]
        g.line(pts,C[i],5)
        for x,y in pts:g.dot(x,y,5,C[i])
        g.dot(X(p),Y(np.interp(p,xx,seq)),9,F)
def bits(g,s,f,p):
    first=s['ch']==6
    mask='0101' if first else '0001';a,b=('00','FF') if first else ('FF','00')
    for i,z in enumerate(['位范围','原数据','写数据','写掩码','写后读回']):
        y=80+100*i;g.text(40,y,z,29,F,'lm',True)
        for j,k in enumerate(mask):
            x=280+219*j;v=[f'[{31-8*j}:{24-8*j}]',a,b,k,b if k=='1' else a][i]
            c=T if k=='1' else S
            if i:
                g.rect(x-101,y-42,x+101,y+42,'#123c40' if k=='1' and i>2 else '#122d43',c if i==4 or i==f+1 else GRID,2,6)
            g.text(x,y,v,35 if i else 26,c if i>2 else F,bold=i in (3,4))
def extras(g,s,f,p):
    k=s['kind']
    if k=='arcs':
        for i,(name,pts,c) in enumerate([('CLK',[(0,1),(.32,1),(.42,0),(1,0)],B),('DOUT ↑',[(0,0),(.57,0),(.84,1),(1,1)],T),('DOUT ↓',[(0,1),(.57,1),(.84,0),(1,0)],O)]):
            y=129+i*152;g.text(35,y-43,name,26,c,'lm',True)
            g.line([(179,y-45),(1052,y-45)],GRID,2)
            g.line([(180+850*x,y-90*v) for x,v in pts],c,5)
        for x in [495,779]:g.line([(x,37),(x,452)],R,2)
        g.arrow(496,167,778,167,T);g.text(631,141,'50% → 50%',24,F)
        g.arrow(728,466,857,466,O);g.text(790,503,'80% → 20%',24,O)
        g.text(38,537,'两次独立读取  /  边沿示意',26,S,'lm')
    elif k=='grid':
        g.text(600,45,'输出负载  /  fF',29,T,bold=True)
        for x,v in [(284,10),(617,20),(950,30)]:g.text(x,110,str(v),28,S)
        for y,v in [(180,20),(330,40),(480,60)]:
            g.text(142,y,str(v),28,S,'rm');g.line([(207,y),(1030,y)],GRID,3)
        for x in [284,617,950]:g.line([(x,150),(x,520)],GRID)
        for x,y,v in [(284,180,80),(950,180,100),(284,480,90),(950,480,130)]:
            g.line([(x,y),(617,330)],R,2);g.dot(x,y,46,'#163f53');g.text(x,y,v,32,F,bold=True)
        g.rect(438,266,796,394,'#13383e',T,3,9);g.text(617,304,'插值  100 ps',31,T,bold=True)
        g.text(617,358,'复测  108 ps' if f==2 else '四点等权重',28,O if f==2 else F)
        g.text(35,548,'时钟转换时间  /  ps      ·      表内延迟为教学假设',25,S,'lm')
    elif k=='setup':
        for i,(l,h) in enumerate([(0,120),(0,60),(30,60),(45,60),(45,52.5)]):
            y=97+i*94;xl=205+l*6;xh=205+h*6
            g.text(46,y,['起点','一次','二次','三次','四次'][i],26,S,'lm')
            g.line([(205,y),(925,y)],GRID,3)
            if i<=1+int(p*4):
                g.line([(xl,y),(xh,y)],B,8);g.dot(xl,y,10,RED);g.dot(xh,y,10,T)
                g.text(1075,y,'%g ps'%(h-l),28,F,'rm',True)
        g.text(36,35,'示例区间宽度',25,F,'lm');g.text(740,35,'失败侧',24,RED);g.text(914,35,'通过侧',24,T)
        g.text(550,543,'示例建立时间  /  向右增加',25,S)
    else:
        g.text(40,48,'电流  /  mA',27,F,'lm')
        x=np.linspace(0,2,301);y=.10+.4*(np.exp(-((x-.25)/.14)**2)*2+np.exp(-((x-.94)/.23)**2)*2.8+np.exp(-((x-1.7)/.13)**2))
        y=.10+(y-.10)*(.4/(np.trapezoid(y-.10,x)/2))
        pts=[(116+457*u,468-255*v) for u,v in zip(x,y)]
        j=max(2,int(len(x)*p))
        g.poly([(116,442.5)]+pts[:j]+[(pts[j-1][0],442.5)],'#185553')
        g.line(pts,T,5);g.arrow(116,468,1060,468,R);g.arrow(116,468,116,85,R)
        for v,lab,c in [(.5,'0.5',O),(.1,'0.1',B)]:
            g.line([(116,468-255*v),(1030,468-255*v)],c,2);g.text(98,468-255*v,lab,25,c,'rm')
        g.text(1042,516,'2 ns',26,F,'rm');g.text(710,51,'平均电流  0.5 mA',26,O);g.text(710,94,'待机基线  0.1 mA',26,B)
        g.text(40,534,'积分示意  /  阴影为扣除待机后的增量',24,S,'lm')
@lru_cache(None)
def data(cap):return np.loadtxt(ROOT/'lab'/f'cell_{cap}f.csv',skiprows=1,delimiter=',').T
def lab(g,s,f,p):
    k=s['kind'];t,wl,bl,br,q,qb,pre,wr=data(50)
    if k=='labcap':
        x=lambda z:153+(z-800)*4.7;y=lambda z:482-z*680
        g.text(39,41,'位线差分  /  mV',28,F,'lm',True)
        for v in [0,100,200,300,400,500]:
            g.text(120,y(v/1000),v,22,S,'rm');g.line([(150,y(v/1000)),(1050,y(v/1000))],R if v==100 else GRID,2)
        for i,cap in enumerate([25,50,100]):
            _,_,l,r,*_=data(cap);z=r-l
            g.line([(x(n),y(z[n])) for n in range(800,991)],C[i],5)
            g.text(468+i*226,47,f'{cap} fF',26,C[i],bold=True)
            ix=820+[36,65,122][i]
            g.dot(x(ix),y(z[ix]),9,C[i]);g.text(x(ix)+6,432,str(ix-820)+' ps',23,C[i])
        for u in [820,920]:g.line([(x(u),91),(x(u),489)],O if u>820 else F,2)
        g.text(x(820),511,'820 ps',23,F);g.text(x(920),511,'920 ps',23,O)
        g.text(1063,550,'采样间隔  1 ps',22,S,'rm');return
    if k=='lab':
        low,high=0,5000
        bands=[('WL',wl,B),('BL',bl,T),('BR',br,O),('Q',q,'#d3b3ff')]
        for j,(a,b,v) in enumerate([(820,1360,'读 0'),(2420,3020,'写 1'),(4120,4660,'读回 1')]):
            g.text(150+.18*(a+b)/2,39,v,25,C[j],bold=True)
    elif k=='labread':
        low,high=780,1120;bands=[('WL',wl,B),('Q',q,O),('BR − BL',br-bl,T)]
        g.text(34,38,'50 fF   /   第一次读取',27,F,'lm',True)
        g.text(1060,38,'885 − 820 = 65 ps',27,T,'rm',True)
    else:
        low,high=2100,5000;bands=[('WR',wr,T),('WL',wl,B),('Q',q,O),('QB',qb,'#c9b1fc'),('BR',br,T)]
        g.text(34,36,'50 fF   /   写入和读回',27,F,'lm',True);g.text(1060,36,'驱动释放后继续观察',25,T,'rm')
    x=lambda z:150+905*(z-low)/(high-low)
    for i,(name,trace,c) in enumerate(bands):
        d=437/len(bands);yy=60+(i+1)*d
        g.text(28,yy-d*.4,name,25,c,'lm',True,118)
        g.line([(150,yy),(1055,yy)],GRID,2)
        g.line([(x(z),yy-d*.77*trace[z]) for z in range(low,high+1,max(1,(high-low)//950))],c,4)
    if k=='labread':
        for z in [820,885]:g.line([(x(z),61),(x(z),504)],R,2)
        g.line([(150,yy-.077*d),(1055,yy-.077*d)],O,2)
        g.dot(x(885),yy-.077*d,7,F);g.text(1000,yy-74,'100 mV',22,O,'rm')
    for v in np.linspace(low,high,6):g.text(x(v),536,f'{v/1000:.3f}',21,S)
    g.text(35,536,'t / ns',23,F,'lm')
    g.line([(150+p*905,60),(150+p*905,497)],'#ced1cb',2)
def panel_for(s,f,p):
    im=PANEL.copy();g=G(im);k=s['kind']
    if k in ('table','bits','plot'):globals()[k](g,s,f,p)
    elif k in ('arcs','grid','power','setup'):extras(g,s,f,p)
    elif k.startswith('lab'):lab(g,s,f,p)
    else:
        mod= ('cell' if k in ('cell','eight','butterfly') else 'macro' if k in ('mux','array','floor','rbl') else
              'test' if k in ('gauss','march','ecc','banks') else 'flow' if k=='flow' else 'write' if s['ch']==10 else 'control')
        importlib.import_module(mod+'_art').paint(g,s,f,p)
    return im
