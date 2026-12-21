#pragma once
#include <array>
#include <cmath>
#include <fstream>
#include <stdexcept>
#include <string>
#include <vector>
namespace capture {
using namespace std;
struct Point {
  double x, z;
  Point operator+(Point b) const { return {x + b.x, z + b.z}; }
  Point operator-(Point b) const { return {x - b.x, z - b.z}; }
  Point operator*(double f) const { return {x * f, z * f}; }
  double norm() const { return hypot(x, z); }
  Point rotate(double a) const {
    return {x * cos(a) + z * sin(a), z * cos(a) - x * sin(a)};
  }
};
struct Trial {
  int start = 0, stop = 0;
  vector<Point> head, shoulder, hip, knee, ankle;
  // Fixed schema of the checksum-pinned S3 spreadsheet. Logical frame 1
  // corresponds to row 2. Require bilateral head and shoulder data. For lower
  // markers use the available side when only one is visible. Reject missing
  // inputs.
  explicit Trial(int number) {
    ifstream in("raw/xl/worksheets/sheet" + to_string(number) + ".xml");
    string xml((istreambuf_iterator<char>(in)), {});
    size_t row = xml.find("</row>");
    while ((row = xml.find("<row ", row)) != string::npos) {
      auto end = xml.find("</row>", row);
      array<double, 52> c;
      c.fill(NAN);
      for (auto k = xml.find("<c r=\"", row); k < end;
           k = xml.find("<c r=\"", k + 1)) {
        int col = 0;
        for (auto j = k + 6; isupper(xml[j]); ++j)
          col = 26 * col + xml[j] - 'A' + 1;
        auto v = xml.find("<v>", k);
        if (v < xml.find('>', k) + 2 && v < end &&
            xml.substr(k, v - k).find("t=\"s\"") == string::npos)
          c.at(col) = strtod(xml.c_str() + v + 3, nullptr);
      }
      if (head.empty()) {
        if (c[1] != number || c[6] != 600)
          throw runtime_error("metadata");
        start = int(c[2]) - 1;
        stop = int(c[3]) - 1;
      }
      auto pairMean = [&](int col) {
        Point r{c[col], c[col + 2]}, l{c[col + 22], c[col + 24]};
        if (col >= 19) {
          if (!isfinite(r.norm()))
            return l;
          if (!isfinite(l.norm()))
            return r;
        }
        return (r + l) * .5;
      };
      head.push_back(pairMean(7));
      shoulder.push_back(pairMean(10));
      knee.push_back(pairMean(22));
      hip.push_back(pairMean(19));
      ankle.push_back(pairMean(25));
      row = end;
    }
    if (stop <= start || stop >= int(head.size()))
      throw runtime_error("frames");
  }
};
} // namespace capture
