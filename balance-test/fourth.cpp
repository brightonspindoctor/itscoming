#include "run.hpp"
static Pol s,k;
static void line(const char*n,const Cfg&c,int N=60000){auto a=play(c,s,N),b=play(c,k,N);double d=0,yd=0,re=0,o=0,at=0,sv=0;int iw[6]={},in[6]={};for(auto&x:a){d+=x.deaths;if(x.it>=0){re++;yd+=4-x.oalive12;at+=x.atk;sv+=x.surv;in[x.it]++;iw[x.it]+=x.win;}else yd+=4;}
 printf("%-34s %.1f / %.1f reach %.1f deaths %.2f orig lost by m12 %.2f atk %.1f surv %.1f IT",n,wr(a),wr(b),100*re/N,d/N,yd/N,at/re,sv/re);for(int i=0;i<6;i++)printf(" %.0f",100.0*iw[i]/max(1,in[i]));puts("");}
static void ev2(Cfg&c){for(int i=0;i<4;i++)c.evS[i]=c.evE[i]=1;}
static void hard(Cfg&c){c.patrolHit=c.patrolN=5;c.dogs=5;c.hk=9;c.hkD=5;c.airD=3;}
static void boss(Cfg&c){c.absorbC=0;c.phaseB=5;c.tA=8;c.ldB=9;c.titanHp=24;c.greyC=26;c.plagC=3;c.voiceC=22;c.copC=26;c.ldC=26;}

static const char*cn[]={"Hunter","Joker","Healer","Builder","Farmer","Teacher"};
static void cls(const char*n,const Cfg&P){double w[6]={},tot=0,mn=100,mx=0;for(int t=0;t<15;t++){double T=wr(play(P,s,30000,1,t));tot+=T;mn=min(mn,T);mx=max(mx,T);for(int q=0;q<4;q++)w[TEAMS[t][q]]+=T;}printf("%s: teams %.0f to %.0f;",n,mn,mx);for(int i=0;i<6;i++)printf(" %s %+.0f",cn[i],w[i]/10-(tot-w[i])/5);puts("");}


static void six(Cfg&c){boss(c);c.cap=4;hard(c);ev2(c);c.teacherCube=2;c.maxhp[JOK]=c.maxhp[HEA]=3;}
static const char*in_[]={"Titan","Grey","Plague","Voice","Copies","LongDark"};
int main(){initT();s.err=.25;k.err=.75;Cfg c;c.stay=0;c.lodRest=1;line("now, 1 action",c);{Cfg d=c;boss(d);line("+ IT only",d);}{Cfg d=c;d.cap=4;line("+ cap only",d);}boss(c);c.cap=4;line("1 and 2",c);cls("1 and 2",c);
 {Pol x=s;x.err=0;Pol y=s;y.err=1;printf("perfect %.0f random %.0f\n",wr(play(c,x,60000)),wr(play(c,y,60000)));}
 for(int i=0;i<6;i++){Cfg d=c;d.forceIT=i;auto v=play(d,s,60000),w=play(d,k,60000);double de=0,ph[5]={};long L=0;for(auto&x:v){de+=x.dead[SRC_IT];ph[x.phase]++;}printf("%s %.0f/%.0f deaths in IT %.2f; lost in A %.1f B %.1f C %.1f",in_[i],wr(v),wr(w),de/60000,ph[1]/600,ph[2]/600,ph[3]/600);
  for(int b=0;b<6;b++){double y=0,yn=0,n0=0,nn=0;for(auto&x:v)if(x.it>=0){if(x.b[b]){y+=x.win;yn++;}else{n0+=x.win;nn++;}}printf(" b%d:%.0f/%.0f(%.0f%%)",b,100*y/max(1.,yn),100*n0/max(1.,nn),100*yn/60000);}puts("");}
}