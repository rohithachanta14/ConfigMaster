.PHONY: install validate deploy deploy-dry report dashboard test clean help

PYTHON := python
PIP := pip

install:
	$(PIP) install -r requirements.txt

validate:
	$(PYTHON) scripts/validate.py --verbose

deploy-dry:
	$(PYTHON) scripts/deploy.py

deploy:
	$(PYTHON) scripts/deploy.py --apply

report:
	$(PYTHON) scripts/report.py

dashboard:
	$(PYTHON) scripts/dashboard.py

test:
	$(PIP) install pytest -q
	$(PYTHON) -m pytest tests/ -v

clean:
	rm -rf output/ __pycache__ .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

help:
	@echo "ConfigMaster targets:"
	@echo "  install      - Install Python dependencies"
	@echo "  validate     - Validate device inventory"
	@echo "  deploy-dry   - Render configs (dry-run)"
	@echo "  deploy       - Apply configs to devices"
	@echo "  report       - Show impact metrics report"
	@echo "  dashboard    - Start read-only web UI"
	@echo "  test         - Run test suite"
	@echo "  clean        - Remove generated files"
