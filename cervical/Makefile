MUJOCO ?= /opt/mujoco
LIBDIR ?= $(firstword $(dir $(wildcard $(MUJOCO)/lib/libmujoco.so.4.2.0 $(MUJOCO)/libmujoco.so.4.2.0)))
CXXFLAGS = -O3 -std=c++20 -Wall -Wextra -fopenmp -I$(MUJOCO)/include
LDLIBS = -L$(LIBDIR) -Wl,-rpath,$(LIBDIR) -l:libmujoco.so.4.2.0
%: %.cpp $(wildcard *.hpp)
	$(CXX) $(CXXFLAGS) $< -o $@ $(LDLIBS)

.DEFAULT_GOAL := all
.PHONY: all run spec sensitivity
all: fit main audit
run: all
	OMP_NUM_THREADS=5 ./fit
	OMP_NUM_THREADS=5 ./main
	./audit

# Keep the primary parameters fixed to isolate removal of global end resistance.
sensitivity:
	mkdir -p unrestricted
	cp body.xml parameters.txt unrestricted/
	$(CXX) $(CXXFLAGS) -DLOCAL_ONLY main.cpp -o unrestricted/main $(LDLIBS)
	cd unrestricted && OMP_NUM_THREADS=5 ./main
spec:
	pandoc MODEL.md --from=gfm+tex_math_dollars --mathml --standalone --metadata title='Cervical mechanics' -o Cervical-model.html
