import json,sys,re
B=sys.argv[1:4]; D='/home/user/look/project/'; T=open(D+'ClayCharacters.dc.html').read()
i=T.index('<div style="width: 1060px'); j=T.index('</x-dc>')
cards=dict(zip(('hunter','teacher','joker','healer','farmer','builder'),re.findall(r'<div style="position: relative; flex: none; width: 300px.*?(?=<div style="position: relative; flex: none; width: 300px|</div></div>\s*$)',T[:T.index('</x-dc>')],re.S)))
assert len(cards)==6
def tag(x,y,n,s=26): return f'<div style="position: absolute; left: {x}px; top: {y}px; transform: translate(-50%, -50%); background: #fff4e0; border-radius: 12px; padding: 5px 14px 6px; white-space: nowrap; box-shadow: 0 4px 10px rgba(60, 35, 25, .35); font-family: \'Gochi Hand\', cursive; font-size: {s}px; line-height: 1">{n}</div>'
def txt(x,y,n): return f'<div style="position: absolute; left: {x}px; top: {y}px; transform: translate(-50%, -50%); white-space: nowrap; font-size: 18px; font-weight: 700; line-height: 1">{n}</div>'
RC='<svg role="img" aria-label="1 healing cube" width="17" height="17" viewBox="0 0 24 24" style="vertical-align: -3px"><rect x="1" y="1" width="22" height="22" rx="5" fill="#d0342a"/></svg>'
def act(x,n,t): return f'<div style="position: absolute; left: {x}px; top: 746px; transform: translateX(-50%); width: 176px; height: 76px; box-sizing: border-box; background: #fff4e0; border-radius: 12px; padding: 7px 8px; text-align: center; box-shadow: 0 4px 10px rgba(60, 35, 25, .35)"><div style="font-size: 18px; font-weight: 700; line-height: 1.1">{n}</div><div style="font-size: 15.5px; font-weight: 600; line-height: 1.25; margin-top: 2px">{t}</div></div>'
base=[tag(696,85,'Health'),tag(1104,85,'Mood, high or low'),tag(640,335,'Weapons'),tag(690,579,'This turn, pick one'),tag(1190,579,'Free skill'),txt(640,528,'Knife'),'<div style="position: absolute; left: 1196px; top: 290px; transform: translate(-50%, -50%); background: #fff4e0; border-radius: 10px; padding: 5px 12px 6px; white-space: nowrap; font-size: 18px; font-weight: 700; line-height: 1.1; box-shadow: 0 4px 10px rgba(60, 35, 25, .35)">Can’t scavenge</div>',act(605,'Rest',f'Mood goes high. Pay {RC} to heal 1.'),act(795,'Scavenge','Go out and draw a supply card.'),act(985,'Build','Add 1 of the 2 build actions.'),act(1190,'Your skill','It’s written on your character card.')]
d=json.load(open(D+'canvas.json'))
def board(f,title,img,alt,extra,num,x):
    h=f'<div style="position: relative; width: 1360px; height: 860px; overflow: hidden; font-family: Nunito, \'Trebuchet MS\', sans-serif; color: #3a2a30"><img src="/_blob/{img}" alt="{alt}" style="display: block; width: 1360px; height: 860px">'+''.join(base)+extra+'</div>\n'
    open(D+f,'w').write((T[:i]+h+T[j:]).replace('"width":1060,"height":1020','"width":1360,"height":860').replace('<title>The six characters','<title>'+title))
    d['boards'][f]={"x":x,"y":2380,"w":1360,"h":860,"title":f"{num}. {title}","page":"clay"}
    if f not in d['order']: d['order'].append(f)
def card(k): return f'<div style="position: absolute; left: 97px; top: 180px; width: 350px; height: 514px"><div style="width: 300px; height: 440px; transform: scale(1.1667); transform-origin: 0 0">{cards[k]}</div></div>'
board('ClayPlayerEmpty.dc.html','Player board, empty',B[0],'An empty clay player board with places for a hero card, three hearts, mood, weapons and the turn',tag(272,430,'Hero card goes here',30)+txt(1032,438,'Room for one found weapon'),14,0)
board('ClayPlayerHunter.dc.html','The Hunter, out scavenging',B[1],'The Hunter board with three hearts, a high mood, a rifle and the scavenge action ringed',card('hunter')+txt(1032,528,'Rifle'),15,1440)
board('ClayPlayerFarmer.dc.html','The Farmer, hurt and in a low mood',B[2],'The Farmer board with two of three hearts, a low mood, only a knife, and the rest action and free skill ringed',card('farmer')+txt(1032,438,'Room for one found weapon'),16,2880)
json.dump(d,open(D+'canvas.json','w'),indent=1)
