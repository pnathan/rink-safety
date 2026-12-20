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
 double mp=M>1.4?.04:.16*M,ms=M-mp,J=.65*M*r*r,peak=0,fp=0;
 // Integral of normalized local stress over compressive strain
 auto primitive=[D](double e){
   double y=.045,t=pos(e-y),u=pos(e-D);
   return .5*pow(min(e,y),2)/y+t+.16*t*t+40*u*u*u*u;
 };
 // Gas pressure in Pa (absolute inside polytropic term), projected area with rounded entry.
 double Hbag=p[32],gauge=p[33],A=p[34],beta=p[35],loss=p[36],mode=p[37],maxD=0;
 auto gas=[&](double depth,double speed){
   if(depth<=0)return 0.;
   maxD=max(maxD,depth);
   double f=depth/Hbag,frac=min(f,1.);
   // A(x)=A*(1-exp(-x/(0.18H))). Its integral is displaced volume.
   double fill=1-exp(-frac/.18);
   double volumeRatio=1-beta*(frac-.18*fill);
   double force=A*fill*((101325+gauge)*pow(volumeRatio,-1.32)-101325);
   if(speed<0)force*=1-loss*min(-speed/.25,1.);
   return force+1.5e7*pos(depth-.90*Hbag);
 };
 for(int i=0;i<n;i++){
   double z=pos(h.x-back.x),e=pos(back.x-shell.x)/H;
   double P=z>0?pos(1.6e5*z+2.6e6*pos(z-.65*pad)+2e7*pos(z-.92*pad)+5e8*pos(z-.96*pad)+1e9*pos(z-.984*pad)+65*(h.v-back.v)):0;
   // Paraboloid contact, integrate all annuli up to radius 60 mm
   if(e>=peak){
     peak=e;
     fp=6.283185307*R*H*fill*S*(primitive(e)-primitive(pos(e-.0018/(R*H))));
   }
   double F=peak>0?fp*pos(1-(peak-e)/(rec*peak)):0;
   if(mode!=1)F+=1.2e7*pos(H*(e-.84)); // high-strain stop; record every excursion
   if(mode==1)F=gas(back.x-shell.x,back.v-shell.v);
   double d=shell.x+b*s.x-floor.x,vd=shell.v+b*s.v-floor.v;
   double N=d>0?pos(K*d+C*vd):0;
   if(mode==2)N=gas(d,vd);
   double lever=r+(mode==2?pos(Hbag-d):mode==1?pos(Hbag-(back.x-shell.x)):0.);
   double T=-mu*N*tanh((x.v+lever*s.v)/.05);
   double u=.09*(s.x-a.x),du=.09*(s.v-a.v);
   double tether=ks*u+18*du+3e5*copysign(pos(abs(u)-limit),u);
   double Q=.09*(tether+slip*P*tanh(du/.05));
   double neckTorque=-neck*(rot*(a.x-w*i*dt)+.45*(a.v-w));
   double L=neck*(kn*(body.x-h.x-arm*a.x)+cn*(body.v-h.v-arm*a.v));
   neckTorque+=arm*L;
   double alpha=(Q+neckTorque)/I,ax=T/(m+M);
   if(i%stride==0){
     double row[]={i*dt,(P-L)/m,ax,alpha,a.v,e,z,floor.x,N,T,u,h.v,s.v,d,F,a.x,maxD};
     copy(row,row+17,out);out+=17;
   }
   double floorLoad=body.x>p[38]?pos(p[39]*(body.x-p[38])+p[40]*body.v):0;
   body.step(g-(L+floorLoad)/torso,dt);
   h.step(g-(P-L)/m,dt);back.step(g+(P-F)/mp,dt);shell.step(g+(F-N)/ms,dt);
   floor.step((N-kf*floor.x-cf*floor.v)/mf,dt);
   x.step(ax,dt);a.step(alpha,dt);s.step((lever*T-b*N-Q)/J,dt);
 }
}
