"""
Pytest configuration and fixtures.
"""

import pytest
from pathlib import Path
import tempfile


@pytest.fixture
def temp_project_dir():
    """Create a temporary project directory with basic structure."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        # Create basic project structure
        (project_dir / "package.json").write_text('{"name": "test-project", "version": "1.0.0"}')
        (project_dir / "src").mkdir()
        (project_dir / "src" / "index.js").write_text('console.log("Hello");')
        
        yield project_dir


@pytest.fixture
def temp_output_dir():
    """Create a temporary output directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)
