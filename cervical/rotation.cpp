#include "fall.hpp"
#include <map>
struct Design { double mass,h,k; };
struct Task {int profile,draw,stroke,us; bool twist;};
int main(){
  ifstream fits("plateau/fits.csv"), catalog("screen.tsv");
  string line, key;
  getline(fits,line);
  map<int,Design> designs;
  while(getline(fits,line)){
    replace(line.begin(),line.end(),',',' ');
    istringstream row(line);
    string name;
    int id,kind;
    double k,mass,h,a,b,c;
    check(bool(row>>name>>id>>k) && bool(catalog>>key>>kind>>mass>>h>>a>>b>>c)
          && name==key,"unmatched input");
    auto [it,added]=designs.emplace(id,Design{mass/1000,h/1000,k});
    check(added || (it->second.mass==mass/1000 && it->second.h==h/1000
                    && it->second.k==k),"profile collision");
  }
  check(designs.size()==292,"profile coverage");
  const auto& grid=designs;
  auto base=makeModel(false);
  const double G=calibrate();
  vector<Task> tasks;
  for(auto& [id,design]:grid)
    for(int draw:{0,3,6,9})
      for(bool twist:{false,true})
        for(int stroke:{0,12}){
          tasks.push_back({id,draw,stroke,20,twist});
          if(id>=27 && id<=29)
            tasks.push_back({id,draw,stroke,10,twist});
        }
  vector<string> rows(tasks.size());
#pragma omp parallel for schedule(dynamic)
  for(size_t j=0;j<tasks.size();j++){
    const auto [id,draw,stroke,us,twist]=tasks[j];
    auto p=grid.at(id);
    Case c{draw,Surface::Wood,twist,Control::Reflex,false,
           {p.mass,p.h,p.k,1.,stroke*.001}};
    auto r=simulate(base.get(),c,{24,6,8},G,us*1e-6);
    check(r.head>r.firstBody && r.rotation>0 && r.shearWork>=0 &&
          r.travel<=stroke*.001+1e-10,"contact invariant");
    ostringstream line;
    line<<id<<','<<draw<<','<<twist<<','<<stroke<<','<<us<<','<<r.specificG
        <<','<<r.alpha<<','<<r.rotation<<','<<r.normalTorque<<','<<r.shearTorque
        <<','<<1000*r.travel<<','<<r.shearWork<<','<<(r.closure>=p.h)<<'\n';
    rows[j]=line.str();
    if(j%400==0)cerr<<j<<endl;
  }
  for(int stroke:{0,12}){
    ofstream out(stroke?"rotation-slip.csv":"rotation-fixed.csv");
    out<<"profile,draw,twist,stroke_mm,dt_us,g,alpha_rad_s2,omega_rad_s,normal_Nm,shear_Nm,used_mm,work_J,overrun\n";
    for(size_t i=0;i<tasks.size();i++)if(tasks[i].stroke==stroke)out<<rows[i];
  }
}
