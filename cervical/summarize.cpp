#include "impact.hpp"
#include <map>
#include <set>
struct Summary {
  vector<double> g,alpha,N,speed;
  set<pair<int,int>> cases;
  int over=0,bodyFirst=0;
};
double median(vector<double> x){
  check(!x.empty(),"empty comparison");
  sort(x.begin(),x.end());
  return .5*(x[(x.size()-1)/2]+x[x.size()/2]);
}
int main(){
  ifstream raw("screen-runs.csv"),fits("fits.csv");
  string line;
  getline(raw,line);
  map<int,Summary> results;
  while(getline(raw,line)){
    replace(line.begin(),line.end(),',',' ');
    istringstream row(line);
    int profile,draw,spin,over;
    double body,head,speed,N,g,angular,closure;
    check(bool(row>>profile>>draw>>spin>>body>>head>>speed>>N>>g>>angular>>closure>>over),"case parse");
    Summary& s=results[profile];
    check(s.cases.emplace(draw,spin).second,"duplicate fall");
    s.over+=over;
    if(head<0)continue;
    s.bodyFirst+=body>=0 && body<head;
    check(speed>0 && N>0 && g>0 && angular>0,"invalid peak");
    s.g.push_back(g);
    s.alpha.push_back(angular);
    s.N.push_back(N);
    s.speed.push_back(speed);
  }
  ofstream out("summary.csv");
  out<<"key,profile,hits,overrun,body_first,g_min,g_median,g_max,angular_median_rad_s2,force_median_N,speed_median_m_s,drop_low,drop_mid,drop_high,check_pred_g,check_lab_g\n";
  int total=0,excess=0,first=0,hits=0;
  for(auto& [id,s]:results){
    check(s.cases.size()==8,"paired grid incomplete");
    excess+=s.over;first+=s.bodyFirst;hits+=s.g.size();
  }
  vector<double> errors,baseline;
  getline(fits,line);
  while(getline(fits,line)){
    replace(line.begin(),line.end(),',',' ');
    istringstream row(line);
    string key;
    int profile;
    double k,low,mid,high,pred,test;
    check(bool(row>>key>>profile>>k>>low>>mid>>high>>pred>>test),"fit parse");
    const auto& s=results.at(profile);
    out<<key<<','<<profile<<','<<s.g.size()<<','<<s.over<<','<<s.bodyFirst;
    auto ends=minmax_element(s.g.begin(),s.g.end());
    check(!s.g.empty(),"no contacts");
    out<<','<<*ends.first<<','<<median(s.g)<<','<<*ends.second<<','<<median(s.alpha)
       <<','<<median(s.N)<<','<<median(s.speed)<<','<<low<<','<<mid<<','<<high<<','<<pred<<','<<test<<'\n';
    if(test){
      int id=stoi(key.substr(1));
      double slow[]={166,177,184,170};
      double naive=id<31?helmets[id-28].low*6.2/3.8:slow[id-87]*9.5/6.;
      errors.push_back(abs(pred/test-1)*100);
      baseline.push_back(abs(naive/test-1)*100);
      cout<<key<<" error "<<errors.back()<<" linear "<<baseline.back()<<'\n';
    }
    total++;
  }
  check(total==910 && errors.size()==7,"coverage");
  cout<<"Median absolute % errors "<<median(errors)<<" vs "<<median(baseline)
      <<"\nProfiles "<<results.size()<<" hits "<<hits<<" body first "<<first
      <<" closure warnings "<<excess<<endl;
}
