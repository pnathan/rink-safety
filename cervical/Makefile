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

.PHONY: capture comparison
capture:
	curl --retry 3 -fsSL 'https://journals.plos.org/plosone/article/file?type=supplementary&id=info:doi/10.1371/journal.pone.0258923.s003' -o S3.xlsx
	echo 'cdff3fc4babe124943a869f2cea571c7169d29b3964102d4fb0e5fed547929cf  S3.xlsx' | sha256sum -c -
	unzip -oq S3.xlsx 'xl/worksheets/sheet*.xml' -d raw
comparison: replay forecast posterior
	./replay
	./forecast
	OMP_NUM_THREADS=5 ./posterior

.PHONY: inventory-pass
inventory-pass: screen summarize
	OMP_NUM_THREADS=8 ./screen
	./summarize
	$(MAKE) estimator-pass

.PHONY: estimator-pass
estimator-pass: plateau-pass bench-audit two-speed compare
	./bench-audit
	OMP_NUM_THREADS=7 ./two-speed
	./compare
	$(MAKE) -C .. site

.PHONY: plateau-pass
plateau-pass: summarize
	mkdir -p plateau
	cp body.xml screen.tsv plateau/
	$(CXX) $(CXXFLAGS) -DPLATEAU screen.cpp -o plateau/solver $(LDLIBS)
	cd plateau && OMP_NUM_THREADS=8 ./solver && ../summarize

.PHONY: rotation-pass
rotation-pass: rotation records angular-check rotation-report
	OMP_NUM_THREADS=8 ./rotation
	OMP_NUM_THREADS=8 ./records
	./angular-check
	./rotation-report
