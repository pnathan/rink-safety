#include <cmath>
#include <algorithm>
using namespace std;
double pos(double x){return max(x,0.);}
struct Body{
 double x=0,v=0;
 void step(double a,double dt){v+=a*dt;x+=v*dt;}
};
// SI. q positive into surface. Forces evaluated once per symplectic Euler step.
extern "C" void run(double*p,double*out,int n,int stride){
 double dt=p[0],m=p[1],I=p[2],M=p[3],H=p[4],S=p[5],R=p[6],fill=p[7],
 D=p[8],K=p[9],C=p[10],mf=p[11],kf=p[12],cf=p[13],mu=p[14],
 b=p[15],slip=p[16],limit=p[17],ks=p[18],pad=p[19],neck=p[20],
 vn=p[21],vt=p[22],w=p[23],g=p[24],r=p[25],rec=p[26],kn=p[27],cn=p[28],arm=p[29],rot=p[30],torso=p[31];
 Body body{0,vn+arm*w},h{0,vn},back{0,vn},shell{0,vn},floor,x{0,vt},a{0,w},s{0,w};
 double mp=.16*M,ms=M-mp,J=.65*M*r*r,peak=0,fp=0;
 // Integral of normalized local stress over compressive strain
 auto primitive=[D](double e){
   double y=.045,t=pos(e-y),u=pos(e-D);
   return .5*pow(min(e,y),2)/y+t+.16*t*t+40*u*u*u*u;
 };
 for(int i=0;i<n;i++){
   double z=pos(h.x-back.x),e=pos(back.x-shell.x)/H;
   double P=z>0?pos(1.6e5*z+2.6e6*pos(z-.65*pad)+2e7*pos(z-.92*pad)+5e8*pos(z-.96*pad)+65*(h.v-back.v)):0;
   // Paraboloid contact, integrate all annuli up to radius 60 mm
   if(e>=peak){
     peak=e;
     fp=6.283185307*R*H*fill*S*(primitive(e)-primitive(pos(e-.0018/(R*H))));
   }
   double F=peak>0?fp*pos(1-(peak-e)/(rec*peak)):0;
   double d=shell.x+b*s.x-floor.x,vd=shell.v+b*s.v-floor.v;
   double N=d>0?pos(K*d+C*vd):0;
   double T=-mu*N*tanh((x.v+r*s.v)/.05);
   double u=.09*(s.x-a.x),du=.09*(s.v-a.v);
   double tether=ks*u+18*du+3e5*copysign(pos(abs(u)-limit),u);
   double Q=.09*(tether+slip*P*tanh(du/.05));
   double neckTorque=-neck*(rot*(a.x-w*i*dt)+.45*(a.v-w));
   double L=neck*(kn*(body.x-h.x-arm*a.x)+cn*(body.v-h.v-arm*a.v));
   neckTorque+=arm*L;
   double alpha=(Q+neckTorque)/I,ax=T/(m+M);
   if(i%stride==0){
     double row[]={i*dt,(P-L)/m,ax,alpha,a.v,e,z,floor.x,N,T,u,h.v,s.v,d,F,a.x};
     copy(row,row+16,out);out+=16;
   }
   body.step(g-L/torso,dt);
   h.step(g-(P-L)/m,dt);back.step(g+(P-F)/mp,dt);shell.step(g+(F-N)/ms,dt);
   floor.step((N-kf*floor.x-cf*floor.v)/mf,dt);
   x.step(ax,dt);a.step(alpha,dt);s.step((r*T-b*N-Q)/J,dt);
 }
}
