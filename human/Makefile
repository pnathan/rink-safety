MUJOCO ?= /opt/mujoco
LIBDIR ?= $(firstword $(dir $(wildcard $(MUJOCO)/lib/libmujoco.so.4.2.0 $(MUJOCO)/libmujoco.so.4.2.0)))
CXXFLAGS = -O3 -std=c++20 -Wall -Wextra -fopenmp -I$(MUJOCO)/include
LDLIBS = -L$(LIBDIR) -Wl,-rpath,$(LIBDIR) -l:libmujoco.so.4.2.0
study: main.cpp neck.hpp tissue.hpp fall.hpp report.hpp
	$(CXX) $(CXXFLAGS) main.cpp -o $@ $(LDLIBS)
run: study
	OMP_NUM_THREADS=5 ./study

.PHONY: run spec linear
spec:
	pandoc MODEL.md --from=gfm+tex_math_dollars --mathml --standalone --metadata title='Mechanical specification' -o Model.html

# Separate working directory preserves the primary CSVs.
linear:
	mkdir -p sensitivity
	cp body.xml sensitivity/
	$(CXX) $(CXXFLAGS) -DLINEAR_NECK main.cpp -o sensitivity/study $(LDLIBS)
	cd sensitivity && OMP_NUM_THREADS=5 ./study
	cmp sensitivity/runs.csv linear_neck.csv
	cmp sensitivity/checks.csv linear_checks.csv
	cmp sensitivity/bench.csv linear_bench.csv
