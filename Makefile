.PHONY: all parse model sweep dualsplit verify host figures paper manifest clean

all: verify parse model sweep dualsplit host figures manifest paper

parse:
	python3 scripts/parse_evidence.py

model: parse
	python3 scripts/numa_emulation_model.py

sweep: model
	python3 scripts/sweep_analysis.py

dualsplit: model
	python3 scripts/dualsplit_model.py

verify:
	python3 scripts/verify_upstream.py

host:
	python3 scripts/host_probe.py
	python3 scripts/host_config.py

figures: sweep dualsplit
	python3 scripts/make_figures.py

manifest: figures verify
	{ find evidence scripts data/derived figures upstream -type f ! -name 'sha256sums.txt' -print0 | sort -z | xargs -0 sha256sum; } > data/derived/sha256sums.txt

paper: manifest
	bash scripts/compile_paper.sh

clean:
	rm -f paper/main.aux paper/main.log paper/main.out paper/main.bbl paper/main.blg paper/main.spl
	rm -f paper/_page*.png
