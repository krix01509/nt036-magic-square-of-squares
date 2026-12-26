CXX      := g++
CXXFLAGS := -O3 -std=c++20 -march=native -pthread
PYTHON   := python3

ENGINES := \
	nt036_engine \
	nt036_engine_v2 \
	nt036_3pair_seg \
	nt036_8sq_center \
	nt036_pell_7iv \
	nt036_pell_7iii \
	nt036_ts_7iv \
	nt036_ts_7iv_fast \
	nt036_ts_7v_7vi

.PHONY: all pdf audit clean

all: $(ENGINES)

nt036_%: src/nt036_%.cpp
	$(CXX) $(CXXFLAGS) $< -o $@

pdf:
	$(PYTHON) docs/build_monograph_pdf.py

audit: all
	$(PYTHON) run_full_audit.py

clean:
	rm -f $(ENGINES) docs/*.odt
