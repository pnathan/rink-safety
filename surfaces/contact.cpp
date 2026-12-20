#include <algorithm>
#include <cmath>
using namespace std;
struct V{
 double x=0,y=0,z=0;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(double s)const{return{x*s,y*s,z*s};}
 double dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 double norm()const{return sqrt(dot(*this));}
 V cross(V a)const{return{y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 V unit()const{return *this*(1/norm());}
};
struct Frame{
 V x{1,0,0},y{0,1,0},z{0,0,1};
 V world(V a){return x*a.x+y*a.y+z*a.z;}
 V local(V a){return{x.dot(a),y.dot(a),z.dot(a)};}
 void step(V dw){
  x=(x+dw.cross(x)).unit();y=y+dw.cross(y);
  z=x.cross(y).unit();y=z.cross(x);
 }
};
// SI, positive z toward floor. Principal axes at onset: longitudinal, lateral, posterior.
extern "C" void solve(double*p,double*out,int n,int stride){
 double dt=p[0],m=p[1],M=225*.45359237-m,k=p[2],power=p[3],loss=p[4],
 speed=p[5],mu=p[8],neck=p[11],mf=p[12],kf=p[13],cf=p[14],gap=p[15],g=p[16];
 V v{p[6],0,speed},w{p[17],p[7],0},h{},axis{0,0,1},grav{0,0,g},anchor{-.075,0,0};
 V body=anchor,u=v+w.cross(anchor),offset{p[9],p[10],0};
 // Principal inertia scales with mass. World angular momentum evolves under external moments.
 V I=V{.0159,.0242,.022}*(m/4.54),L{0,I.y*w.y,0};
 Frame R;
 double co=cos(p[18]),si=sin(p[18]),th=p[19];
 R.y={0,co,si};R.z={0,-si,co};
 V init=R.local(w);
 L=R.world({I.x*init.x,I.y*init.y,I.z*init.z});
 double start=offset.y*si+sqrt(.078*.078*si*si+.10*.10*co*co);
 // Integrated pressure over a paraboloidal footprint, radius of curvature 90 mm.
 auto mat=[&](double x){
   double t=max(0.,x/th),m=max(0.,t-.25),q=max(0.,t-.50);
   double P=16.4*t*t+1.4*m*m+p[21]*q*q*q*q;
   return 2*3.14159265*.09*th*6894.757*p[20]*P+2e7*max(0.,x-.95*th);
 };
 double f=0,df=0,J=0,W=0;
 for(int i=0;i<n;i++){
  V a=R.local(axis),s{.115*.115*a.x,.078*.078*a.y,.10*.10*a.z};
  V r=R.world(offset+s*(1/sqrt(a.dot(s))));
  V vc=v+w.cross(r);double d=h.z+r.z-start-f,rate=vc.z-df;
  double elastic=d>0?k*pow(d,power):0;
  double N=elastic*max(0.,1+loss*rate/speed);
  V slip{vc.x,vc.y,0},T=slip*(-mu*N/sqrt(slip.dot(slip)+.03*.03)),F=T-axis*N;
  V b=R.world(anchor),e=body-h-b,de=u-v-w.cross(b);
  V A=(e*5000+de*286)*neck;
  double B=body.z>gap?max(0.,240000*(body.z-gap)+2500*u.z):0;
  V torque=r.cross(F)+b.cross(A),acc=(F+A)*(1/m);
  V lb=R.local(L),al=R.local(torque)-R.local(w).cross(lb);
  if(i%stride==0){
   double row[]={dt*i,N,acc.norm(),al.x/I.x,al.y/I.y,al.z/I.z,d,f,B,v.z,J,W,w.norm(),A.norm(),h.z};
   copy(row,row+15,out);out+=15;
  }
  J+=dt*N; W+=dt*((N-elastic)*rate-T.dot(slip)+neck*286*de.dot(de)+cf*df*df);
  u=u+(grav-(A+axis*B)*(1/M))*dt;body=body+u*dt;
  v=v+(grav+acc)*dt;h=h+v*dt;
  if(mf>0){
 double support=th>0?mat(f)*max(0.,1+p[22]*df/speed):kf*f+cf*df;
 df+=dt*(N-support)/mf; f+=dt*df;
 }
  L=L+torque*dt;R.step(w*dt);lb=R.local(L);
  w=R.world({lb.x/I.x,lb.y/I.y,lb.z/I.z});
 }
}
