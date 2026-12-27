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
int main(){initT();s.err=.25;k.err=.75;Pol s0=s,k0=k;
 for(int pk=0;pk<2;pk++){Cfg c;if(pk)six(c);puts(pk?"== WITH SIX":"== RULES AS THEY ARE");
  s=s0;k=k0;line("1 act, one stays (old test)",c);c.stay=0;line("1 act, nobody need stay",c);
  c.acts=2;s.scav2=k.scav2=0;line("2 act, scavs then work",c);s.scav2=k.scav2=1;line("2 act, scavs draw twice",c);
  puts("party size sweep (careful/careless)");
  for(int a=1;a<=2;a++)for(int sc=1;sc>=(a==2?0:1);sc--)for(int n=1;n<=6;n++){if(n==5)continue;Cfg d=c;d.acts=a;s=s0;k=k0;for(int i=0;i<4;i++)s.size[i]=k.size[i]=n;s.scav2=k.scav2=sc;printf("  acts %d draw2 %d size %d: %.1f / %.1f\n",a,sc,n,wr(play(d,s,30000)),wr(play(d,k,30000)));}
 }}
