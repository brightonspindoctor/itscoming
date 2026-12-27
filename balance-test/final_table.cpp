#include "run.hpp"
static Pol s,k;
static void line(const char*n,const Cfg&c,int N=60000){auto a=play(c,s,N),b=play(c,k,N);double d=0,yd=0,re=0,o=0,at=0,sv=0;int iw[6]={},in[6]={};for(auto&x:a){d+=x.deaths;if(x.it>=0){re++;yd+=4-x.oalive12;at+=x.atk;sv+=x.surv;in[x.it]++;iw[x.it]+=x.win;}else yd+=4;}
 printf("%-34s %.1f / %.1f reach %.1f deaths %.2f orig lost by m12 %.2f atk %.1f surv %.1f IT",n,wr(a),wr(b),100*re/N,d/N,yd/N,at/re,sv/re);for(int i=0;i<6;i++)printf(" %.0f",100.0*iw[i]/max(1,in[i]));puts("");}
static void ev2(Cfg&c){for(int i=0;i<4;i++)c.evS[i]=c.evE[i]=1;}
static void hard(Cfg&c){c.patrolHit=c.patrolN=5;c.dogs=5;c.hk=9;c.hkD=5;c.airD=3;}
static void boss(Cfg&c){c.absorbC=0;c.phaseB=5;c.tA=8;c.ldB=9;c.titanHp=24;c.greyC=26;c.plagC=3;c.voiceC=22;c.copC=26;c.ldC=26;}

static const char*cn[]={"Hunter","Joker","Healer","Builder","Farmer","Teacher"};
static void cls(const char*n,const Cfg&P){double w[6]={},tot=0,mn=100,mx=0;for(int t=0;t<15;t++){double T=wr(play(P,s,30000,1,t));tot+=T;mn=min(mn,T);mx=max(mx,T);for(int q=0;q<4;q++)w[TEAMS[t][q]]+=T;}printf("%s: teams %.0f to %.0f;",n,mn,mx);for(int i=0;i<6;i++)printf(" %s %+.0f",cn[i],w[i]/10-(tot-w[i])/5);puts("");}

int main(){initT();s.err=.25;k.err=.75;Pol x=s;x.err=1.0;Pol x0=s;x0.err=0;
 Cfg c;line("draft",c);boss(c);line("+bosses",c);c.cap=4;line("+cap4",c);hard(c);line("+attacks",c);ev2(c);line("+two events",c);c.teacherCube=2;line("+teacher no brick",c);c.maxhp[JOK]=c.maxhp[HEA]=3;line("+J H 3",c);cls("final",c);Cfg F=c;
 printf("final: err0 %.0f err1 %.0f\n",wr(play(F,x0,60000)),wr(play(F,x,60000)));
 {Cfg d=F;d.absorbC=4;line("buildings stop 4 in C",d);}{Cfg d=F;d.breathers=0;line("no breather",d);}{Cfg d=F;d.cap=99;line("no survivor limit",d);}{Cfg d=F;d.teacherCube=1;line("teacher can take bricks",d);}{Cfg d=F;hard(d);d.patrolHit=d.patrolN=3;d.dogs=3;d.hk=7;d.hkD=3;d.airD=2;line("old attack cards",d);}{Cfg d=F;d.evS[0]=d.evS[1]=d.evS[3]=1;d.evS[2]=0;d.evE[0]=d.evE[1]=0;d.evE[2]=d.evE[3]=1;line("old event timing",d);}
 {Pol e=x0;e.size[0]=e.size[1]=e.size[2]=e.size[3]=3;printf("always send 3: %.0f; ",wr(play(F,e,60000)));e.size[0]=e.size[1]=e.size[2]=e.size[3]=2;printf("2: %.0f; ",wr(play(F,e,60000)));e.size[0]=e.size[1]=e.size[2]=e.size[3]=1;printf("1: %.0f\n",wr(play(F,e,60000)));}
}