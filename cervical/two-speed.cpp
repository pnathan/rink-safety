#include "impact.hpp"

// This is a sensitivity experiment. Both lab speeds enter each fit.
// The resulting residuals only test numerical consistency.
struct Target {
  string key;
  double helmetKg, lowG, highG;
  bool ram;
  double response(double k,double power,bool high) const {
    double speed=ram?(high?6.2:3.8):(high?9.5:6.);
    return pulse(speed,helmetKg+(ram?4.45:4.7),k,ram,1e-6,power).g;
  }
  double stiffness(double power) const {
    // Work in force at 1 cm indentation to normalize across powers.
    double a=1,b=100000,unit=pow(.01,power);
    for(int i=0;i<35;i++){
      double mid=(a+b)/2;
      if(response(mid/unit,power,false)<lowG)a=mid;
      else b=mid;
    }
    return b/unit;
  }
  double exponent() const {
    double a=.45,b=2.5;
    for(int i=0;i<23;i++){
      double n=(a+b)/2;
      if(response(stiffness(n),n,true)<highG)a=n;
      else b=n;
    }
    return b;
  }
};
int main(){
  vector<Target> targets;
  for(int i=0;i<3;i++){
    auto b=helmets[i];
    targets.push_back({"A"+to_string(28+i),b.mass,b.low,b.high,true});
  }
  for(Target t:vector<Target>{{"A87",1.5,166,263,false},{"A88",1.5,177,281,false},
                              {"A89",1.5,184,279,false},{"A90",1.5,170,244,false}})
    targets.push_back(t);
  auto base=makeModel(false);
  double G=calibrate();
  vector<string> lines(targets.size());
#pragma omp parallel for
  for(size_t i=0;i<targets.size();i++){
    auto t=targets[i];
    double n=t.exponent(),k=t.stiffness(n);
    check(abs(t.response(k,n,false)-t.lowG)<.01 &&
          abs(t.response(k,n,true)-t.highG)<.01,"two-speed residual");
    auto drop=pulse(sqrt(2*9.80665*1.7272),4.45+t.helmetKg,k,false,1e-6,n);
    ostringstream row;
    double h=t.ram?.025:.039;
    for(int draw:{0,3,6,9})for(bool twist:{false,true}){
      Case c{draw,Surface::Wood,twist,Control::Reflex,false,{t.helmetKg,h,k,n}};
      auto r=simulate(base.get(),c,{24,6,8},G);
      check(r.head>r.firstBody && r.closure<h,"unsupported contact");
      row<<t.key<<','<<n<<','<<k<<','<<drop.g<<','<<draw<<','<<twist<<','
         <<r.specificG<<','<<r.alpha<<','<<r.closure*1000<<'\n';
    }
    lines[i]=row.str();
  }
  ofstream f("two-speed.csv");
  f<<"key,power,k,drop_g,draw,twist,g,alpha_rad_s2,closure_mm\n";
  for(auto& row:lines)f<<row;
}
