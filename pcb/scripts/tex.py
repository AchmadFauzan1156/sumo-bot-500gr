import re,numpy as np
from PIL import Image,ImageFilter
s=open('gerb.py',encoding='utf-8').read(); i=s.index('S=50;'); j=s.index('def label(a)')
import os,math; from PIL import ImageDraw; from pcb import pads,BW,BH,holes,HD; exec(s[i:j]); out='gbr'
A=lambda f:np.array(render('gbr/robot-sumo.'+f))>127
def tex(cu,mk,sk,fn):
    c,m=A(cu),A(mk); im=np.zeros((IH,IW,3),np.uint8); im[:]=(10,58,36); im[c]=(20,92,57); im[m&c]=(206,204,196)
    if sk: im[A(sk)]=(240,240,236)
    i=Image.fromarray(im); d=ImageDraw.Draw(i)
    for x,y in holes: q=(x*S,(BH-y)*S); d.ellipse([q[0]-55,q[1]-55,q[0]+55,q[1]+55],fill=(24,26,28))
    i.save(fn,dpi=(96,96)); return i
tex('GTL','GTS','GTO','../m3l/dt.png'); b=tex('GBL','GBS',None,'../m3l/db.png'); b.transpose(Image.FLIP_LEFT_RIGHT).save('../m3l/db.png',dpi=(96,96)); print(b.size)
