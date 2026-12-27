# usage: gen17.py name=blob ...   (run after uploading ev/ev_<name>.jpg)
import json,sys
B=dict(a.split('=') for a in sys.argv[1:])
D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read(); i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
G="font-family: 'Gochi Hand', 'Comic Sans MS', cursive"
KC={'Attack':'#b52d25','Trouble':'#34508f','Gone for good':'#9a4a12','Infighting':'#6d3f9c','Good news':'#23733f','It depends':'#17696f'}
TINT={'Attack':'#f8ddcb','Trouble':'#dfe3ec','Gone for good':'#f6dfc2','Infighting':'#e9dcec','Good news':'#dcebcf','It depends':'#d5e8e2'}
CC={'g':('#4a9a3a','food'),'r':('#d2281f','healing'),'b':('#8a5230','brick')}
def cu(k,s=30): return f'<span style="flex: none; display: inline-block; width: {s}px; height: {s}px; box-sizing: border-box; border: 3px solid #fff; border-radius: 7px; background: {CC[k][0]}"></span>'
def circ(t,c,s=60): return f'<div style="flex: none; width: {s}px; height: {s}px; border-radius: 50%; background: #fff4e0; color: {c}; display: flex; align-items: center; justify-content: center; font-size: {int(s*.62)}px; font-weight: 700; line-height: 1">{t}</div>'
def panel(k,icon,t):
    c=KC[k]
    if icon is None: ic=''
    elif icon in('g','r','b','grb'): ic='<div style="flex: none; display: flex; gap: 6px">'+''.join(cu(x) for x in icon)+'</div>'
    else: ic=circ(icon,c)
    return f'<div style="display: flex; align-items: center; gap: 18px; min-height: 60px; background: {c}; color: #fff; border-radius: 18px; padding: 12px 18px">{ic}<p style="margin: 0; font-size: 25px; line-height: 1.2; font-weight: 700">{t}</p></div>'
def heart(n,s=40): return ''.join(f'<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 24 24" style="display: block; flex: none"><path d="M12 7c-5 -8 -15 -1 -8 7l8 8l8 -8c7 -8 -3 -15 -8 -7Z" fill="#d0342a"/></svg>' for _ in range(n))
# enemy cards: hearts on the picture, (how many, words after them)
HE={'dogs':(3,''),'patrol':(3,''),'hunterkiller':(7,''),'signal':(3,''),'strangers':(1,'each')}
def hearts(n):
    if n not in HE: return ''
    k,w=HE[n]; lab=f'<span style="font-size: 26px; font-weight: 700; line-height: 1">{w}</span>' if w else ''
    return f'<div role="img" aria-label="{k} heart{"s" if k>1 else ""} {w}" style="position: absolute; left: 22px; top: 378px; display: flex; align-items: center; gap: 7px; background: #fff4e0; border-radius: 999px; padding: 8px 18px; box-shadow: 0 4px 10px rgba(40, 20, 20, .35)">{heart(k)}{lab}</div>'
def rows(k,rs,w=112):
    o=''
    for a,t in rs:
        lab=f'<strong style="flex: none; width: {w}px; font-weight: 700; color: {KC[k]}">{a}</strong>' if a else ''
        o+=f'<div style="display: flex; align-items: center; gap: 12px; background: {TINT[k]}; border-radius: 13px; padding: 9px 16px; font-size: 21px; line-height: 1.22; font-weight: 600">{lab}<span>{t}</span></div>'
    return f'<div style="display: flex; flex-direction: column; gap: 8px">{o}</div>'
def p(t): return f'<p style="margin: 0; font-size: 22px; line-height: 1.3; font-weight: 600">{t}</p>'
def h(t): return f'<p style="margin: 0; font-size: 23px; line-height: 1.2; font-weight: 700">{t}</p>'
def sd(k,a,b): return rows(k,[('Same',a),('Different',b)])
A,Tt,Go,I,N,Q='Attack','Trouble','Gone for good','Infighting','Good news','It depends'
def tr(a,b): return f'<div style="display: flex; align-items: center; justify-content: center; gap: 12px; background: {TINT[N]}; border-radius: 13px; padding: 9px 16px; font-size: 21px; font-weight: 600">{"".join(cu(x) for x in a)}<span>{" and ".join("1 "+CC[x][1] for x in a)} for 1 {CC[b][1]}</span>{cu(b)}</div>'
C={
'dogs':(A,'Wild dogs','Three snarling clay dogs with yellow eyes and sharp teeth, in front of dark trees and a red sky with a full moon','They can smell who’s hurt.',panel(A,3,'Fight 3 dogs. You attack first.')+p('They have 1 heart each. <strong style="font-weight: 700">If any are left,</strong> they bite someone who is missing health. You choose who, if there’s more than one.')),
'patrol':(A,'Machine patrol','Three clay robots with red lights and staring eyes marching out of the trees','They were here before you heard them.',panel(A,3,'3 machines hit first. Take 3 damage.')+p('<strong style="font-weight: 700">Then fight them.</strong> They have 1 heart each, and each one left does 1 more damage.')),
'airstrike':(A,'Air strike','Three clay drones dropping bombs on a small blue-roofed house while two people run','You can’t shoot back.',h('Roll the die.')+rows(A,[('1 or 2','Take 2 damage.'),('3 or 4','Lose a building. If you don’t have one, take 2 damage.'),('5 or 6','Lose 3 cubes from one tray for good.')],76)),
'hunterkiller':(A,'Hunter-killer','A huge one-eyed clay machine on six cable legs standing over two people','One big machine that never gets tired.',panel(A,None,'You attack first. Take all 7 hearts to destroy it.')+p('<strong style="font-weight: 700">If you fall short,</strong> take 3 damage and it leaves.')),
'signal':(A,'Signal trace','A yellow clay radio blinking in the grass while three robots search the trees behind it','Someone left a radio on.',h('Flip 2 coins.')+sd(A,'The machines walk right past.','They find you. 3 machines hit first for 3 damage, then you fight them.')),
'voices':(Tt,'Voices of the dead','A person walking towards a loudspeaker on a pole, with three pale ghosts behind','The AI calls, in the voices of people you’ve lost.',panel(Tt,2,'Two people’s moods go low.')+p('One Survivor walks out to find the voice and is gone, unless someone gives up their next action to bring them back.')),
'sickness':(Tt,'Sickness','Two green-faced people in bed with germs floating around them','It started with a cough.',h('Flip 2 coins.')+sd(Tt,'It passes.','Two people take 1 damage each. Each can pay 1 healing cube to stop it.')),
'hunger':(Tt,'The hunger','Two sad people holding empty bowls beside a shelf with only two green cubes left','The shelves are nearly bare.',panel(Tt,2,'Go down to 2 food cubes.')+p('The rest go to the used cubes. If you have 2 or fewer, nothing happens.')),
'scorched':(Go,'Scorched earth','A clay drone breathing fire over a burning black forest','The AI burns everything around you.',panel(Go,4,'Pull 4 cubes from the bag without looking. They’re gone for good.')+p('Put any bricks back in the bag.')),
'poisoned':(Go,'Poisoned fields','A drone spraying green poison on wilting crops beside a leaking skull barrel','Nothing will grow here again.',h('Choose one:')+rows(Go,[('','Take 4 food cubes out of the bag for good'),('','Save the crop, and one person takes 1 damage')])),
'traitor':(I,'The traitor','A person whispering into a phone wired to a ball of black cables with big eyes','Someone is talking to the AI.',h('Flip 3 coins.')+rows(I,[('Three tails','Lose a main character, or 3 Survivors.'),('Three heads','Only a rumour. Nobody is hurt.'),('Anything else','Two people take 1 damage each.')],142)),
'thief':(I,'The thief','A masked person sneaking off with a green, a red and a brown cube','Someone has been helping themselves.',panel(I,'grb','Lose 1 food, 1 healing and 1 brick.')+p('They go to the used cubes. Skip any colour you don’t have.')),
'blows':(I,'It comes to blows','Two people shouting with their fists up, and a handgun on the ground between them','Everyone is tired, hungry and angry.',panel(I,1,'Everyone with low mood loses 1 health.')+p('<strong style="font-weight: 700">1 handgun leaves the camp,</strong> even if nobody’s mood is low.')),
'usthem':(I,'Us and them','Two campers guarding a pile of cubes from a group of angry Survivors','The Survivors want their fair share.',panel(I,1,'Pay 1 cube for each Survivor.')+p('Use any colours you like. Any Survivor you don’t pay for leaves.')),
'believer':(I,'The believer','A person kneeling with arms raised before a glowing screen with eyes, surrounded by candles','“Maybe we should just obey it.”',panel(I,'<span style="font-size: 34px">★</span>','Nobody can use their free skill this turn.')+p('If you draw this at the end of a turn, it counts for the next one.')),
'whispers':(I,'Whispers','Three people gossiping, with an eye, a food tin and a skull in their speech bubbles','Everyone has heard a different rumour.',h('Flip 2 coins.')+sd(I,'You laugh it off.','One person’s mood goes low. Then draw another event.')),
'clear':(N,'Clear skies','Four cheering people under a clay sun and a rainbow','For one day, nobody talks about the AI.',panel(N,None,'Everyone’s mood goes high.')),
'bunker':(N,'Old bunker','A round bunker door open in a grassy hill, with coloured cubes glowing inside','Whoever dug this never came back for it.',panel(N,None,'Roll the boon die and pull that many cubes from the bag.')),
'friend':(N,'A friendly face','A smiling traveller with a backpack waving at the camp gate','They’ve walked for days to find you.',panel(N,'<span style="font-size: 32px">+1</span>','One Survivor joins your camp.')),
'lucky':(N,'Lucky break','A giant four-leaf clover beside an orange backpack and two cubes','Some days, things just go right.',panel(N,None,'Draw a supply card and roll for it.')+p('<strong style="font-weight: 700">Don’t flip.</strong> You get the “same” result. Then draw another event.')),
'trader':(N,'Trader','A cheerful trader behind a striped stall with green, red and brown cubes','“Got anything good?”',h('Make one trade:')+'<div style="display: flex; flex-direction: column; gap: 8px">'+tr('g','r')+tr('r','g')+tr('gr','b')+'</div>'),
'campask':(N,'A camp asks for help','Two sad people with an empty bowl beside a tent and a sign that says HELP','',h('Give 2 food cubes, then flip 2 coins.')+sd(N,'One of them joins you as a Survivor. Roll the boon die and pull that many cubes.','You never see them again.')+p('<strong style="font-weight: 700">Or refuse,</strong> and one person’s mood goes low.')),
'radio':(N,'Working radio','A person in headphones listening to a big red radio','Through the static, someone is reading a list.',panel(N,3,'Look at the next 3 event cards.')+p('Put them back in any order you like.')),
'armoury':(N,'Hidden armoury','A person finding a rifle on the wall behind a swung-open bookcase','Someone was ready for this.',panel(N,3,'Take an M15. It does 3 damage.')+p('No roll and no flip.')),
'strangers':(Q,'Strangers at the gate','Dark figures with glowing eyes at the open camp gate, met by two campers','',p('Roll for how many are out there. Keep the gate shut and they leave, or open it.')+rows(Q,[('1 or 2','They all join you.'),('3 to 5','Flip 2 coins.'),('6','Flip 3 coins.')],76)+p('<strong style="font-weight: 700">Same:</strong> they all join. <strong style="font-weight: 700">Different:</strong> they all fight you.')),
'fallen':(Q,'Fallen camp','An empty wrecked camp with a collapsed house, a cold fire and a lost teddy bear','They didn’t make it.',panel(Q,2,'Draw 2 supply cards, as if you were scavenging.')+p('Then one person’s mood goes low, because of what they found.')),
}
from PIL import ImageFont
def FT(z,t): return ImageFont.truetype('/home/user/clay/gochi.ttf',z).getlength(t)
def card(n):
    k,t,alt,fl,body=C[n]; c=KC[k]; fs=min(76,int(100*532/FT(100,t)))
    return f'''<div style="position: relative; width: 600px; height: 840px; overflow: hidden; background: #fff4e0; border-radius: 34px; box-shadow: 0 14px 30px rgba(60, 35, 25, .32)"><img src="/_blob/{B.get(n,'x')}" alt="{alt}" style="display: block; width: 600px; height: 450px; object-fit: cover; object-position: 50% 40%">{hearts(n)}<div style="padding: 18px 30px 0; display: flex; flex-direction: column; gap: 12px"><div style="display: flex; justify-content: space-between; align-items: center; min-height: 72px"><h2 style="margin: 0; {G}; font-weight: 400; font-size: {fs}px; line-height: .95; color: {c}; white-space: nowrap">{t}</h2></div>{p(fl) if fl else ''}{body}</div></div>'''
BO=[('ClayEventDogs','19. Event card, Wild dogs',1,1510,3360,['dogs']),
('ClayEventAttacks','20. Event cards, the other attacks',4,2310,3360,['patrol','airstrike','hunterkiller','signal']),
('ClayEventTrouble','21. Event cards, trouble',3,0,4780,['voices','sickness','hunger']),
('ClayEventGone','22. Event cards, gone for good',2,2080,4780,['scorched','poisoned']),
('ClayEventDepends','23. Event cards, it depends',2,3520,4780,['strangers','fallen']),
('ClayEventInfighting','24. Event cards, infighting',3,0,5860,['traitor','thief','blows','usthem','believer','whispers']),
('ClayEventGood','25. Event cards, good news',4,2080,5860,['clear','bunker','friend','lucky','trader','campask','radio','armoury'])]
d=json.load(open(D+'canvas.json')); assert sum(len(b[5]) for b in BO)==26==len(C)
for f,t,n,x,y,cs in BO:
    r=-(-len(cs)//n); W=120+600*n+40*(n-1); H=120+840*r+40*(r-1); f+='.dc.html'
    html=f'<div style="width: {W}px; height: {H}px; box-sizing: border-box; padding: 60px; background: #f3cfa6; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: #3a2a30; display: grid; grid-template-columns: repeat({n}, 600px); gap: 40px">'+''.join(card(c) for c in cs)+'</div>\n'
    open(D+f,'w').write((T[:i]+html+T[j:]).replace('"width":1060,"height":1020',f'"width":{W},"height":{H}').replace('<title>The six characters','<title>'+t.split('. ')[1]))
    d['boards'][f]={"x":x,"y":y,"w":W,"h":H,"title":t,"page":"clay"}
    if f not in d['order']: d['order'].append(f)
json.dump(d,open(D+'canvas.json','w'),indent=1)
print([(b[0],len(b[5])) for b in BO])
