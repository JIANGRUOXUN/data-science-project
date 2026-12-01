# Reproduce both analyses with one command per target.
# Usage: make all | make f1 | make sharks | make clean

PYTHON ?= python

.PHONY: all f1 sharks clean help

help:
	@echo "make all     - run both analyses"
	@echo "make f1      - run the Formula 1 analysis"
	@echo "make sharks  - run the San Jose Sharks analysis"
	@echo "make clean   - remove generated outputs"

all:
	$(PYTHON) run_all.py

f1:
	cd f1_2024_driver_performance && $(PYTHON) main.py

sharks:
	cd san_jose_sharks_2024_25 && $(PYTHON) main.py

clean:
	rm -rf f1_2024_driver_performance/outputs san_jose_sharks_2024_25/outputs
