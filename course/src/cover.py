"""Offline player poster."""
from art import *
im=Image.new('RGB',(1920,1080),BG)
g=G(im)
for j in range(16):
    x=88+j*110
    g.rect(x,80,x+99,86,C[j//4])
g.text(88,173,'CIRCUITS    /    LAYOUT    /    TIMING    /    YIELD',29,S,'lm',True)
g.text(1829,173,'16 章    ·    98 节',30,T,'rm',True)
g.text(77,356,'SRAM',169,T,'lm',True)
g.text(84,552,'设计与验证',96,F,'lm',True)
g.text(90,715,'从六管单元到宏交付',46,S,'lm',True)
g.text(92,796,'6T BITCELL TO MACRO RELEASE',28,S,'lm')
for j in range(16):
    for i in range(11):
        x=1060+j*48;y=280+i*40
        g.rect(x,y,x+40,y+32,'#173950' if (i+j//4)%2 else '#132e45',r=3)
for x,y,c in [(1152,616,B),(1713,336,O)]:
    g.arrow(946,y,x-8,y,c,6);g.dot(x,y,13,c)
    g.arrow(x,y+16,x,748,c,5)
    for i in range(3):
        g.rect(x-71,772+35*i,x+70,795+35*i,'#183954',c,2,3)
g.text(944,772,'WL',24,S)
g.text(1442,817,'近端与远端',33,F,bold=True)
g.line([(89,910),(1829,910)],GRID,3)
g.text(88,966,'OpenRAM  1.2.50     /     FreePDK45     /     ngspice',30,S,'lm')
g.text(1829,966,'中文旁白    ·    中英字幕',29,F,'rm',True)
im.save(ROOT/'media/cover.jpg',quality=95,subsampling=0)
im.resize((960,540)).save(TMP/'cover.jpg',quality=93)
