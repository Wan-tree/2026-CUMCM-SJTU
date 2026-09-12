#define main oldmain
#include "opt.cpp"
#undef main
#include <random>
int main(){mt19937 rng(812);uniform_real_distribution<double> u(-100,100);double diff=0,violation=0;for(int it=0;it<20000;it++){Poly p;int n=3+rng()%6;for(int j=0;j<n;j++)p.push_back({u(rng),u(rng)});Circle c=mec(p);double best=1e99;auto check=[&](Circle x){double rr=0;for(P z:p)rr=max(rr,norm(z-x.c));if(rr<=x.r+1e-7)best=min(best,x.r);};for(P a:p)for(P b:p)check(pairc(a,b));for(int i=0;i<n;i++)for(int j=0;j<i;j++)for(int k=0;k<j;k++)check(trip(p[i],p[j],p[k]));diff=max(diff,abs(best-c.r));for(P z:p)violation=max(violation,norm(z-c.c)-c.r);}printf("MEC random cases=20000 max difference %.12g max coverage violation %.12g\n",diff,violation);for(auto p:vector<Poly>{{{0,0},{80,0}},{{0,0},{40,0},{40,40},{0,40}},{{0,0},{60,0},{60,20},{0,20}}})printf("two radius %.9f\n",twocenter(p,96));}
