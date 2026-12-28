# The rolling die and the flipping coin, as strips of clay frames. Needs Blender's bpy package (Python 3.13).
#   python gen_luck.py render OUT SAMPLES PART PARTS   renders its share of the frames, so several can run side by side
#   python gen_luck.py strips OUT                      joins them into site/img/roll1.webp to roll6.webp and coin.webp
# The clay, die and coin shapes come from gen_sprites.py. DIE and COIN must match DIE_FRAMES and COIN_FRAMES in ui.js.
import math,os,sys
DIE,COIN=15,16; HERE=os.path.dirname(os.path.abspath(__file__)); mode,out=sys.argv[1:3]
if mode=='strips':
    from PIL import Image
    for name,n,px in [(f'roll{k}',DIE,216) for k in range(1,7)]+[('coin',COIN,176)]:
        s=Image.new('RGBA',(px*n,px))
        for i in range(n): s.paste(Image.open(f'{out}/{name}_{i}.png').convert('RGBA').resize((px,px),Image.LANCZOS),(px*i,0))
        s.save(f'{HERE}/site/img/{name}.webp',quality=80,method=6)
    sys.exit()
spp,part,parts=map(int,sys.argv[3:6])
src=open(HERE+'/gen_sprites.py').read(); sys.argv=['','x','1',str(spp),out]
exec(src[:src.index('# ---------- stage')])                       # clay and shapes
exec(src[src.index('def light('):src.index('def cam(')]); exec(src[src.index('def world('):src.index('def sweep(')])
world('#efe6da',.62)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
sc.render.threads_mode='FIXED'; sc.render.threads=1
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.35; sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
d=bpy.data.cameras.new('c2'); d.type='ORTHO'; c=bpy.data.objects.new('c2',d); col.objects.link(c); c.location=(40,-2.2,7.5); c.rotation_euler=(V((40,0,0))-V(c.location)).to_track_quat('-Z','Y').to_euler(); sc.camera=c
light((37,-3,6),420,2.5,(1,.93,.82),(40,0,0)); light((43,-1,4),120,3,(.8,.88,1),(40,0,0))
def group():
    e=bpy.data.objects.new('g',None); col.objects.link(e); e.rotation_mode='QUATERNION'; return e
def turn(axis,a): return Matrix.Rotation(a,3,axis)
PP={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)]}
q=math.pi/2; UP={1:turn('X',0),6:turn('X',2*q),2:turn('X',q),5:turn('X',-q),3:turn('Y',q),4:turn('Y',-q)}   # turns the top onto face n; opposite faces make 7
def make_die():
    g=group(); box(0,0,-.75,1.5,1.5,1.5,'#fff4e0',.22,.012,parent=g)
    for n,m in UP.items():
        for a,b in PP[n]:
            o=ball(0,0,0,.17 if n>1 else .24,'#c8352e' if n==1 else '#3a2a30',(1,1,.35),0,parent=g,sub=3); o.location=m@V((a*.42,b*.42,.76)); o.rotation_euler=m.to_euler()
    return g
def make_coin():
    g=group(); lathe(0,0,0,[(0,-.1),(.86,-.1),(.88,-.16),(1.0,-.16),(1.08,-.08),(1.08,.08),(1.0,.16),(.88,.16),(.86,.1),(0,.1)],'#f2b632',.01,parent=g)
    for s in(-1,1): ball(s*.3,.22,.14,.13,'#5a3a1a',(1,1,.5),0,parent=g,sub=3)
    snake([(-.45,-.12,.14),(-.25,-.38,.14),(0,-.47,.14),(.25,-.38,.14),(.45,-.12,.14)],.065,'#5a3a1a',0,parent=g)
    t=group(); t.parent=g; t.rotation_quaternion=turn('X',math.pi).to_quaternion()
    for s in(-1,1): snake([(s*.22,.62,.14),(s*.22,.25,.14)],.075,'#5a3a1a',0,parent=t)
    box(0,-.05,.1,.8,.45,.12,'#5a3a1a',.06,.004,parent=t); snake([(0,-.25,.14),(.02,-.45,.14),(-.15,-.62,.14),(-.05,-.8,.14)],.06,'#5a3a1a',0,parent=t)
    return g
jobs=[(f'roll{n}_{i}',n,i) for n in PP for i in range(DIE)]+[(f'coin_{i}',0,i) for i in range(COIN)]
die,coin=make_die(),make_coin()
for name,n,i in jobs[part::parts]:
    die.location=(40,0,0) if n else (0,0,0); coin.location=(0,0,0) if n else (40,0,0)
    if n: # rolls to the right, one and a half turns, slowing down until face n is on top
        a=3*math.pi*(1-i/(DIE-1))**1.8; m=turn('Z',.12+a*.12)@turn('Y',-a)@UP[n].transposed(); die.rotation_quaternion=m.to_quaternion()
    else: coin.rotation_quaternion=turn('X',2*math.pi*i/COIN).to_quaternion()
    d.ortho_scale=2.7 if n else 2.3
    sc.render.resolution_x=sc.render.resolution_y=216 if n else 176
    sc.render.filepath=f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)
