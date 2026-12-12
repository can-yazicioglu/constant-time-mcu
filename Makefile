# Common tasks. `make check` needs only Python 3 and git, everything else needs `make setup` first.
PY ?= python3
VENV := .venv/bin/python

.PHONY: check setup gates matrix test spell listings

check:
	$(PY) -I -B scripts/recompute.py --check
	$(PY) -I -B scripts/prose_check.py

setup:
	$(PY) -I scripts/fetch_toolchains.py
	$(PY) -I scripts/fetch_sources.py
	$(PY) -m venv .venv
	$(VENV) -m pip install --require-hashes --no-deps -r requirements.lock

gates:
	for g in 0 1 2 3 4 6; do bash scripts/gate.sh $$g || exit 1; done

# Runs the missing cells of each matrix with a budget of 1,000,000 seconds, which no run
# reaches, runs again the cells that another harness version logged and drops the logged
# cells that the matrix no longer specifies. RQ1 writes to private/ first and is copied to
# results/ only when no cell is missing and every post-fix cell is clean in D1 and not
# flagged by D3. recompute.py then writes the tables and the heat map from the logs and
# checks the marked numbers.
matrix:
	$(VENV) -I scripts/ctm.py matrix rq2 --budget 1000000
	$(VENV) -I scripts/ctm.py matrix rq1 --budget 1000000
	$(VENV) -I scripts/ctm.py matrix rq3 --budget 1000000
	$(PY) -I scripts/recompute.py

test:
	$(VENV) -B -m pytest -q -p no:cacheprovider tests

# Spelling of the text and the code. `inout` is a parameter direction in ctmcu/functions.py.
spell:
	$(VENV) -m codespell_lib -L inout README.md CITATION.cff Makefile docs ctmcu scripts corpus controls config runtime tests

listings:
	$(VENV) -I scripts/primer_listing.py
