"""
Tests for utility functions.
"""

import pytest
from pathlib import Path
import tempfile
import json

from utils import (
    validate_project_dir,
    validate_output_format,
    safe_path,
    get_cache_key,
    format_duration,
    format_file_size,
)


def test_validate_project_dir_nonexistent():
    """Test validation fails for non-existent directory."""
    with pytest.raises(FileNotFoundError):
        validate_project_dir(Path("/nonexistent/path"))


def test_validate_project_dir_not_directory():
    """Test validation fails for non-directory."""
    with tempfile.NamedTemporaryFile() as f:
        with pytest.raises(ValueError, match="not a directory"):
            validate_project_dir(Path(f.name))


def test_validate_project_dir_valid():
    """Test validation succeeds for valid project directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        # Create a package.json to make it look like a project
        (tmppath / "package.json").write_text('{"name": "test"}')
        
        # Should not raise
        validate_project_dir(tmppath)


def test_validate_output_format_valid():
    """Test output format validation with valid formats."""
    assert validate_output_format("json") == "json"
    assert validate_output_format("yaml") == "yaml"
    assert validate_output_format("JSON") == "json"  # Case insensitive
    assert validate_output_format("  yaml  ") == "yaml"  # Strips whitespace


def test_validate_output_format_invalid():
    """Test output format validation with invalid format."""
    with pytest.raises(ValueError, match="Unsupported output format"):
        validate_output_format("xml")


def test_safe_path_valid():
    """Test safe_path allows valid paths."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        
        # Valid relative path
        result = safe_path(base, "subdir/file.txt")
        assert str(result).startswith(str(base))


def test_safe_path_traversal():
    """Test safe_path blocks path traversal."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        
        # Path traversal attempt
        with pytest.raises(ValueError, match="Path traversal detected"):
            safe_path(base, "../../../etc/passwd")


def test_get_cache_key_consistency():
    """Test cache key generation is consistent."""
    path = Path("/test/project")
    
    key1 = get_cache_key(path, model="claude-sonnet")
    key2 = get_cache_key(path, model="claude-sonnet")
    
    assert key1 == key2


def test_get_cache_key_different_params():
    """Test cache key differs with different parameters."""
    path = Path("/test/project")
    
    key1 = get_cache_key(path, model="claude-sonnet")
    key2 = get_cache_key(path, model="claude-opus")
    
    assert key1 != key2


def test_format_duration():
    """Test duration formatting."""
    assert format_duration(30) == "30s"
    assert format_duration(90) == "1m 30s"
    assert format_duration(3665) == "1h 1m 5s"


def test_format_file_size():
    """Test file size formatting."""
    assert "B" in format_file_size(500)
    assert "KB" in format_file_size(2048)
    assert "MB" in format_file_size(2 * 1024 * 1024)
    assert "GB" in format_file_size(3 * 1024 * 1024 * 1024)
