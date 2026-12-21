#include "fall.hpp"
#include <map>
struct Record {
  string key, group;
  double grams, mm, k;
  int profile;
};
struct Job {Record r;int draw,stroke;bool twist;};
int main(){
  ifstream fits("plateau/fits.csv"), catalog("screen.tsv"), extra("supplement.tsv");
  string line, key;
  getline(fits,line);
  map<string,Record> records;
  while(getline(fits,line)){
    replace(line.begin(),line.end(),',',' ');
    istringstream row(line);
    Record r;
    int kind;
    double a,b,c;
    check(bool(row>>r.key>>r.profile>>r.k) &&
          bool(catalog>>key>>kind>>r.grams>>r.mm>>a>>b>>c) &&
          key==r.key,"record keys");
    r.group=kind?"rear":"transfer";
    records.emplace(key,r);
  }
  Record e;
  e.profile=-1;
  while(extra>>e.key>>e.group>>e.grams>>e.mm>>e.k)records.emplace(e.key,e);
  check(records.size()==943,"incomplete inventory");
  vector<Job> tasks;
  for(auto& [id,r]:records){
    // Fresh independent integration per named record, including ties.
    for(bool twist:{false,true})tasks.push_back({r,1,0,twist});
    if(r.profile<0)for(int draw:{0,3,6,9})for(bool twist:{false,true})
      for(int stroke:{0,12})tasks.push_back({r,draw,stroke,twist});
  }
  const double G=calibrate();
  auto base=makeModel(false);
  vector<string> output(tasks.size());
#pragma omp parallel for schedule(dynamic)
  for(size_t i=0;i<tasks.size();i++){
    auto [r,draw,stroke,twist]=tasks[i];
    Protection helmet{r.grams/1000,r.mm/1000,r.k,1.,stroke*.001,r.profile<0};
    if(r.group=="uncovered")helmet={};
    Case c{draw,Surface::Wood,twist,Control::Reflex,false,helmet};
    auto s=simulate(base.get(),c,{24,6,8},G);
    check(s.head>0 && s.rotation>0 && s.specificG>0,"no contact");
    ostringstream row;
    row<<r.key<<','<<r.group<<','<<r.profile<<','<<draw<<','<<twist<<','
       <<stroke<<','<<s.specificG<<','<<s.alpha<<','<<s.rotation<<','
       <<1000*s.travel<<','<<(r.mm>0 && 1000*s.closure>=r.mm)<<'\n';
    output[i]=row.str();
    if(i%300==0)cerr<<i<<endl;
  }
  ofstream out("records.csv");
  out<<"key,group,profile,draw,twist,stroke_mm,g,alpha_rad_s2,omega_rad_s,used_mm,overrun\n";
  for(auto& row:output)out<<row;
}
