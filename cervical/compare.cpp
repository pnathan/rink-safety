// Join by inventory key. The paired sensitivity statistic gives each unique
// profile one vote, independent of how many brand names share it.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <vector>
using namespace std;
struct Row {
  string key;
  vector<double> fields;
};
vector<Row> load(const string& name) {
  ifstream in(name);
  string line;
  getline(in,line);
  vector<Row> rows;
  while(getline(in,line)){
    replace(line.begin(),line.end(),',',' ');
    istringstream input(line);
    Row row;
    input>>row.key;
    double value;
    while(input>>value)row.fields.push_back(value);
    rows.push_back(row);
  }
  return rows;
}
double median(vector<double> x){
  sort(x.begin(),x.end());
  return (x.at(x.size()/2)+x.at((x.size()-1)/2))/2;
}
int main(){
  map<string,vector<double>> previous,paired;
  map<string,double> drop;
  for(auto r:load("summary.csv")) previous.emplace(r.key,r.fields);
  for(auto r:load("two-speed.csv")){
    paired[r.key].push_back(r.fields.at(5));
    drop[r.key]=r.fields.at(2);
  }
  vector<double> changes;
  map<int,double> profileShift;
  ifstream input("plateau/summary.csv");
  ofstream output("comparison.csv");
  string line;
  getline(input,line);
  output<<line<<",previous_g,previous_drop_g,two_speed_g,two_speed_drop_g\n";
  for(auto r:load("plateau/summary.csv")){
    const auto& old=previous.at(r.key);
    const auto& now=r.fields;
    if(old.at(0)!=now.at(0)||now.at(1)!=8||now.at(3)!=8)
      throw runtime_error("inconsistent profile");
    profileShift.emplace(int(now[0]),100*(now.at(5)/old.at(5)-1));
    if(!getline(input,line)||!line.starts_with(r.key+","))throw runtime_error("key");
    output<<line<<','<<old.at(5)<<','<<old.at(11)<<',';
    if(paired.contains(r.key)){
      if(paired.at(r.key).size()!=8)throw runtime_error("incomplete pair");
      output<<median(paired[r.key])<<','<<drop[r.key];
    }else output<<',';
    output<<'\n';
    previous.erase(r.key);
  }
  if(!previous.empty()||profileShift.size()!=292||paired.size()!=7)
    throw runtime_error("coverage");
  int higher=0;
  for(auto [id,x]:profileShift){
    higher+=x>0;
    changes.push_back(abs(x));
  }
  cout<<higher<<" higher, median absolute percent change "<<median(changes)<<endl;
}
