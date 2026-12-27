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
int main(){initT();s.err=.25;k.err=.75;Cfg c;six(c);c.stay=0;c.acts=2;line("2act six",c);
 {Cfg d=c;d.maxhp[JOK]=d.maxhp[HEA]=2;line("J H stay 2",d);}
 {Cfg d=c;d.cap=2;line("cap2",d);}
 {Cfg d=c;d.cap=2;d.maxhp[JOK]=d.maxhp[HEA]=2;line("cap2 + JH2",d);}
 {Cfg d=c;d.breathers=0;line("no breather",d);}
 for(int e:{2,4,6}){Cfg d=c;d.titanHp+=e;d.greyC+=e;d.voiceC+=e;d.copC+=e;d.ldC+=e;char b[40];sprintf(b,"IT C +%d",e);line(b,d);d.maxhp[JOK]=d.maxhp[HEA]=2;strcat(b," JH2");line(b,d);}
 {Cfg d=c;int m=0;(void)m;for(int a=1;a<=2;a++){d.acts=a;auto v=play(d,s,60000);double b=0,hu=0;for(auto&x:v){b+=x.built;hu+=x.hunger;}printf("acts %d built %.2f hungry months %.2f\n",a,b/60000,hu/60000);}}
 // invariants
 {Cfg d=c;Pol p=s;p.err=.5;long bad=0;for(int i=0;i<20000;i++){Game g(d,p,i+1,TEAMS[i%15]);for(g.t=1;g.t<=11;g.t++){g.turn();if(g.z.lossSrc>=0)break;int mains=0;for(auto&x:g.u)if(x.al){mains++;if(x.hp<1||x.hp>x.mx||x.out)bad++;}if(mains>4||g.So||g.S<0)bad++;int q[3];int start[3]={35,10,6};for(int j=0;j<3;j++){if(g.cube[j]<0||g.bag[j]<0||g.used[j]<0)bad++;q[j]=g.cube[j]+g.bag[j]+g.used[j]+0;if(q[j]>start[j])bad++;}}}printf("violations %ld\n",bad);}
}