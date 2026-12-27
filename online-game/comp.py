import numpy as np,json,re
from PIL import Image,ImageFilter
P=Image.open('/tmp/b_plain.png').convert('RGB'); P.save('site/img/board.jpg',quality=86,progressive=True)
W,H=P.size; p=np.asarray(P).astype(int); out={}
def layer(src,mask_src,regs,grow):
    F=Image.open(src).convert('RGB').resize((W,H)); f=np.asarray(F).astype(int); A=np.asarray(Image.open(mask_src).convert('RGBA').resize((W,H)))[...,3]/255
    diff=np.abs(f-p).max(2); s=np.clip((diff-9)/16,0,1)
    s=np.asarray(Image.fromarray((s*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.2)))/255
    for n,poly in regs.items():
        from PIL import ImageDraw
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*W/2000,y*H/1294) for x,y in poly],fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(4)))/255
        a=np.maximum(A,s)*m; ys,xs=np.where(a>.04); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        im=np.dstack([np.asarray(F),(a*255).astype('uint8')])[y0:y1,x0:x1]; Image.fromarray(im,'RGBA').save(f'site/img/b_{n}.webp',quality=88)
        out[n]=[round(100*x0/W,3),round(100*y0/H,3),round(100*(x1-x0)/W,3)]
layer('/tmp/b_huts.png','/tmp/b_huts_a.png',{
 'lodgings':[(560,150),(872,150),(872,400),(700,410),(560,350)],
 'classroom':[(874,110),(1140,110),(1140,340),(874,340)],
 'common':[(1142,120),(1440,120),(1440,425),(1142,425)],
 'food':[(430,390),(700,412),(790,560),(760,665),(640,665),(430,640)],
 'infirmary':[(1230,428),(1560,380),(1560,670),(1230,670)]},0)
import os
if os.path.exists('/tmp/b_def_a.png'): layer('/tmp/b_def.png','/tmp/b_def_a.png',{'defences':[(400,90),(1600,90),(1600,930),(400,930)]},0)
u=open('site/ui.js').read(); u=re.sub(r'/\*HUT\*/.*?/\*END\*/','/*HUT*/'+json.dumps(out)+'/*END*/',u); open('site/ui.js','w').write(u); print(out)
