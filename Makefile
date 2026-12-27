clean:
	find . -iname "__pycache__" -exec rm -rf {} +
	find . -iname ".pytest_cache" -exec rm -rf {} +
	find . -iname ".venv" -exec rm -rf {} +