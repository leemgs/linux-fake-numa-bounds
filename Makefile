.PHONY: all parse model sweep host figures paper manifest clean

all: parse model sweep host figures manifest paper

parse:
	python3 scripts/parse_evidence.py

model: parse
	python3 scripts/numa_emulation_model.py

sweep: model
	python3 scripts/sweep_analysis.py

host:
	python3 scripts/host_probe.py

figures: sweep
	python3 scripts/make_figures.py

manifest: figures
	{ find evidence scripts data/derived figures -type f ! -name 'sha256sums.txt' -print0 | sort -z | xargs -0 sha256sum; } > data/derived/sha256sums.txt

paper: manifest
	bash scripts/compile_paper.sh

clean:
	rm -f paper/main.aux paper/main.log paper/main.out paper/main.bbl paper/main.blg paper/main.spl
	rm -f paper/_page*.png
