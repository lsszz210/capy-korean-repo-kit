.PHONY: check validate test scan

check: validate test

validate:
	python3 scripts/validate_kit.py .

test:
	python3 -m unittest discover -s tests -v

scan:
	python3 scripts/validate_kit.py . --scan-only
