import re,runpy,sys
D='/home/user/look/project/ClayCharacters.dc.html'; T=open(D).read()
cube=lambda c,l:f'<svg role="img" aria-label="{l}" width="24" height="24" viewBox="0 0 24 24" style="display: block; flex: none"><rect x="1.5" y="1.5" width="21" height="21" rx="5" fill="{c}" stroke="#fff4e0" stroke-width="3"/></svg>'
star='<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" style="display: block; flex: none"><path d="M12 1.5l3.2 6.9 7.5.9-5.5 5.2 1.4 7.4L12 18.2l-6.6 3.7 1.4-7.4L1.3 9.3l7.5-.9Z" fill="#ffd34d"/></svg>'
def chip(n,d): return f'<div style="flex: 1; display: flex; align-items: center; justify-content: space-between; background: #fff4e0; color: #3a2a30; border-radius: 10px; padding: 5px 6px 5px 10px; font-size: 17px; font-weight: 700; line-height: 1">{n}<div aria-label="{d} damage" style="width: 28px; height: 28px; border-radius: 50%; background: #d0342a; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 18px">{d}</div></div>'
S={'Hunter':('Hunter only','Nobody else can use these:',f'<div style="display: flex; gap: 8px">{chip("Sniper",5)}{chip("Grenade",6)}</div>'),
'Teacher':('Free skill','Take 1 cube back from the used cubes. Training also takes 1 turn less.',''),
'Joker':('Free skill','Make one person’s mood high. The Joker’s own mood is never low.',''),
'Healer':('Free skill','Heal anyone by 1. Costs 1 healing cube.',cube('#d0342a','1 healing cube')),
'Farmer':('Free skill','Take 2 food cubes from the bag.',cube('#4f9a3a','food cube')*2),
'Builder':('Free skill','1 extra build action. Buildings need 2 to finish, so the Builder can do it in one turn.','')}
n=0
def card(m):
    global n
    c=m.group(0); k=re.search(r'>(\w+)</h2>',c)[1]; col=re.search(r'line-height: 1; color: (#\w+)">'+k,c)[1]; h,t,x=S[k]; n+=1
    c=re.sub(r'height: 2\d\dpx; object-fit: cover[^"]*','height: 226px; object-fit: cover; object-position: 50% 50%',c)
    top=k!='Hunter' and x
    head=f'<div style="display: flex; align-items: center; gap: 8px">{star}<div style="font-family: \'Gochi Hand\', cursive; font-size: 27px; line-height: 1; flex: 1">{h}</div>{x if top else ""}</div>'
    p=f'<div style="box-sizing: border-box; height: 126px; margin: 0 -10px; padding: 10px 12px; border-radius: 14px; background: {col}; color: #fff; display: flex; flex-direction: column; gap: 7px">{head}<p style="margin: 0; font-size: 18px; line-height: 1.3; font-weight: 700">{t}</p>{"" if top else x}</div>'
    c=re.sub(r'<p style="margin: 0; font-size: 18px.*?</p>(?=</div></div>$)|<div style="box-sizing: border-box; height: 126px.*(?=</div></div>$)',lambda _:p,c,count=1,flags=re.S)
    print(k,col,h in c); return c.replace('padding: 10px 22px;','padding: 10px 22px;')
parts=re.split(r'(?=<div style="position: relative; flex: none; width: 300px)',T)
out=[parts[0]]
for q in parts[1:]:
    m=re.search(r'</div></div>\s*</x-dc>',q); body,tail=(q[:m.start()],q[m.start():]) if m else (q,'')
    out.append(card(re.match(r'.*',body.rstrip(),re.S))+tail)
assert n==6; open(D,'w').write(''.join(out))
