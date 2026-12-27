# usage: gen18.py name=blob ...   screens: basics, easy rules, turn order, win, lose. LOCAL=1 for a local preview
import json,sys,os
B=dict(a.split('=') for a in sys.argv[1:]); L=os.environ.get('LOCAL')
D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read(); i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
G="font-family: 'Gochi Hand', 'Comic Sans MS', cursive"
def im(n,alt,st):
    src=f'/_blob/{B[n]}' if not L else ('/home/user/clay/'+(n+'.jpg' if n.startswith('it_') else f'ev/ev_{n}.jpg' if os.path.exists(f'/home/user/clay/ev/ev_{n}.jpg') else f'ev/d_{n}.png'))
    return f'<img src="{src}" alt="{alt}" style="display: block; {st}">'
def wrap(w,h,inner,bg='#f3cfa6'): return f'<div style="width: {w}px; height: {h}px; box-sizing: border-box; background: {bg}; color: #3a2a30; font-family: Nunito, \'Trebuchet MS\', sans-serif; position: relative; overflow: hidden">{inner}</div>'
def b(t): return f'<strong style="font-weight: 700; color: #a3391f">{t}</strong>'
def head(t,s): return f'<div style="display: flex; align-items: baseline; gap: 28px; margin-bottom: 22px"><h1 style="margin: 0; {G}; font-size: 76px; line-height: 1; font-weight: 400">{t}</h1><p style="margin: 0; font-size: 27px; line-height: 1.25; font-weight: 600">{s}</p></div>'
def tile(n,alt,t,s,num=None,c='#c8352e'):
    q=f'<div style="flex: none; width: 46px; height: 46px; border-radius: 50%; background: {c}; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 27px; font-weight: 700; line-height: 1">{num}</div>' if num else ''
    return f'<section style="position: relative; background: #fff4e0; border-radius: 26px; overflow: hidden; display: flex; flex-direction: column">{im(n,alt,"width: 100%; height: 188px; object-fit: cover")}<div style="padding: 14px 20px 12px"><div style="display: flex; align-items: center; gap: 12px; margin-bottom: 6px">{q}<h2 style="margin: 0; {G}; font-size: 38px; line-height: 1; font-weight: 400">{t}</h2></div><p style="margin: 0; font-size: 23px; line-height: 1.27; font-weight: 600">{s}</p></div></section>'
def grid(ts): return f'<div style="display: grid; grid-template-columns: repeat(4, 1fr); grid-auto-rows: 1fr; gap: 20px; flex: 1; min-height: 0">{"".join(ts)}</div>'
def col(x): return f'<div style="height: 100%; box-sizing: border-box; padding: 36px 48px 40px; display: flex; flex-direction: column">{x}</div>'
O={}
def pt(t,s,c): return f'<div style="display: flex; gap: 20px; align-items: flex-start"><div style="flex: none; width: 14px; align-self: stretch; border-radius: 7px; background: {c}"></div><div><h2 style="margin: 0 0 4px; {G}; font-size: 40px; line-height: 1; font-weight: 400">{t}</h2><p style="margin: 0; font-size: 25px; line-height: 1.32; font-weight: 600">{s}</p></div></div>'
O['ScreenBasics']=('26. The basics',1440,900,wrap(1440,900,f'<div style="display: flex; height: 100%">{im("basics","IT, a huge ball of black cables with staring eyes, leaning over four small campers and their fire at night","flex: none; width: 640px; height: 900px; object-fit: cover")}<div style="flex: 1; padding: 48px 60px; display: flex; flex-direction: column; justify-content: space-between"><h1 style="margin: 0; {G}; font-size: 88px; line-height: 1; font-weight: 400">The basics</h1><p style="margin: 0; font-size: 27px; line-height: 1.35; font-weight: 600">An AI has ended the world people knew. You’re one of the last camps left, and it knows where you are.</p>'
 +pt('Stay alive','Keep your camp going for 11 months. Find food, build shelter and look after each other.','#4a9a3a')
 +pt('It’s coming','In month 12, IT arrives. There are six versions of IT, and you won’t know which one you’ve got until it’s there.','#3a2a30')
 +pt('You’re in it together','One to four players share one camp and four characters. You all win, or you all lose.','#3b6fb8')
 +pt('How to win','Get through all three phases of IT with at least one of your first four characters still alive.','#e0a020')
 +pt('How to lose','If all four of them die, it’s over.','#c8352e')+'</div></div>'))
R=[('i_actions','A folded blanket, a backpack and a hammer','One action each','Scavenge, build or rest. Your free skill is extra. At least one person must go out, and one must stay.'),
('i_coins','A die and two gold coins','Scavenging',f'Draw a card and roll for how many. {b("1 or 2:")} it’s yours. {b("3 to 5:")} flip 2 coins. {b("6:")} flip 3. All the same is good, different is bad.'),
('i_fight','A camper with a knife facing a robot','Fighting','Usually you hit first. Add up your weapons and take away that many hearts. Take 1 damage for each heart left.'),
('i_build','A builder in a hard hat next to a new house','Building','Pay 1 brick, then spend 2 build actions. A building can soak up one attack, and then it’s gone. Defences soak up two.'),
('i_mood','A happy yellow face and a sad blue face','Mood','Low mood means you can’t scavenge. Resting, the Joker or a common room will fix it.'),
('i_heal','A big red heart and a red cube','Health','Rest and pay 1 healing cube to get 1 health back. The Healer can do it for free, but still pays the cube.'),
('i_dead','A red cap on a wooden marker with flowers, beside a backpack and a handgun','Death','Death is for good, and two people’s moods go low. A Survivor can take the empty place, but needs training first.'),
('i_empty','Three empty wooden trays marked green, red and brown','Running out',f'{b("Food:")} everyone loses 1 health, but never their last. {b("Healing:")} you can’t heal by resting. {b("Bricks:")} you can’t build.')]
O['ScreenRules']=('27. Easy rules',1440,1080,wrap(1440,1080,col(head('Easy rules','Everything you need to start playing.')+grid([tile(*r) for r in R]))))
S=[('i_eat','A blue bowl of food with green cubes','Eat','Pay 1 food cube for each person in the camp.'),
('i_die','A die beside green and red cubes','Boon die','Roll it, then pull that many cubes from the bag without looking.'),
('i_event','An event card with a big yellow exclamation mark','Start event',f'{b("Spring, summer and winter.")} Draw an event card and face it together.'),
('i_choose','Four campers standing in a row','Choose','Pick one action each: scavenge, build or rest.'),
('i_act','A backpack and a hammer','Act','Scavengers go first, then everyone at camp. Use your free skill at any point.'),
('i_night','An event card at night under the moon','End event',f'{b("Fall and winter.")} Draw an event card. Only the people at camp can fight.'),
('i_end','Two campers walking home to a house','Come home','Scavengers return and lodgings heal. Move the month on. New season? Refill the bag.'),
('i_it','IT, a ball of black cables with staring eyes, between two dark trees','Month 12','No normal turn. Turn over an IT card and survive all three phases.')]
def sea(n,m,e,c,k): return f'<div style="flex: {k}; background: {c}; border-radius: 18px; padding: 11px 20px; color: #2b2026"><div style="display: flex; justify-content: space-between; align-items: baseline"><span style="{G}; font-size: 32px; line-height: 1">{n}</span><span style="font-size: 21px; font-weight: 700">{m}</span></div><div style="font-size: 21px; line-height: 1.25; font-weight: 700">{e}</div></div>'
O['ScreenTurn']=('28. Turn order',1440,1080,wrap(1440,1080,col(head('Your turn','One turn is one month. Do these in order.')+grid([tile(*r,num=(k+1 if k<7 else '!'),c=('#c8352e' if k<7 else '#3a2a30')) for k,r in enumerate(S)])
 +'<div style="display: flex; gap: 14px; margin-top: 20px">'+sea('Spring','1 to 3','Event at the start','#a9d88a',1)+sea('Summer','4 to 6','Event at the start','#ffd75e',1)+sea('Fall','7 to 9','Event at the end','#f5a868',1)+sea('Winter','10 and 11','Event at the start and end','#a8cdf0',1.25)+'</div>')))
def endb(n,alt,t,s,who,c,pos='50% 50%'):
    ch=''.join(f'<div style="display: flex; align-items: center; gap: 10px; background: {"#dcebcf" if ok else "#e6dcd6"}; border-radius: 999px; padding: 7px 18px 7px 8px; font-size: 22px; line-height: 1; font-weight: 700"><span style="width: 32px; height: 32px; border-radius: 50%; background: {"#23733f" if ok else "#6b5a60"}; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 20px; font-weight: 700">{"✓" if ok else "✕"}</span>{a}</div>' for a,ok in who)
    return wrap(1440,1080,f'{im(n,alt,"width: 1440px; height: 900px; object-fit: cover")}<div style="position: absolute; left: 0; right: 0; bottom: 0; height: 214px; box-sizing: border-box; background: #fff4e0; border-radius: 40px 40px 0 0; padding: 28px 56px; display: flex; align-items: center; justify-content: space-between; gap: 40px"><div style="flex: 1"><h1 style="margin: 0 0 8px; {G}; font-size: 88px; line-height: .95; font-weight: 400; color: {c}">{t}</h1><p style="margin: 0; font-size: 28px; line-height: 1.3; font-weight: 600">{s}</p></div><div style="flex: none; display: grid; grid-template-columns: auto auto; gap: 12px">{ch}</div></div>','#fff4e0')
def who(*k): return list(zip(('Hunter','Teacher','Joker','Farmer'),k))
O['ScreenWin']=('29. Win: the whole camp made it',1440,1080,endb('win1','Four campers cheering on top of IT, which has collapsed with crosses for eyes, in front of a big sunrise','You did it!','IT is finished, and all four of you are still here. Nobody expected that.',who(1,1,1,1),'#23733f'))
O['ScreenWinJust']=('30. Win: but not everyone',1440,1080,endb('win2','Two campers sitting quietly by the fire at sunset, with two hats on wooden markers behind them','You made it','IT is gone. So are some of the people who got you here.',[('Hunter',1),('Builder',0),('Joker',0),('Farmer',1)],'#9a4a12'))
O['ScreenLoseCamp']=('31. Lose: before month 12',1440,1080,endb('lose1','An empty camp in the snow, the fire out, with four hats left on the log seats','The fire went out','All four of you are gone. IT never even had to come.',[('Hunter',0),('Farmer',0),('Joker',0),('Builder',0)],'#34508f'))
O['ScreenLoseIT']=('32. Lose: IT wins',1440,1080,endb('lose2','IT grinning with its cable hands on two broken houses, and two hats on the ground','IT came','You lasted 11 months. IT only needed one more.',who(0,0,0,0),'#b52d25'))
E6=[('titan','The Titan','Clay model of The Titan, a towering grey robot behind the camp','It stepped over the walls and kept walking.'),('grey','The Grey','Clay model of The Grey, a swarm of tiny grey machines pouring onto a house','It ate the camp, one crumb at a time.'),('plague','The Plague','Clay model of The Plague, a green germ covered in purple blobs above the camp','It only took one cough.'),
('voice','The Voice','Clay model of The Voice, a red and white signal tower with a cable head','It asked nicely, and you all listened.'),('copies','The Copies','Clay model of The Copies, one real farmer in front of six fakes','The camp is still full of people. None of them are you.'),('dark','The Long Dark','Clay model of The Long Dark, two huge cable hands covering the sun','The sun never came back up.')]
O['ScreenLoseSix']=('33. Lose: a line for each IT',1440,1080,wrap(1440,1080,col(head('What got you?','When IT wins, the ending matches the IT you faced.')+'<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; flex: 1; min-height: 0">'+''.join(f'<section style="background: #fff4e0; border-radius: 26px; overflow: hidden; display: flex; flex-direction: column; min-height: 0">{im("it_"+k,a,"width: 100%; flex: 1; min-height: 0; object-fit: cover; object-position: 50% 30%")}<div style="padding: 14px 22px 18px; height: 130px; box-sizing: border-box"><h2 style="margin: 0 0 5px; {G}; font-size: 40px; line-height: 1; font-weight: 400; color: #b52d25">{t}</h2><p style="margin: 0; font-size: 23px; line-height: 1.25; font-weight: 600">{s}</p></div></section>' for k,t,a,s in E6)+'</div>')))
if L:
    import subprocess
    for f,(t,w,h,x) in O.items():
        open(f'/tmp/lay/{f}.html','w').write("<meta charset=utf-8><style>@font-face{font-family:'Gochi Hand';src:url(/home/user/clay/gochi.ttf)}body{margin:0}</style>"+x)
        subprocess.run(f'google-chrome --headless --no-sandbox --disable-gpu --allow-file-access-from-files --window-size={w},{h} --screenshot=/tmp/lay/{f}.png file:///tmp/lay/{f}.html',shell=True,capture_output=True)
else:
    d=json.load(open(D+'canvas.json'))
    if not any(q['id']=='screens' for q in d['pages']): d['pages'].insert(0,{'id':'screens','name':'Screens'})
    d['launch']['page']='screens'; pos=[(0,0),(1520,0),(3040,0),(0,1200),(1520,1200),(0,2400),(1520,2400),(3040,2400)]
    for (f,(t,w,h,x)),(px,py) in zip(O.items(),pos):
        y=(T[:i]+x+T[j:]).replace('"width":1060,"height":1020',f'"width":{w},"height":{h}'); a=y.index('<title>'); y=y[:a]+f'<title>{t}</title>'+y[y.index('</title>')+8:]
        fn=f+'.dc.html'; open(D+fn,'w').write(y); d['boards'][fn]={'x':px,'y':py,'w':w,'h':h,'title':t,'page':'screens'}
        if fn not in d['order']: d['order'].append(fn)
    json.dump(d,open(D+'canvas.json','w'),ensure_ascii=False,indent=1)
