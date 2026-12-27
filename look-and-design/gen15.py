import sys,re
ids=dict(a.split('=') for a in sys.argv[1:])   # base0 base1 pb0 pb1 pb2 weap
# player boards, with damage badges already in the pictures
g=open('gen9.py').read().replace("txt(1032,528,'Rifle')","txt(1032,528,'Sniper, Hunter only')").replace('a rifle and','a sniper rifle and').replace("txt(640,528,'Knife')","txt(625,528,'Knife')")
g=g.replace("B=sys.argv[1:4]","B=[ids['pb0'],ids['pb1'],ids['pb2']]").replace("import json,sys,re","import json,re")
exec(g)
