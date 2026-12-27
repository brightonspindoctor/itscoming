from PIL import Image;import glob,os
D='/mnt/project-files/look-and-design/clay/';O='site/img/'
def j(src,dst,w,q=82,crop=None):
    a=Image.open(src).convert('RGB')
    if crop:a=a.crop(crop)
    if a.width>w:a=a.resize((w,round(a.height*w/a.width)),Image.LANCZOS)
    a.save(O+dst+'.jpg',quality=q,progressive=True)
for f in glob.glob(D+'events/ev_*.jpg'): j(f,os.path.basename(f)[:-4],900)
j(D+'ev_dogs.jpg','ev_dogs',900)
for k in 'hunter teacher joker healer farmer builder survivor'.split(): j(D+f'c_{k}.jpg','c_'+k,480)
for k in 'titan grey plague voice copies dark'.split(): j(D+f'it_{k}.jpg','it_'+k,800)
for a,b in dict(it='screens_it',eat='screens_eat').items(): j(D+f'screens/ev_i_{a}.jpg',b,720)
for a,b in dict(eat='green',heal='red',build='brown').items(): j(D+f'screens/ev_i_{a}.jpg','sup_'+b,720)
j(D+'c_survivor.jpg','sup_people',800); j(D+'weapons.jpg','sup_weapon',1000)
for k in('win1','win2','lose1'): j(D+f'screens/ev_{k}.jpg',k,1500,80)
j(D+'cover2.jpg','cover',1120,84)
for f in glob.glob('/tmp/sp/*.png'):
    n=os.path.basename(f)[:-4]; a=Image.open(f).convert('RGBA'); 
    if n in('hunter','teacher','joker','healer','farmer','builder','s0','s1','s2','s3'): n='m_'+n
    elif n in('green','red','brown'): a.thumbnail((90,90))
    a.save(O+n+'.png')
    if n in('m_hunter','ring','green'):print(n,a.size)
for n in ['die%d'%i for i in range(1,7)]+['heads','tails']:
    a=Image.open(f'/tmp/sp/{n}.png').convert('RGBA'); a.crop((53,56,211,214)).save(O+n+'.png')
