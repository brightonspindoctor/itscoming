#include "g.hpp"
#include <thread>
static int TEAMS[15][4];static void initT(){int n=0;for(int a=0;a<6;a++)for(int b=a+1;b<6;b++)for(int c=b+1;c<6;c++)for(int d=c+1;d<6;d++){int q[4]={a,b,c,d};memcpy(TEAMS[n++],q,sizeof q);}}
template<class F>void par(int N,F f){vector<thread>v;for(int k=0;k<4;k++)v.emplace_back([=]{for(int i=k;i<N;i+=4)f(i);});for(auto&x:v)x.join();}
static vector<Res> play(const Cfg&c,const Pol&p,int N,uint64_t base=1,int team=-1){vector<Res>o(N);par(N,[&](int i){Game g(c,p,base+i/15+7919ull*(i%15),TEAMS[team<0?i%15:team]);o[i]=g.run();});return o;}
static double wr(const vector<Res>&v){double n=0;for(auto&x:v)n+=x.win;return 100*n/v.size();}
