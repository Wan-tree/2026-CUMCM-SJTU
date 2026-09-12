// Research geometry worker. Python is the user-facing entry point.
// Each output circle covers a complete half-polygon, not just assigned vertices.
#include "geometry_kernel.hpp"
#include <iostream>
#include <iomanip>
#include <queue>
#include <string>
#include <random>
struct Options {double angle_step=1, arc_step=.1, tolerance=.05; int directions=16; bool certify=true;};
bool inside(const Poly&p,P q){bool pos=false,neg=false;for(size_t i=0;i<p.size();i++){P a=p[i],b=p[(i+1)%p.size()];double cross=(b.x-a.x)*(q.y-a.y)-(b.y-a.y)*(q.x-a.x);pos|=cross>1e-8;neg|=cross< -1e-8;}return !(pos&&neg);}
pair<double,double> angle_range(const Poly&p,P q){
    if(inside(p,q))return{-PI,PI};
    vector<double> a;for(P z:p){double t=atan2(z.y-q.y,z.x-q.x);if(t<0)t+=2*PI;a.push_back(t);}
    sort(a.begin(),a.end());double gap=-1;size_t cut=0;
    for(size_t i=0;i<a.size();i++){double next=i+1<a.size()?a[i+1]:a[0]+2*PI;if(next-a[i]>gap){gap=next-a[i];cut=i;}}
    double lo=a[(cut+1)%a.size()],hi=a[cut];if(hi<lo)hi+=2*PI;return{lo-d,hi+d};
}
struct Answer {double estimate,upper,theta;int splits;};
Answer solve(P q,const Poly&p,const Options&o){
    auto [lo,hi]=angle_range(p,q);
    auto value=[&](double th,double half){Poly z=wedge(p,q,th,half);return z.empty()?0.:twocenter(z,o.directions);};
    int N=max(1,int(ceil((hi-lo)/(o.angle_step*PI/180))));vector<double> xs;
    for(int i=0;i<=N;i++)xs.push_back(lo+(hi-lo)*i/N);
    for(P z:p){double t=atan2(z.y-q.y,z.x-q.x);for(int k=-2;k<=2;k++)for(int sign:{-1,1}){double e=t+2*k*PI+sign*d;if(e>=lo&&e<=hi)xs.push_back(e);}}
    sort(xs.begin(),xs.end());xs.erase(unique(xs.begin(),xs.end(),[](double a,double b){return abs(a-b)<1e-12;}),xs.end());
    vector<double> ys;Answer out{0,0,lo,0};
    for(double x:xs){double y=value(x,d);ys.push_back(y);if(y>out.estimate){out.estimate=y;out.theta=x;}}
    vector<pair<double,int>> peaks;
    for(int i=1;i+1<int(xs.size());i++)if(ys[i]>=ys[i-1]&&ys[i]>=ys[i+1])peaks.push_back({ys[i],i});
    sort(peaks.rbegin(),peaks.rend());
    for(size_t k=0;k<min(size_t(8),peaks.size());k++){int i=peaks[k].second;double t=golden([&](double x){return value(x,d);},xs[i-1],xs[i+1],true,24),v=value(t,d);if(v>out.estimate){out.estimate=v;out.theta=t;}}
    if(!o.certify){out.upper=nan("");return out;}
    struct Bin{double u,l,h;bool operator<(const Bin&b)const{return u<b.u;}};
    priority_queue<Bin> bins;
    auto add=[&](double l,double h){double u=value((l+h)/2,d+(h-l)/2);bins.push({u,l,h});};
    // Each enlarged wedge contains every feasible set for the entire angle bin.
    for(int i=0;i<N;i++)add(lo+(hi-lo)*i/N,lo+(hi-lo)*(i+1)/N);
    while(!bins.empty()&&bins.top().u>out.estimate+o.tolerance&&out.splits<20000){
        auto b=bins.top();if(b.h-b.l<1e-12)break;bins.pop();double mid=(b.l+b.h)/2;
        add(b.l,mid);add(mid,b.h);out.splits++;
    }
    out.upper=bins.empty()?0:bins.top().u;
    // Add a small floating-point guard; this is not directed-rounding interval arithmetic.
    out.upper+=1e-6;
    return out;
}
int selftest(){
    mt19937 rng(812);uniform_real_distribution<double> u(-100,100);double worst=0;
    for(int it=0;it<1000;it++){Poly p;int n=3+rng()%6;for(int j=0;j<n;j++)p.push_back({u(rng),u(rng)});Circle c=mec(p);double best=1e99;
        auto chk=[&](Circle cc){double rr=0;for(P z:p)rr=max(rr,norm(z-cc.c));if(rr<=cc.r+1e-7)best=min(best,cc.r);};
        for(P a:p)for(P b:p)chk(pairc(a,b));for(int i=0;i<n;i++)for(int j=0;j<i;j++)for(int k=0;k<j;k++)chk(trip(p[i],p[j],p[k]));
        worst=max(worst,abs(best-c.r));}
    if(worst>1e-6)return 3;
    vector<Poly> ps={{{0,0},{80,0}},{{0,0},{40,0},{40,40},{0,40}},{{0,0},{60,0},{60,20},{0,20}}};
    vector<double> want={20,sqrt(500.),sqrt(325.)};
    for(int i=0;i<3;i++)if(abs(twocenter(ps[i],32)-want[i])>1e-5)return 4;
    Poly p=initial(.1);auto r=angle_range(p,{750,0});if(abs(r.second-r.first-2*PI)>1e-10)return 5;
    std::cout<<"PASS: MEC vs exhaustive circles; line/square/rectangle covers; interior point has 360-degree observations.\n";return 0;
}
int main(int argc,char**argv){
    if(argc>1&&string(argv[1])=="--self-test")return selftest();
    if(argc!=7){cerr<<"usage: engine delta_deg angle_step_deg arc_step_deg directions radius_tolerance certify\n";return 2;}
    d=atof(argv[1])*PI/180;Options o;o.angle_step=atof(argv[2]);o.arc_step=atof(argv[3]);o.directions=atoi(argv[4]);o.tolerance=atof(argv[5]);o.certify=atoi(argv[6])!=0;
    Poly p=initial(o.arc_step);int id;double a,b;
    cout<<setprecision(12);
    while(cin>>id>>a>>b){Answer z=solve({a,b},p,o);cout<<id<<","<<a<<","<<b<<","<<z.estimate<<","<<z.upper<<","<<z.theta*180/PI<<","<<z.splits<<"\n";}
    return 0;
}
