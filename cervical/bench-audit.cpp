// Paired speed transfer, with the site, size and apparatus held fixed.
// A held-out high-speed peak never enters its own stiffness calibration.
#include "impact.hpp"
#include <map>
#include <numeric>

struct Test {
  string cohort, site, build;
  double mass, slow, fast;
  bool ram;
};

vector<Test> observations() {
  vector<Test> rows;
  // TRL PPR186, Figures 9.3 and 9.4. Only flat anvil tests at both speeds.
  const string names[]={"Shoei-E","Shoei-J","Shoei-M","PHPS-J","TRL-J","Arai-J"};
  const double head[]={4.1,4.7,5.6,4.7,4.7,4.7};
  const string sites[]={"rear","front","side","crown"};
  const double low[][6]={{158,166,163,184,170,177},{150,145,152,169,150,223},
                         {157,162,167,176,157,176},{135,149,165,195,199,151}};
  const double high[][6]={{257,263,262,279,244,281},{274,310,325,405,302,276},
                          {360,569,422,397,244,272},{256,258,277,295,245,252}};
  for(int site=0;site<4;site++){
    for(int j=0;j<6;j++){
      string cohort=site?"other-flat":(j==0||j==2?"extra-rear":"original");
      rows.push_back({cohort,sites[site],names[j],head[j]+1.5,
                      low[site][j],high[site][j],false});
    }
  }
  // Biomechanics 2024, DOI 10.3390/biomechanics4030034, Tables 1 and 2.
  const double side[]={92.91,75.38,122.46}, sideHigh[]={162.93,139.37,206.44};
  const double oblique[]={87.94,73.47,105.73}, obliqueHigh[]={159.30,140,197.78};
  for(int i=0;i<3;i++){
    auto b=helmets[i];
    double m=4.45+b.mass;
    rows.push_back({"original","rear",b.name,m,b.low,b.high,true});
    rows.push_back({"other-ram","side",b.name,m,side[i],sideHigh[i],true});
    rows.push_back({"other-ram","oblique",b.name,m,oblique[i],obliqueHigh[i],true});
  }
  return rows;
}

// Same numerical protocol for each model. Invert only the low-speed peak.
Pulse predict(const Test& t,double exponent){
  double left=1e4,right=1e8;
  for(int j=0;j<42;j++){
    double k=(left+right)/2;
    auto p=pulse(t.ram?3.8:6,t.mass,k,t.ram,1e-6,exponent);
    if(p.g<t.slow)left=k;
    else right=k;
  }
  check(abs(pulse(t.ram?3.8:6,t.mass,right,t.ram,1e-6,exponent).g-t.slow)<.01,
        "calibration failed");
  double v=t.ram?6.2:9.5;
  auto p=pulse(v,t.mass,right,t.ram,1e-6,exponent);
  check(abs(p.g-pulse(v,t.mass,right,t.ram,5e-7,exponent).g)<.2,"step sensitivity");
  return p;
}
int main(){
  ofstream out("bench-audit.csv");
  out<<"group,site,build,mass_kg,slow_g,fast_g,scaling_g,old_g,plateau_g,plateau_mm\n";
  map<string,array<vector<double>,3>> errors;
  for(auto t:observations()){
    auto p=predict(t,1.);
    double forecasts[]={t.slow*(t.ram?6.2/3.8:9.5/6.),predict(t,1.5).g,p.g};
    out<<t.cohort<<','<<t.site<<','<<t.build<<','<<t.mass<<','<<t.slow<<','<<t.fast;
    for(int j=0;j<3;j++){
      out<<','<<forecasts[j];
      double error=100*abs(forecasts[j]/t.fast-1);
      errors[t.cohort][j].push_back(error);
      if(t.cohort!="original")errors["added"][j].push_back(error);
      if(t.site=="rear")errors["all-rear"][j].push_back(error);
    }
    out<<','<<1000*p.depth<<'\n';
  }
  for(auto& [group,methods]:errors){
    cout<<group<<" n="<<methods[0].size();
    for(auto& e:methods){
      sort(e.begin(),e.end());
      cout<<" median "<<(e[e.size()/2]+e[(e.size()-1)/2])/2
          <<" mean "<<accumulate(e.begin(),e.end(),0.)/e.size();
    }
    cout<<endl;
  }
}
