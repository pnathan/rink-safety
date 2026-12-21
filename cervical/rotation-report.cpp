#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <vector>
using namespace std;
void require(bool ok){
  if(!ok)throw runtime_error("rotation report integrity failure");
}
struct Peak {double g,a,w,travel;int over;};
struct Observation {string group;int profile;map<int,Peak> fresh;};
using Cases=map<int,Peak>;
struct Pair {Cases fixed,slip;};
double median(vector<double> x){
  sort(x.begin(),x.end());
  return .5*(x.at(x.size()/2)+x.at((x.size()-1)/2));
}
template<typename F> void each(string file,F fn){
  ifstream in(file);
  require(bool(in));
  string line;
  getline(in,line);
  while(getline(in,line)){
    replace(line.begin(),line.end(),',',' ');
    istringstream row(line);
    fn(row);
    require(bool(row));
  }
}
int main(){
  map<string,Pair> grid;
  map<string,Observation> obs;
  double maxA=0,maxW=0,maxG=0;
  int refined=0;
  for(string file:{"rotation-fixed.csv","rotation-slip.csv"}){
    each(file,[&](auto& row){
      string p;
      int d,t,s,us;
      double normal,shear,work;
      Peak r;
      row>>p>>d>>t>>s>>us>>r.g>>r.a>>r.w>>normal>>shear>>r.travel>>work>>r.over;
      auto& cells=s?grid[p].slip:grid[p].fixed;
      int code=2*d+t;
      if(us==20)require(cells.emplace(code,r).second);
      else {
        auto base=cells.at(code);
        maxA=max(maxA,abs(r.a/base.a-1));
        maxW=max(maxW,abs(r.w/base.w-1));
        maxG=max(maxG,abs(r.g/base.g-1));
        refined++;
      }
    });
  }
  require(grid.size()==292 && refined==48);
  cout<<"Maximum half-step change (%) g, alpha, omega: "
      <<100*maxG<<" "<<100*maxA<<" "<<100*maxW<<endl;
  int lessA=0,lessW=0,both=0;
  vector<double> deltaA,deltaW;
  for(auto& [id,c]:grid){
    for(auto& [key,f]:c.fixed){
      auto r=c.slip.at(key);
      lessA+=r.a<f.a;lessW+=r.w<f.w;both+=r.a<f.a && r.w<f.w;
      deltaA.push_back(100*(r.a/f.a-1));
      deltaW.push_back(100*(r.w/f.w-1));
    }
  }
  cout<<"Paired cases "<<deltaA.size()<<" lower alpha "<<lessA<<" lower omega "
      <<lessW<<" both "<<both<<" median shifts "<<median(deltaA)<<" "<<median(deltaW)<<endl;
  each("records.csv",[&](auto& row){
    string id,group;
    int p,d,t,s;
    Peak r;
    row>>id>>group>>p>>d>>t>>s>>r.g>>r.a>>r.w>>r.travel>>r.over;
    auto& rec=obs[id];
    rec.group=group;rec.profile=p;
    if(d==1)require(rec.fresh.emplace(t,r).second);
    else {
      auto& cells=s?grid[id].slip:grid[id].fixed;
      require(cells.emplace(2*d+t,r).second);
    }
  });
  require(obs.size()==943 && grid.size()==325);
  ofstream out("rotation-summary.csv");
  out<<"key,group,g,alpha,omega,slip_g,slip_alpha,slip_omega,travel_mm,overruns,straight_g,straight_alpha,straight_omega,twist_g,twist_alpha,twist_omega\n";
  for(auto& [id,o]:obs){
    auto& c=grid.at(o.profile<0?id:to_string(o.profile));
    require(o.fresh.size()==2 && c.fixed.size()==8 && c.slip.size()==8);
    out<<id<<','<<o.group;
    int over=0;
    vector<double> travel;
    for(auto cells:{&c.fixed,&c.slip}){
      vector<double> g,a,w;
      for(auto& [k,x]:*cells){
        g.push_back(x.g);a.push_back(x.a);w.push_back(x.w);
        if(cells==&c.slip)travel.push_back(x.travel);
        over+=x.over;
      }
      out<<','<<median(g)<<','<<median(a)<<','<<median(w);
    }
    out<<','<<median(travel)<<','<<over;
    for(int t:{0,1}){
      Peak r=o.fresh.at(t);
      out<<','<<r.g<<','<<r.a<<','<<r.w;
    }
    out<<'\n';
  }
}
