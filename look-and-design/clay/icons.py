from PIL import Image, ImageDraw
import os
O='/mnt/project-files/look-and-design/app-icon/'; os.makedirs(O,exist_ok=True)
def rnd(im,r,c=False):
    n=im.width; M=Image.new('L',(n*4,n*4)); d=ImageDraw.Draw(M)
    d.ellipse((0,0,n*4-1,n*4-1),255) if c else d.rounded_rectangle((0,0,n*4-1,n*4-1),r*n*4,255)
    o=im.convert('RGBA'); o.putalpha(M.resize((n,n),Image.LANCZOS)); return o
def sets(src):
    a=Image.open(src).convert('RGB').resize((1024,1024),Image.LANCZOS); return a,a.crop((92,86,932,926)).resize((1024,1024),Image.LANCZOS)
a,t=sets('ev/icf_a.png')
a.save(O+'icon-1024.png')
for n in(192,512): a.resize((n,n),Image.LANCZOS).save(O+f'icon-maskable-{n}.png'); rnd(t.resize((n,n),Image.LANCZOS),.2).save(O+f'icon-{n}.png')
t.resize((180,180),Image.LANCZOS).save(O+'apple-touch-icon.png')
for n in(32,48): rnd(t.resize((n,n),Image.LANCZOS),.2).save(O+f'favicon-{n}.png')
S=Image.new('RGB',(1300,760),'#e9e4dc')
for j,k in enumerate('ab'):
    a,t=sets(f'ev/icf_{k}.png'); y=20+j*370; x=20
    for im,n,c in((a,340,0),(a,192,1),(t,192,0),(a,96,1),(a,64,1),(t,48,0),(t,32,0)):
        q=rnd(im.resize((n,n),Image.LANCZOS),.2,c); S.paste(q,(x,y+(340-n)//2),q); x+=n+30
S.save('ev/icsheet.png')
