CXXFLAGS ?= -O2 -Wall -Wextra -Wpedantic
SITE_DIR ?= _site

.PHONY: site
site: .build/site-build
	./.build/site-build "$(SITE_DIR)"

.build/site-build: site/build.cpp Makefile
	mkdir -p $(@D)
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -std=c++20 $< -o $@
