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
static void ph(const char*n,Cfg c){line(n,c);cls(n,c);for(int i=0;i<6;i++){Cfg d=c;d.forceIT=i;auto v=play(d,s,60000);double p[5]={},de=0;for(auto&x:v){for(int j=0;j<5;j++)p[j]+=x.dph[j];}printf("  %s %.0f/%.0f character deaths A %.2f B %.2f C %.2f\n",in_[i],wr(v),wr(play(d,k,60000)),p[1]/6e4,p[2]/6e4,p[3]/6e4);}}
int main(){initT();s.err=.25;k.err=.75;Cfg c;c.stay=0;c.lodRest=1;boss(c);c.cap=4;c.titanHp=30;c.voiceC=20;c.ldC=25;c.copyTeam=11;c.teacherCube=3;ph("teacher food only",c);
 for(int q:{20,22,24,25,26,27,28}){Cfg d=c;d.forceIT=0;d.titanHp=q;printf("titan %d: %.0f/%.0f\n",q,wr(play(d,s,60000)),wr(play(d,k,60000)));}
 for(int q:{24,25,26}){Cfg d=c;d.titanHp=q;char b[30];sprintf(b,"whole game titan %d",q);line(b,d);cls(b,d);}
 for(int b=0;b<2;b++){Cfg d=c;d.forceIT=0;auto v=play(d,s,60000);(void)b;double t[2]={},n[2]={};for(int i=0;i<60000;i++){bool te=false;for(int q=0;q<4;q++)te|=TEAMS[i%15][q]==TEA;t[te]+=v[i].win;n[te]++;}printf("titan30 with teacher %.0f without %.0f\n",100*t[1]/n[1],100*t[0]/n[0]);break;}}