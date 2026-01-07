.PHONY: setup install clean test help

help:
	@echo "Reverse Engineering Agent - Make Commands"
	@echo ""
	@echo "  make setup       - Setup environment with uv"
	@echo "  make install     - Install dependencies"
	@echo "  make clean       - Clean virtual environment and cache"
	@echo "  make test        - Run tests (when available)"
	@echo "  make help        - Show this help message"

setup:
	@./setup.sh

install:
	@echo "Installing dependencies with uv..."
	@uv pip install -e .
	@playwright install chromium

clean:
	@echo "Cleaning up..."
	@rm -rf .venv
	@rm -rf __pycache__
	@rm -rf *.egg-info
	@rm -rf build dist
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete
	@echo "✅ Cleanup complete"

test:
	@echo "Running tests..."
	@pytest tests/ -v

run-example:
	@echo "Running example reverse engineering with Claude Agent SDK..."
	@python reverse_agent.py \
		--project-dir ../autonomous-coding \
		--output ./example_output \
		--skip-exploration

demo:
	@echo "Running demo analysis..."
	@source .venv/bin/activate && python reverse_agent.py \
		--project-dir ../autonomous-coding \
		--output ./demo_output \
		--skip-exploration
