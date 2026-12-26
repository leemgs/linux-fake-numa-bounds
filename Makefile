.PHONY: all parse model host figures paper clean

all: parse model host figures paper

parse:
	python3 scripts/parse_evidence.py

model: parse
	python3 scripts/numa_emulation_model.py

host:
	python3 scripts/host_probe.py

figures: parse model
	python3 scripts/make_figures.py

paper: figures
	bash scripts/compile_paper.sh

clean:
	rm -f paper/main.aux paper/main.log paper/main.out paper/main.bbl paper/main.blg paper/main.spl
	rm -f paper/_page*.png
