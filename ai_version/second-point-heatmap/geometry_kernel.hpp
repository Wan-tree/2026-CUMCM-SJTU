#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <chrono>
using namespace std;
const double PI=acos(-1.0); double d=1.005*PI/180;
struct P { double x,y; P operator+(P b)const{return{x+b.x,y+b.y};} P operator-(P b)const{return{x-b.x,y-b.y};} P operator*(double b)const{return{x*b,y*b};} };
double dot(P a,P b){return a.x*b.x+a.y*b.y;}
double norm(P a){return hypot(a.x,a.y);}
using Poly=vector<P>;
Poly clip(const Poly&p,P n,double t){Poly o;if(p.empty())return o;P a=p.back();double va=dot(n,a)-t;for(P b:p){double vb=dot(n,b)-t;if((va<0&&vb>0)||(va>0&&vb<0))o.push_back(a+(b-a)*(va/(va-vb)));if(vb<=1e-10)o.push_back(b);a=b;va=vb;}return o;}
Poly wedge(Poly p,P q,double th,double delta=d){P n={sin(th-delta),-cos(th-delta)};p=clip(p,n,dot(n,q));n={-sin(th+delta),cos(th+delta)};return clip(p,n,dot(n,q));}
Poly initial(double arcstep){Poly p={{0,0},{1500,1500*tan(d)},{1500,-1500*tan(d)}};if(arcstep>0){int N=ceil(2*d/(arcstep*PI/180));for(int i=0;i<=N;i++){double t=-d+2*d*i/N;p=clip(p,{cos(t),sin(t)},1500);}}return p;}
struct Circle{P c;double r;};
Circle pairc(P a,P b){return {(a+b)*.5,norm(a-b)*.5};}
Circle trip(P a,P b,P c){P u=b-a,v=c-a;double det=2*(u.x*v.y-u.y*v.x);if(abs(det)<1e-14){Circle best=pairc(a,b);for(auto cc:{pairc(a,c),pairc(b,c)})if(cc.r>best.r)best=cc;return best;}double U=dot(u,u),V=dot(v,v);P cen=a+P{(U*v.y-V*u.y)/det,(u.x*V-v.x*U)/det};return {cen,norm(cen-a)};}
Circle mec(const Poly&p){Circle c={{0,0},-1};for(int i=0;i<(int)p.size();i++)if(norm(p[i]-c.c)>c.r+1e-9){c={p[i],0};for(int j=0;j<i;j++)if(norm(p[j]-c.c)>c.r+1e-9){c=pairc(p[i],p[j]);for(int k=0;k<j;k++)if(norm(p[k]-c.c)>c.r+1e-9)c=trip(p[i],p[j],p[k]);}}for(P z:p)c.r=max(c.r,norm(z-c.c));return c;}
double rectangle(const Poly&p){if(p.empty())return 0;double best=1e99;for(int i=0;i<(int)p.size();i++)for(int j=0;j<i;j++){P u=p[i]-p[j];double le=norm(u);if(le<1e-9)continue;u=u*(1/le);P v={-u.y,u.x};double xl=1e99,xh=-1e99,yl=1e99,yh=-1e99;for(P z:p){double x=dot(u,z),y=dot(v,z);xl=min(xl,x);xh=max(xh,x);yl=min(yl,y);yh=max(yh,y);}best=min(best,min(hypot((xh-xl)/4,(yh-yl)/2),hypot((xh-xl)/2,(yh-yl)/4)));}return best==1e99?0:best;}
double orient(const Poly&p,double ang){P n={cos(ang),sin(ang)};double lo=1e99,hi=-1e99;for(P z:p){lo=min(lo,dot(n,z));hi=max(hi,dot(n,z));}double L=0,R=0;for(int it=0;it<30;it++){double t=(lo+hi)/2;L=mec(clip(p,n,t)).r;R=mec(clip(p,n*(-1),-t)).r;if(L<R)lo=t;else hi=t;}return max(L,R);}
template<class F> double golden(F f,double a,double b,bool maximize=false,int its=28){double g=(sqrt(5.)-1)/2,c=b-g*(b-a),e=a+g*(b-a),fc=f(c),fe=f(e);for(int it=0;it<its;it++){if((fc<fe)!=maximize){b=e;e=c;fe=fc;c=b-g*(b-a);fc=f(c);}else{a=c;c=e;fc=fe;e=a+g*(b-a);fe=f(e);}}return (a+b)/2;}
double twocenter(const Poly&p,int n=16){if(p.size()<2)return 0;vector<double> ys(n);double best=1e99;for(int i=0;i<n;i++)best=min(best,ys[i]=orient(p,i*PI/n));for(int i=0;i<n;i++)if(ys[i]<=ys[(i+n-1)%n]&&ys[i]<=ys[(i+1)%n]){double x=golden([&](double a){return orient(p,a);},(i-1.)*PI/n,(i+1.)*PI/n);best=min(best,orient(p,x));}return best;}
