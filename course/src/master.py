from art import *
def enrows(s):
    f=font(34)
    if f.getlength(s)<1750:return [s]
    words=s.split()
    choices=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
    return min(choices,key=lambda a:max(map(f.getlength,a)))
def tag(s):
    if s['kind'].startswith('lab'):return 'NGSPICE  47','FreePDK45   /   单元瞬态仿真',T
    if s['ch'] in (9,10) or s['kind']=='ctrl':return 'TIMING  MODEL','无量纲时间 u   /   教学假设',O
    if s['ch'] in (5,7,8):return 'SOURCE  STUDY','OpenRAM  1.2.50   /   源码示意',B
    if s['kind'] in ('plot','butterfly'):return 'CONCEPT  PLOT','原理曲线   /   归一化示意',O
    if s['kind']=='table':return 'DESIGN  REVIEW','设计比较   /   课堂推演',B
    return 'DESIGN  NOTES','电路与系统   /   原理示意',B
def step_at(s,k):
    bounds={(14,5):[3,5],(14,2):[2,4]}
    a,b=bounds.get((s['ch'],s['idx']),[round(len(s['lines'])/3),round(2*len(s['lines'])/3)])
    return int(k>=a)+int(k>=b)
def master(a,s,k,pr=None):
    s['line']=k;n=len(s['lines']);f=step_at(s,k)
    p=(k+.5)/n if pr==None else pr
    j=s['idx'];ch=s['ch']
    im=Image.new('RGB',(1920,1080),BG);g=G(im)
    g.text(66,46,'SRAM',33,T,'lm',True);g.line([(198,30),(198,63)],R,2)
    g.text(227,46,f'{ch:02}    '+a['title'],28,F,'lm',True,600)
    g.text(1855,46,a['en'],25,S,'rm',False,885)
    g.line([(66,86),(1854,86)],GRID,2)
    g.text(65,140,s['title'],51,F,'lm',True,1260)
    g.text(1854,142,f'{ch:02} . {j:02}     /     {len(a["scenes"]):02} 节',27,T,'rm',True)
    im.paste(panel_for(s,f,p),(65,202))
    for x,y,r,q in [(65,202,1,1),(1184,202,-1,1),(65,781,1,-1),(1184,781,-1,-1)]:
        g.line([(x+r*20,y),(x,y),(x,y+20)],R,2)
    label,detail,c=tag(s)
    g.text(1240,230,label,22,c,'lm',True);g.text(1854,230,detail,21,S,'rm',False,361)
    g.line([(1240,269),(1854,269)],GRID,2)
    for i,z in enumerate(s['steps']):
        y=341+98*i;active=i==f
        g.text(1240,y,f'0{i+1}',26,T if active else R,'lm',True)
        g.line([(1304,y-17),(1304,y+17)],T if active else GRID,5 if active else 2)
        g.text(1337,y,z,37 if active else 34,F if active else S,'lm',active,511)
    g.line([(1240,610),(1854,610)],GRID,2)
    g.text(1240,660,'本节要点',23,S,'lm',True)
    g.text(1240,724,s['formula'],37,O,'lm',True,614)
    g.rect(0,819,1919,1079,'#030d17')
    for v in range(n):
        x=65+1790*v/n;w=1790/n-6;g.rect(x,818,x+w,821,T if v<k else GRID)
        if v==k:g.rect(x,818,x+min(1,max(.015,p*n-v))*w,821,T)
    z,e=s['lines'][k]
    g.text(960,887,z,44,F,bold=True,maxw=1770)
    er=enrows(e)
    for m,row in enumerate(er):g.text(960,980+49*(m-(len(er)-1)*.5),row,34,'#bfdbec',maxw=1750)
    return im
def bumper(ch,a,p=1):
    im=Image.new('RGB',(1920,1080),BG);g=G(im)
    color=C[(ch-1)//4]
    for i in range(16):
        x=88+110*i;g.rect(x,76,x+97,81,color if i<ch else GRID)
    g.text(88,165,'SRAM    /    静态随机存取存储器设计与验证',36,F,'lm',True)
    g.text(1830,165,'CIRCUITS    ·    LAYOUT    ·    TIMING    ·    TEST',27,S,'rm',True)
    g.text(88,314,f'CHAPTER    {ch:02}    /    16',34,color,'lm',True)
    g.text(86,449,a['title'],82,F,'lm',True,1120)
    g.text(91,572,a['en'],44,S,'lm',False,1100)
    g.line([(93,670),(1158,670)],GRID,3)
    g.text(91,753,'01     '+a['scenes'][0]['title'],34,F,'lm',True,1080)
    g.text(91,829,'02     '+a['scenes'][1]['title'],34,S,'lm',False,1080)
    g.text(91,905,'03     '+a['scenes'][2]['title'],34,S,'lm',False,1080)
    for i in range(16):
        for j in range(20):
            x=1290+32*i;y=304+30*j
            lit=(j==19-(ch*3)%19 and i<=p*16 or i==12 and j>=19-(ch*3)%19 and p>.72)
            g.rect(x,y,x+24,y+22,color if lit else ('#1a3c51' if (i//4+j//5)%2 else '#123044'),r=3)
    for i in range(4):g.rect(1290+128*i,922,1409+128*i,944,color if i==3 else GRID)
    g.rect(1249,305,1267,895,'#1e4961')
    g.text(1833,1011,'OpenRAM   1.2.50     /     中英双语课程',23,S,'rm')
    return im
def preview():
    sizes=(480,270)
    for st in [1,5,9,13]:
        items=[]
        for ch in range(st,st+4):
            a=lesson(ch)
            for j in range(1,len(a['scenes'])+1):
                a,s=layout(ch,j)
                try:
                    im=master(a,s,len(s['lines'])//2)
                except ModuleNotFoundError as e:
                    print('await',ch,j,e,flush=True);continue
                if (ch,j) in [(1,1),(2,3),(9,3),(11,3),(10,3),(12,6)]:im.save(TMP/f'slide{ch}.png')
                items.append(im.resize(sizes,Image.Resampling.BILINEAR))
        buf=Image.new('RGB',(sizes[0]*4,sizes[1]*math.ceil(len(items)/4)))
        for m,im in enumerate(items):buf.paste(im,((m%4)*sizes[0],(m//4)*sizes[1]))
        buf.save(TMP/f'board{st}.jpg',quality=92)
        print('done',st,len(items),flush=True)
    print('boundary flags',issues)
if __name__=='__main__':preview()
