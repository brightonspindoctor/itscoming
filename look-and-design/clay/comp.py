from PIL import Image,ImageDraw,ImageFilter
import sys
S=Image.new('RGB',(1300,520))
for k in(0,1):
    o=Image.open(f'base{k}e.jpg').convert('RGB'); n=Image.open(f'ev/bb{k}.png').convert('RGB')
    m=Image.new('L',o.size,0); ImageDraw.Draw(m).rounded_rectangle((765,305,1275,675),60,fill=255); m=m.filter(ImageFilter.GaussianBlur(9))
    o.paste(n,(0,0),m); o.save(f'base{k}f.jpg',quality=90); S.paste(o.crop((695,230,1345,750)),(650*k,0))
S.save('ev/b.jpg',quality=90)
