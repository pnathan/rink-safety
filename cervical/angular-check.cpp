// Peak-only diagnostics. They test assumptions used in interpreting angular
// motion and are not a laboratory reconstruction of the rink contact.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
struct Observation {
  string model, site;
  double alphaLow, alphaHigh, omegaLow, omegaHigh;
};
int main(){
  // Posterior, side and rear-oblique, Tables 1 and 2 of
  // doi:10.3390/biomechanics4030034. Last three rows are approximate
  // chart readings preserved in research/transfer.csv (different lab).
  const Observation rows[]={
    {"Bont","rear",3033.54,7905.05,29.19,43.59},
    {"Skate-Tec 010","rear",2651.95,6224.81,29.25,43.75},
    {"Vitesse MIPS","rear",6089.09,10859.94,24.02,37.70},
    {"Bont","side",9053.01,14001.45,24.94,37.59},
    {"Skate-Tec 010","side",7633.23,13739.02,23.72,38.22},
    {"Vitesse MIPS","side",12109.68,14396.52,27.30,35.35},
    {"Bont","oblique",8020.13,13239.43,25.85,41.19},
    {"Skate-Tec 010","oblique",7472.42,12517.17,25.08,39.30},
    {"Vitesse MIPS","oblique",10169.81,16572.81,25.99,42.75},
    {"Smith Maze","snow",6100,8750,29,38},
    {"Smith Maze MIPS","snow",5400,7050,27,32},
    {"Anon Logan","snow",2050,4350,17,26}
  };
  ofstream csv("angular-check.csv");
  csv<<"model,site,metric,slow,observed,prediction,error_pct,within_5\n";
  map<string,vector<double>> grouped;
  for(auto& r:rows){
    double ratio=6.2/(r.site=="snow"?4.8:3.8);
    auto record=[&](string metric,double slow,double fast,double estimate){
      double error=100*(estimate/fast-1);
      csv<<r.model<<','<<r.site<<','<<metric<<','<<slow<<','<<fast<<','
         <<estimate<<','<<error<<','<<(abs(error)<=5)<<'\n';
      grouped[metric].push_back(abs(error));
      if(r.site=="rear")grouped["rear "+metric].push_back(abs(error));
    };
    // Constant normalized pulse duration versus a fixed angular stroke.
    record("speed",r.omegaLow,r.omegaHigh,r.omegaLow*ratio);
    record("acceleration",r.alphaLow,r.alphaHigh,r.alphaLow*ratio);
    record("fixed-angle",r.alphaLow,r.alphaHigh,r.alphaLow*ratio*ratio);
  }
  for(auto& [name,e]:grouped){
    sort(e.begin(),e.end());
    cout<<name<<" median "<<.5*(e[e.size()/2]+e[(e.size()-1)/2])
        <<" within 5% "<<count_if(e.begin(),e.end(),[](double x){return x<=5;})
        <<"/"<<e.size()<<endl;
  }
}
