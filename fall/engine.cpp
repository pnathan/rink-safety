#include <mujoco/mujoco.h>
#include <cmath>
#include <algorithm>
using namespace std;
extern "C" int simulate(mjModel*m,mjData*d,double*p,double*out,int cap){
 int h=mj_name2id(m,mjOBJ_BODY,"head"),neck=mj_name2id(m,mjOBJ_JOINT,"neck"),tw=mj_name2id(m,mjOBJ_JOINT,"turn");
 double f=0,df=0,first=-1,scale=1,dt=p[0],fine=-1,body=-1;
 int i=0;
 while(d->time<1.35 && i<cap){
  double t=d->time;
  mju_zero(d->qfrc_applied,m->nv);
  mj_step1(m,d);
  double *R=d->xmat+9*h,*x=d->xipos+3*h;
  double a[]={-.01*R[6],-.078*.078*R[7],-.115*.115*R[8]};
  double radius=sqrt(-mju_dot3(a,R+6));
  mju_scl3(a,a,1/radius);
  a[2]+=p[1];
  double r[3],pt[3],v[6],c[3],w[3];mju_mulMatVec3(r,R,a);mju_add3(pt,x,r);
  mj_objectVelocity(m,d,mjOBJ_XBODY,h,v,0);
  // XBODY origin at skull centre
  mju_cross(c,v,r);mju_addTo3(c,v+3);mju_mulMatTVec3(w,R,v);
  double dep=-pt[2]-f,rate=-c[2]-df;
  if(fine<0 && (pt[2]<.18 || t>.95)) fine=t;
  double step=fine<0?dt*10:dt;
  m->opt.timestep=step;
  double N=0;
  if(dep>0){
   if(first<0){first=t;scale=max(.75,rate);}
   N=p[2]*pow(dep,p[3])*max(0.,1+p[4]*rate/scale);
   double drag=-N*p[5]/sqrt(c[0]*c[0]+c[1]*c[1]+.0009);
   double F[]={drag*c[0],drag*c[1],N};
   mj_applyFT(m,d,F,nullptr,pt,h,d->qfrc_applied);
  }
  // Internal torques, ramped neck flexion and torso twist, opposed by passive springs.
  double ramp=clamp((t-p[6])/.08,0.,1.);
  d->qfrc_applied[m->jnt_dofadr[neck]]+=ramp*p[7];
  d->qfrc_applied[m->jnt_dofadr[tw]]+=ramp*p[8];
  int hits=0;
  for(int j=0;j<d->ncon;j++){
   int id=max(d->contact[j].geom[0],d->contact[j].geom[1]);
   hits|=(int)m->geom_user[id];
  }
  if(body<0 && (hits&15))body=t;
  double row[]={t,v[3],v[4],v[5],w[0],w[1],w[2],N,(double)hits,f,x[2],pt[2],R[6],R[7],R[8],c[0],c[1],c[2],d->qpos[m->jnt_qposadr[neck]],d->qpos[m->jnt_qposadr[tw]]};
  copy(row,row+20,out);out+=20;i++;
  mj_step2(m,d);
  if(p[9]==1){df+=step*(N-5e6*f-2800*df)/8;f+=step*df;}
  if(p[9]==2){
   double z=max(0.,f/.0508),P=16.4*z*z+1.4*pow(max(0.,z-.25),2)+p[11]*pow(max(0.,z-.5),4);
   double S=(2*3.14159265*.09*.0508*6894.757*p[10]*P+2e7*max(0.,f-.95*.0508))*max(0.,1+p[12]*df/scale);
   df+=step*(N-S)/.08;f+=step*df;
  }
  if(first>=0 && t>first+.10)break;
  if(first<0 && body>=0 && t>body+.45)break;
 }
 return i;
}
