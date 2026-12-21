#include "impact.hpp"
#include <map>
#include <tuple>
#ifdef PLATEAU
constexpr double contactPower = 1.;
#else
constexpr double contactPower = 1.5;
#endif
// K has units N/m^exponent. The legacy target is a surrogate calibration,
// never a new experiment. The rear-flat group instead uses the 6 m/s trial.
double matchDrop(double mass,double target,double v) {
  double lo=100.,hi=1e9;
  for(int i=0;i<42;i++){
    double k=(lo+hi)/2;
    if(pulse(v,mass,k,false,1e-6,contactPower).g<target)lo=k;
    else hi=k;
  }
  check(abs(pulse(v,mass,hi,false,1e-6,contactPower).g-target)<.01,"drop fit");
  return hi;
}
struct Profile {
  double kg, clearance, k;
};
int main(){
  ifstream input("screen.tsv");
  ofstream fitted("fits.csv");
  fitted<<"key,profile,k,drop_low,drop_center,drop_high,check_predicted,check_measured\n";
  map<tuple<double,double,double>,int> index;
  vector<Profile> profiles;
  string key;
  int kind,records=0;
  double grams,mm,lo,mid,hi;
  const double speed=sqrt(2*9.80665*1.7272);
  const double flat[]={166,177,184,170},fast[]={263,281,279,244};
  while(input>>key>>kind>>grams>>mm>>lo>>mid>>hi){
    double mass=grams/1000,head=4.45+mass;
    double pred=0,measured=0;
    auto stiffness=[&](int level){
      if(kind==0)return matchDrop(head,level<0?lo:level>0?hi:mid,speed);
      if(kind<4){
        auto b=helmets[kind-1];
        check(abs(mass-b.mass)<1e-6,"helmet mapping");
        return fitLow(b,b.low+level*b.lowSD,contactPower);
      }
      return matchDrop(4.7+mass,flat[kind-4],6);
    };
    double k=stiffness(0);
    if(kind){
      bool ram=kind<4;
      pred=pulse(ram?6.2:9.5,ram?head:4.7+mass,k,ram,1e-6,contactPower).g;
      measured=ram?helmets[kind-1].high:fast[kind-4];
    }
    auto [it,fresh]=index.emplace(make_tuple(mass,mm,k),profiles.size());
    if(fresh)profiles.push_back({mass,mm/1000,k});
    fitted<<key<<','<<it->second<<','<<setprecision(10)<<k;
    for(int level:{-1,0,1}){
      double g=pulse(speed,head,stiffness(level),false,1e-6,contactPower).g;
      fitted<<','<<g;
    }
    fitted<<','<<pred<<','<<measured<<'\n';
    ++records;
  }
  check(records==910,"inventory");
  fitted.close();
  auto base=makeModel(false);
  double G=calibrate();
  vector<string> output(profiles.size());
  cerr<<profiles.size()<<" profiles\n";
#pragma omp parallel for schedule(dynamic)
  for(size_t i=0;i<profiles.size();i++){
    auto p=profiles[i];
    ostringstream rows;
    // Common paired anatomy, late response, straight and twisting falls.
    for(int draw:{0,3,6,9}){
      for(bool twist:{false,true}){
        Case c{draw,Surface::Wood,twist,Control::Reflex,false,{p.kg,p.clearance,p.k,contactPower}};
        auto r=simulate(base.get(),c,{24,6,8},G);
        rows<<i<<','<<draw<<','<<twist<<','<<r.firstBody<<','<<r.head<<','<<r.speed<<','<<r.force<<','<<r.specificG<<','<<r.alpha<<','<<1000*r.closure<<','<<(r.closure>=p.clearance)<<'\n';
      }
    }
    output[i]=rows.str();
    if(i%25==0)cerr<<i<<endl;
  }
  ofstream raw("screen-runs.csv");
  raw<<"profile,draw,twist,body_s,head_s,speed_m_s,N,g,alpha_rad_s2,closure_mm,overrun\n";
  for(auto& row:output)raw<<row;
}
