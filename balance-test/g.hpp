#include <bits/stdc++.h>
using namespace std;
enum{HUN,JOK,HEA,BUI,FAR,TEA,TRN};
enum{LOD,FOO,INF_,COM,DEF,CLA};
enum{G,R,B};
struct Rng{uint64_t s;uint64_t n(){s^=s<<13;s^=s>>7;s^=s<<17;return s*2685821657736338717ULL;}
 int d(int k){return (n()>>33)%k;} int die(){return d(6)+1;} bool coin(){return n()>>63;}};
struct Cfg{ // rules
 int acts=1; /* actions per character */ int farmAct=1; /* 0 = nobody can farm as an action */ int copyTeam=0; /* >0: the Copies phase C is a copy of each person, hearts = weapon damage + this, you attack first. 10: +2 for characters, +1 for Survivors. 11: they hit once for their weapon damage. 12: +2, characters only */ int lodRest=0; /* 1 = Lodgings only heal people who rest, 1 health, no cube, no limit */ int stay=1; /* 1 = somebody must stay at camp */
 int start[3]={8,2,1},bag[3]={27,8,5};
 int maxhp[6]={3,2,2,3,3,3};
 int patrolHit=3,patrolN=3,hk=7,dogs=3;
 int titanHp=10,tA=5,greyC=12,voiceC=12,copC=12,ldB=6,ldC=10,plagC=2;
 int survEat=1; int endEventAll=0; int winterTwo=1; int absorbC=4; int missDmg=2; int farm=2; int hungerTo=2;
 int sup[5]={8,10,6,4,2}; int startWeap[7]={0,0,2,0,0,0,0};
 int forceIT=-1; int noSkill=-1; int noBuild=-1; int healAct=1; int breathers=1; int survWeapon=0; int refuseSurv=1; int teacherCube=1; /* 1 any colour, 2 no bricks, 3 food only */ int trainBase=3; int goodCoin=0; int skipEv=-1; int airChoice=0; int fallHome=0; int multiB=1; int greyHalf=1; int boonBonus=0; int cap=99; int lodHeal=99; int infEvery=1; int evS[4]={1,1,0,1},evE[4]={0,0,1,1}; int phaseB=3; int needOrig=1; int survFight=1; int hkD=3; int airD=2; int voiceS=3; int greyB=3; int restAll=1; int soakAny=1;int joinHalf=0;int comb=1; int survFinale=1; int supD=1,supF=0; int buildSoak=1; int brickGone=0; int plagA=4,plagCost=1; int foodRes=0; int resFree=0;
};
struct Pol{ int size[4]={2,2,2,1}; int order[6]={LOD,FOO,DEF,INF_,COM,CLA}; int minhp=2; int maxS[4]={1,1,1,1}; double foodT=1.5; int healAt=2; int restFirst=0; /* rest before building when missing this much health (0 = never) */ int hungryOut=0; /* when next month's food is short, send this many extra */ int scavRest=0; /* 2 actions: a hurt scavenger rests instead of drawing twice */ int campFirst=1; int refuse=99; int greedS=0; double cS=2.2,c21=2.0; int guardMin=1; int farmFirst=0; double err=0; int scav2=1; /* with 2 actions: scavengers draw twice (1) or come back and work (0) */};
struct U{int c,hp,mx;bool low,orig,out,skip;int tr;bool al;bool home=false;};
static const char*EV[]={"Machine patrol","Air strike","Hunter-killer","Signal trace","Wild dogs","Voices of the dead","Sickness","The hunger","Scorched earth","Poisoned fields","The traitor","The thief","It comes to blows","Us and them","The believer","Whispers","Clear skies","Old bunker","A friendly face","Lucky break","Trader","A camp asks for help","Working radio","Hidden armoury","Strangers at the gate","Fallen camp"};
enum{SRC_SUP=26,SRC_IT=27,SRC_N=28};
struct Res{bool win;int it,lossTurn,lossSrc,deaths,odeaths,sdeaths,hunger,built,joined,phase;int dead[SRC_N];int dmg[SRC_N];bool b[6];int cubes[3],atk,hp,surv,alive12,oalive12,hung_t[13],evseen[26];int bt[6];bool everb[6];int foodEnd[13],peop[13];int dph[5];};
struct Game{
 const Cfg&C;const Pol&P;Rng r;vector<U>u;int S=0,So=0;int cube[3],bag[3],used[3]={0,0,0};int w[7]={0},wp[7]={0},wc[7]={0};
 int bl[6]={0};int prog=-1,progN=0;vector<int>ev,evd,sp,spd;int t=0;int src=0;bool noskill=false,noskillNext=false;Res z;bool fin=false,split=false;
 Game(const Cfg&c,const Pol&p,uint64_t seed,const int*team):C(c),P(p){r.s=seed*0x9E3779B97F4A7C15ULL+88172645463325252ULL;for(int i=0;i<5;i++)r.n();
  memset(&z,0,sizeof z);z.lossSrc=-1;for(int i=0;i<4;i++){int k=team[i];u.push_back({k,C.maxhp[k],C.maxhp[k],false,true,false,false,0,true});}
  for(int i=0;i<3;i++){cube[i]=C.start[i];bag[i]=C.bag[i];}for(int i=0;i<7;i++)w[i]=C.startWeap[i];
  for(int i=0;i<26;i++)if(i!=C.skipEv)ev.push_back(i);sh(ev);
  int id=0;int n[5]={8,10,6,4,2};for(int k=0;k<5;k++)for(int j=0;j<C.sup[k];j++)sp.push_back(k*16+j%n[k]);sh(sp);}
 void sh(vector<int>&v){for(int i=v.size()-1;i>0;i--)swap(v[i],v[r.d(i+1)]);}
 int drawEv(){if(ev.empty()){ev=evd;evd.clear();sh(ev);}int c=ev.back();ev.pop_back();evd.push_back(c);z.evseen[c]++;return c;}
 int drawSp(){if(sp.empty()){sp=spd;spd.clear();sh(sp);}int c=sp.back();sp.pop_back();spd.push_back(c);return c;}
 int take(int k,int n){n=min(n,bag[k]);bag[k]-=n;cube[k]+=n;return n;}
 void spend(int k,int n){cube[k]-=n;used[k]+=n;}
 void blind(int n){while(n--){int T=bag[0]+bag[1]+bag[2];if(!T)return;int x=r.d(T),k=0;while(x>=bag[k])x-=bag[k++];bag[k]--;cube[k]++;}}
 // group g: 0 all,1 camp,2 party
 bool oops(){return P.err>0&&(r.n()>>40)%10000<P.err*10000;}
 void join(bool out,int n){if(C.joinHalf)n=(n+1)/2;n=max(0,min(n,C.cap-S-So));(out?So:S)+=n;z.joined+=n;}
 bool in(const U&x,int g){return x.al&&(g==0||(g==2)==x.out);}
 int sv(int g){return g==0?S+So:g==1?S:So;}
 bool has(int c){for(auto&x:u)if(x.al&&!x.tr&&x.c==c)return true;return false;}
 int attack(int g,bool gren,bool knives=false,bool noLow=false){
  int h=0,o=0,a=(fin&&!C.survFinale)?0:sv(g)*C.survFight;for(auto&x:u)if(in(x,g)&&!(noLow&&x.low)){if(x.tr)a++;else if(x.c==HUN)h++;else o++;}
  if(knives)return a+h+o;
  int*p=(split&&g)?(g==1?wc:wp):w;int q[7];memcpy(q,p,sizeof q);
  if(gren&&h&&q[6]){a+=6;h--;}
  while(h&&q[5]){a+=5;h--;q[5]--;}
  int m=h+o;for(int k=4;k>=2;k--)while(m&&q[k]){a+=k;m--;q[k]--;}
  if(C.survWeapon){int s=sv(g);for(int k=4;k>=2;k--)while(s&&q[k]){a+=k-1;s--;q[k]--;}}
  return a+m;}
 int strike(int g,int need,bool knives=false,bool noLow=false){int a=attack(g,false,knives,noLow);if(knives||a>=need)return a;int b=attack(g,true,knives,noLow);
  if(b>a&&(b>=need||fin)){int*p=(split&&g)?(g==1?wc:wp):w;p[6]--;if(p!=w)w[6]--;return b;}return a;}
 void moods(int n,int g){while(n--){U*b=0;for(auto&x:u)if(in(x,g)&&!x.low&&!x.tr&&x.c!=JOK)if(!b||x.hp<b->hp)b=&x;if(b)b->low=true;}}
 int no(){int n=0;for(auto&x:u)if(x.al&&x.orig)n++;return n;}
 void kill(U&x){x.al=false;z.deaths++;if(fin)z.dph[z.phase]++;z.dead[src]++;if(x.orig)z.odeaths++;if(x.orig&&no()==0&&z.lossSrc<0){z.lossSrc=src;z.lossTurn=t;}moods(2,0);}
 void hit(U&x,int d=1){x.hp-=d;z.dmg[src]+=d;if(x.hp<=0)kill(x);}
 double cost(const U&x){if(x.tr)return fin?1:4;if(x.hp>2)return 1;if(x.hp==2)return P.c21;if(!x.orig)return fin?3:8;return no()==1?1000:(fin?6:10);}
 void damage(int g,int d,bool hurtOnly=false){
  while(d-->0){U*b=0;double bc=1e9;bool anyHurt=false;if(hurtOnly)for(auto&x:u)if(in(x,g)&&x.hp<x.mx&&!x.tr)anyHurt=true;
   for(auto&x:u)if(in(x,g)){if(anyHurt&&(x.hp>=x.mx||x.tr))continue;double c=cost(x);if(c<bc){bc=c;b=&x;}}
   if(b&&oops()){int n=0;for(auto&x:u)if(in(x,g)&&!(anyHurt&&(x.hp>=x.mx||x.tr)))n++;int q=r.d(n);for(auto&x:u)if(in(x,g)&&!(anyHurt&&(x.hp>=x.mx||x.tr))&&q--==0){b=&x;break;}hit(*b);continue;}
   if(sv(g)>0&&!anyHurt&&(fin?0.9:P.cS)<bc){if(g==2||(g==0&&!S))So--;else S--;z.sdeaths++;z.dmg[src]++;continue;}
   if(!b)return;hit(*b);}}
 bool wouldKill(int g,int d){int slack=sv(g);for(auto&x:u)if(in(x,g))slack+=x.tr?0:x.hp-1;return d>slack;}
 int worst(){ // least valuable building to give up
  int rk[6]={LOD,INF_,FOO,COM,CLA,DEF};if(bl[DEF])return DEF;if(bl[CLA])return CLA;if(bl[COM])return COM;if(bl[FOO])return FOO;if(bl[INF_])return INF_;if(bl[LOD])return LOD;return -1;}
 int nb(){int n=0;for(int i=0;i<6;i++)n+=bl[i]>0;return n;}
 void lose(int k){bl[k]=0;if(!C.brickGone)used[B]++;}
 void soak(int k){if(k==DEF&&bl[DEF]==2)bl[DEF]=1;else lose(k);}
 void campDmg(int g,int d,bool hurt=false){ // camp ground attack with building soak option
  if(d<=0)return;if(bl[DEF]&&(d>=2||wouldKill(g,d))){soak(DEF);return;}
  if(C.soakAny&&C.buildSoak&&wouldKill(g,d)&&worst()>=0){soak(worst());return;}damage(g,d,hurt);}
 void campFight(int g,int n,bool hurt=false){int guard=0;while(n>0&&guard++<20){n-=strike(g,n);if(n<=0)return;campDmg(g,n,hurt);if(!any(g))return;}}
 bool any(int g){if(sv(g))return true;for(auto&x:u)if(in(x,g))return true;return false;}
 bool fight(int g,int n){ // away fight; false if retreat
  while(n>0){n-=strike(g,n);if(n<=0)return true;damage(g,n);if(!any(g))return false;if(attack(g,false)<n)return false;}return true;}
 bool flip(int roll){if(C.goodCoin&&roll==6)return r.coin()==r.coin();if(roll<=2)return true;bool a=r.coin(),b=r.coin();if(a!=b)return false;return roll<6||r.coin()==a;}
 void gain(int k){if(k<2)k=2;w[k]++;}
 bool supply(int g,bool auto_good){int c=drawSp(),k=c/16,j=c%16,ro=r.die();bool ok=auto_good||flip(ro);bool cont=true;bool camp=g!=2;
  auto ft=[&](int n){if(!(k==0&&j>=1&&j<=4))n+=C.supF;if(camp)campFight(g,n);else cont=fight(g,n);};
  switch(k){
  case 0:if(ok){join(g==2,ro);}else if(j==0){spend(G,min(2,cube[G]));}else if(j<=4)ft(ro);else if(j==5)ft(2);else if(j==6)damage(g,C.supD);else ft(3);break;
  case 1:if(ok)take(G,ro);else{static const int a[]={1,2,0,1,-1,3,1,2,-1,-2};int v=a[j];if(v==1)damage(g,C.supD);else if(v>1)ft(v);else if(v==-1)moods(1,g);else if(v==-2){for(auto&x:u)if(in(x,g)){x.skip=true;break;}}}break;
  case 2:if(ok)take(R,ro);else{static const int a[]={1,1,2,0,-1,3};int v=a[j];if(v==1)damage(g,C.supD);else if(v>1)ft(v);else if(v==-1)moods(1,g);}break;
  case 3:if(ok)gain(ro);else if(j==0){if(attack(g,false)>=3){gain(ro);}}else if(j==2)ft(2);else damage(g,C.supD);break;
  case 4:if(ok)take(B,1);else if(j==0)damage(g,C.supD);else ft(2);break;}
  return cont&&any(g);}
 int tray(){int need=eaters();if(cube[R]>=3&&cube[G]<2*need)return R;if(cube[G]>=3)return G;if(cube[R]>=3)return R;return cube[G]>=cube[R]?G:R;}
 int eaters(){int n=0;for(auto&x:u)n+=x.al;return n+(S+So)*C.survEat;}
 void air(int g){int d=r.die();if(d>=5){int k=tray();cube[k]-=min(3,cube[k]);}else if(d>=3&&nb())soak(worst());else campDmg(g,C.airD);}
 void patrol(int g){campDmg(g,C.patrolHit);if(any(g))campFight(g,C.patrolN);}
 void event(int g,bool end){int e=drawEv();int o=src;src=e;
  switch(e){
  case 0:patrol(g);break;case 1:air(g);break;
  case 2:if(strike(g,C.hk)<C.hk)campDmg(g,C.hkD);break;
  case 3:if(r.coin())patrol(g);break;
  case 4:campFight(g,C.dogs,true);break;
  case 5:moods(2,g);if(sv(g)){if(S)S--;else So--;}break;
  case 6:if(r.coin()){for(int i=0;i<2;i++){if(cube[R]>0)spend(R,1);else damage(g,1);}}break;
  case 7:if(cube[G]>C.hungerTo)spend(G,cube[G]-C.hungerTo);break;
  case 8:for(int i=0;i<4;i++){int T=bag[0]+bag[1]+bag[2];if(!T)break;int x=r.d(T);if(x<bag[0])bag[0]--;else if(x<bag[0]+bag[1])bag[1]--;}break;
  case 9:{bool h=false;for(auto&x:u)if(in(x,g)&&x.hp>=3)h=true;if(h||sv(g))damage(g,1);else bag[G]-=min(4,bag[G]);}break;
  case 10:{int a=r.coin()+r.coin()+r.coin();if(a==0){if(sv(g)>=3){int k=3;while(k--){if(S)S--;else So--;}}else{U*b=0;for(auto&x:u)if(in(x,g)&&!x.tr)if(!b||(b->orig&&!x.orig)||(b->orig==x.orig&&x.hp<b->hp))b=&x;if(b){z.dmg[src]+=b->hp;kill(*b);}}}else if(a<3){damage(g,2);}}break;
  case 11:for(int k=0;k<3;k++)if(cube[k])spend(k,1);break;
  case 12:for(auto&x:u)if(in(x,g)&&x.low)hit(x);if(w[2]){w[2]--;if(split){if(wc[2])wc[2]--;else if(wp[2])wp[2]--;}}break;
  case 13:{int n=sv(g);int spare=max(0,cube[G]-eaters())+max(0,cube[R]-1);int pay=min(n,spare);for(int i=0;i<pay;i++){if(cube[G]>eaters())spend(G,1);else spend(R,1);}int lv=n-pay;while(lv--){if(S)S--;else So--;}}break;
  case 14:if(end)noskillNext=true;else noskill=true;break;
  case 15:if(r.coin()){moods(1,g);event(g,end);}break;
  case 16:for(auto&x:u)if(in(x,g))x.low=false;break;
  case 17:blind(r.die());break;
  case 18:join(false,1);break;
  case 19:supply(g,true);event(g,end);break;
  case 20:{bool wb=want()>=0;if(wb&&cube[G]>eaters()/2&&cube[R]&&cube[B]==0&&bag[B]){spend(G,1);spend(R,1);take(B,1);}else if(cube[R]==0&&cube[G]>eaters()){spend(G,1);take(R,1);}else if(cube[G]<eaters()&&cube[R]>1){spend(R,1);take(G,1);}}break;
  case 21:if(cube[G]>=2+(end?eaters():0)){spend(G,2);if(r.coin()){join(false,1);blind(r.die());}}else moods(1,g);break;
  case 22:{int n=min<int>(3,ev.size());/* put attacks last */stable_sort(ev.end()-n,ev.end(),[](int a,int b){auto v=[](int e){return e>=16&&e<=23?1:0;};return v(a)<v(b);});}break;
  case 23:w[3]++;if(split)wc[3]++;break;
  case 24:{int ro=r.die();if(ro<=2){if(cube[G]>=eaters()/2){join(false,ro);}}else if(attack(g,false)>=ro&&cube[G]>=eaters()/2){if(flip(ro)){join(false,ro);}else campFight(g,ro);}}break;
  case 25:if(supply(g,false))supply(g,false);moods(1,g);break;}
  src=o;}
 int want(){if(P.err>0&&prog<0&&oops()){int k=r.d(6);if(!bl[k]&&k!=C.noBuild)return k;}for(int i=0;i<6;i++){int k=P.order[i];if(!bl[k]&&prog!=k&&k!=C.noBuild)return k;}return -1;}
 bool build(){if(prog<0){int k=want();if(k<0||!cube[B])return false;cube[B]--;prog=k;progN=0;}
  if(++progN>=2){bl[prog]=prog==DEF?2:1;if(!z.everb[prog]){z.everb[prog]=true;z.bt[prog]=t;}z.built++;prog=-1;}return true;}
 bool canBuild(){return prog>=0||(cube[B]&&want()>=0);}
 bool freeBed(){return C.lodRest&&bl[LOD];}
 bool canHeal(){return freeBed()||cube[R];}
 void rest(U&x){x.low=false;if(x.hp<x.mx&&canHeal()){if(!freeBed())spend(R,1);x.hp++;}}
 U* hurt(){U*b=0;double bs=-1;for(auto&x:u)if(x.al&&!x.tr&&x.hp<x.mx){double s=(x.orig?4:0)+(3-x.hp)*3;if(s>bs){bs=s;b=&x;}}return b;}
 void lift(){U*b=0;for(auto&x:u)if(x.al&&x.low&&(!b||x.hp>b->hp))b=&x;if(b)b->low=false;}
 void skills(){int need=eaters();for(size_t i=0;i<u.size();i++){U&x=u[i];if(!x.al||x.tr||x.c==C.noSkill)continue;switch(x.c){
   case JOK:lift();break;case FAR:take(G,C.farm);break;
   case HEA:if(cube[R]){U*b=hurt();if(b){spend(R,1);b->hp++;}}break;
   case TEA:if(C.teacherCube){int k=-1;if(C.teacherCube==3){if(used[G])k=G;}else if(C.teacherCube==1&&used[B]&&!fin&&want()>=0)k=B;else if(C.teacherCube==1&&fin&&used[B]&&nb()<6)k=B;else if(cube[G]<2*need&&used[G]&&!fin)k=G;else if(used[R])k=R;else if(used[G])k=G;if(k>=0){used[k]--;cube[k]++;}}break;
   case BUI:if(fin){rebuild();}else build();break;}}}
 int newClass(){if(!has(HUN)&&(w[5]||w[6]))return HUN;static const int pr[]={FAR,HEA,BUI,JOK,TEA,HUN};for(int k:pr)if(!has(k)&&!(k==BUI&&nb()>=5))return k;return FAR;}
 void refill(){int n=0;for(auto&x:u)n+=x.al;while(n<4&&S>0){S--;int tn=max(1,C.trainBase-(has(TEA)&&C.noSkill!=TEA)-(bl[CLA]>0));u.push_back({newClass(),1,1,false,false,false,false,tn,true});n++;}}
 void turn(){int se=(t-1)/3;noskill=noskillNext;noskillNext=false;
  if(t>1&&(t-1)%3==0)for(int k=0;k<3;k++){bag[k]+=used[k];used[k]=0;}
  int need=max(0,eaters()-(bl[FOO]>0));z.peop[t]=eaters();
  if(cube[G]>=need)spend(G,need);else{spend(G,cube[G]);z.hunger++;z.hung_t[t]=1;for(auto&x:u)if(x.al&&x.hp>1)x.hp--;}
  z.foodEnd[t]=cube[G];
  blind(r.die()+C.boonBonus);
  if(C.evS[se]){event(0,false);if(z.lossSrc>=0)return;}
  if(!noskill)skills();if(bl[COM])lift();if(bl[INF_]&&t%C.infEvery==0)take(R,1);
  // choose party
  int tot=0;for(auto&x:u)tot+=x.al;tot+=S;int kp=C.stay;int size=min(3,P.size[se]+((P.hungryOut&&cube[G]<eaters())?P.hungryOut:0));size=min(max(size,P.size[se]),tot-kp);if(oops())size=1+r.d(3+(C.stay?0:1));size=max(1,min(size,tot-kp));if(tot<1+kp)size=0;
  int ns=min({S,P.maxS[se],size});if(P.greedS)ns=min(S,size);So=ns;S-=ns;int left=size-ns;
  bool bneed=canBuild();
  for(int pass=0;pass<2&&left>0;pass++){while(left>0){U*b=0;double bs=-1e9;for(auto&x:u)if(x.al&&!x.out&&!x.low&&!x.skip){if(pass==0&&(x.hp<P.minhp||x.tr))continue;if(pass==1&&(So+cnt(2))>0)continue;
     double s=(oops()?r.d(12):0)+x.hp*2-(x.c==BUI&&bneed?3:0)+(x.c==HUN?0.5:0)-(x.tr?2:0);if(s>bs){bs=s;b=&x;}}if(!b)break;b->out=true;left--;}}
  if(So+cnt(2)==0&&S&&tot>kp){So=1;S--;}
  // weapons
  split=true;memset(wp,0,sizeof wp);memset(wc,0,sizeof wc);
  {int mp=0,mc=0;bool hp_=false;for(auto&x:u)if(x.al&&!x.tr){(x.out?mp:mc)++;if(x.c==HUN)hp_=x.out;}
   if(!C.evE[se]){memcpy(wp,w,sizeof w);if(!hp_){wp[5]=wp[6]=0;}}
   else{(hp_?wp:wc)[5]=w[5];(hp_?wp:wc)[6]=w[6];if(w[5]&&has(HUN))(hp_?mp:mc)--;bool cf=P.campFirst;for(int k=4;k>=2;k--)for(int i=0;i<w[k];i++){bool c=cf;if(c&&mc<=0)c=false;if(!c&&mp<=0)c=true;if(c){wc[k]++;mc--;}else{wp[k]++;mp--;}cf=!cf;}}}
  int before[7];memcpy(before,w,sizeof w);
  // scavenge
  src=SRC_SUP;int cards=So+cnt(2);if(C.acts>1&&P.scav2)for(auto&x:u)if(in(x,2)){x.home=P.scavRest&&x.hp<x.mx&&canHeal();if(!x.home)cards+=C.acts-1;}for(int i=0;i<cards;i++)if(!supply(2,false))break;
  if(z.lossSrc>=0)return;
  // camp actions
  need=max(0,eaters()-(bl[FOO]>0));
  for(int rep=0;rep<C.acts;rep++)for(size_t i=0;i<u.size();i++){U&x=u[i];if(!x.al||x.tr||(x.out&&(rep==0||(P.scav2&&!x.home))))continue;if(x.skip){x.skip=false;continue;}
   if(oops()){int q=r.d(3);if(q==0&&canBuild()){build();continue;}if(q==1){if(C.farmAct)take(G,2);continue;}rest(x);continue;}
   bool crit=x.hp<=1&&canHeal()&&x.mx>1;
   if(crit&&P.healAt>=1){rest(x);continue;}
   if(P.restFirst&&x.mx-x.hp>=P.restFirst&&freeBed()){rest(x);continue;}
   if(C.farmAct&&P.farmFirst&&cube[G]<need){take(G,2);continue;}
   if(canBuild()){build();continue;}
   if(x.low){rest(x);continue;}
   if(C.farmAct&&cube[G]<P.foodT*need){take(G,2);continue;}
   if(x.hp<x.mx&&canHeal()){rest(x);continue;}
   if(C.farmAct)take(G,2);}
  for(auto&x:u)if(x.out)x.skip=x.skip;
  if(C.evE[se]){event(C.fallHome?0:1,true);if(z.lossSrc>=0)return;}
  S+=So;So=0;for(auto&x:u)x.out=false;split=false;
  if(bl[LOD]&&!C.lodRest)for(int q=0;q<min(4,C.lodHeal);q++){U*b=C.lodHeal<4?hurt():nullptr;if(C.lodHeal>=4){for(auto&x:u)if(x.al&&!x.tr&&x.hp<x.mx)x.hp++;break;}if(b)b->hp++;}
  for(auto&x:u)if(x.al&&x.tr&&--x.tr==0){x.mx=C.maxhp[x.c];x.hp=x.mx;}
  refill();}
 int cnt(int g){int n=0;for(auto&x:u)n+=in(x,g);return n;}
 int lostIT=-1;
 bool rebuild(){if(!cube[B]||nb()>=6)return false;static const int pr[]={DEF,LOD,INF_,FOO,COM,CLA};for(int k:pr)if(!bl[k]&&k!=C.noBuild){bl[k]=k==DEF?2:1;cube[B]--;return true;}return false;}
 void breather(){skills();if(bl[COM])lift();if(bl[INF_])take(R,1);
  for(int rep=0;rep<C.acts;rep++)for(auto&x:u)if(x.al&&!x.tr){if(x.hp<x.mx&&canHeal()&&x.hp<=1){rest(x);continue;}if(x.low){rest(x);continue;}if(P.restFirst&&x.mx-x.hp>=P.restFirst&&freeBed()){rest(x);continue;}if(rebuild())continue;if(x.hp<x.mx&&canHeal())rest(x);}
  if(bl[LOD]&&!C.lodRest)for(int q=0;q<min(4,C.lodHeal);q++){U*b=C.lodHeal<4?hurt():nullptr;if(C.lodHeal>=4){for(auto&x:u)if(x.al&&!x.tr&&x.hp<x.mx)x.hp++;break;}if(b)b->hp++;}}
 void phaseC(int d){ // buildings stop absorbC each
  while(C.absorbC&&d>0&&nb()&&(wouldKill(0,d)||d>=3)){int k=worst();if(k==DEF){d-=C.absorbC*bl[DEF];lose(DEF);}else{d-=C.absorbC;lose(k);}if(!C.multiB)break;}damage(0,max(0,d));}
 bool ok(){return no()>=1;}
 void finale(){fin=true;src=SRC_IT;t=12;split=false;for(int k=0;k<3;k++)z.cubes[k]=cube[k];for(int k=0;k<6;k++)z.b[k]=bl[k]>0;z.atk=attack(0,false);z.surv=S;for(auto&x:u)if(x.al){z.alive12++;z.hp+=x.hp;z.oalive12+=x.orig;}
  int it=C.forceIT>=0?C.forceIT:r.d(6);z.it=it;static const int nm[]={DEF,FOO,INF_,COM,CLA,LOD};
  z.phase=1;{int k=nm[it];if(bl[k])lose(k);else{int m=0;for(int i=0;i<2;i++){int q=worst();if(q>=0)lose(q);else m++;}damage(0,m*C.missDmg);}}
  if(!ok())return;
  if(it==0){int d=C.tA-strike(0,C.tA);campDmg(0,d);}
  if(it==1)for(int k=0;k<3;k++){int l=(cube[k]+1)/2;spend(k,l);}
  if(it==2)spend(R,min(C.plagA,cube[R]));
  if(it==3)S=max(0,S-3);
  if(!ok())return;if(C.breathers)breather();z.phase=2;
  if(it==0){air(0);if(ok())air(0);}
  if(it==1)campDmg(0,C.phaseB);
  if(it==2){int k=min(C.phaseB,cube[R]);spend(R,k);damage(0,C.phaseB-k);}
  if(it==3){for(auto&x:u)if(x.al&&x.c!=JOK)x.low=true;}
  if(it==4){campDmg(0,C.phaseB);if(ok()){int d=C.phaseB-strike(0,C.phaseB);campDmg(0,d);}}
  if(it==5){int d=C.ldB-attack(0,false,true);campDmg(0,d);}
  if(!ok())return;if(C.breathers)breather();z.phase=3;
  if(it==0){int h=C.titanHp,d=4,c=1;while(h>0&&ok()){if(nb()>=c&&(c<=1||wouldKill(0,d)||d>=8)){for(int i=0;i<c;i++)lose(worst());}else damage(0,d);if(!ok())break;h-=strike(0,h);if(d<16)d*=2,c++;}}
  if(it==1){int d=C.greyC;int T=cube[0]+cube[1]+cube[2];int k=min(d,T);d-=k;phaseC(d);}
  if(it==2){S=max(0,S-0);vector<U*>o;for(auto&x:u)if(x.al)o.push_back(&x);sort(o.begin(),o.end(),[](U*a,U*b){return a->orig!=b->orig?a->orig>b->orig:a->hp<b->hp;});
    for(auto*x:o)if(cube[R]>=C.plagCost&&x->hp<=C.plagC){spend(R,C.plagCost);}else hit(*x,C.plagC);S=0;}
  if(it==3)phaseC(C.voiceC-strike(0,C.voiceC,false,true));
  if(it==4){if(C.copyTeam){int n=S+cnt(0),m=0;for(auto&x:u)m+=x.al&&!x.tr;int d=C.copyTeam==10?n+m:C.copyTeam==11?attack(0,true):C.copyTeam==12?2*m:C.copyTeam*n;phaseC(d);}else phaseC(C.copC-strike(0,C.copC));}
  if(it==5){air(0);if(ok())phaseC(C.ldC-strike(0,C.ldC));}
  if(no()>=C.needOrig){z.win=true;z.phase=4;}}
 Res run(){for(t=1;t<=11;t++){turn();if(z.lossSrc>=0){z.it=-1;return z;}}finale();return z;}
};
