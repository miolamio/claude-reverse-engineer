"""
Utility Functions for Reverse Engineering Agent
================================================

Common utilities for logging, validation, caching, and path safety.
"""

import hashlib
import json
import logging
import time
from pathlib import Path
from typing import Optional, Dict, Any

from config import config


def setup_logging(name: str = __name__) -> logging.Logger:
    """
    Setup and configure logging for the application.
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, config.logging.LEVEL))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, config.logging.LEVEL))
    formatter = logging.Formatter(
        config.logging.FORMAT,
        datefmt=config.logging.DATE_FORMAT
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (optional)
    if config.logging.LOG_TO_FILE:
        file_handler = logging.FileHandler(config.logging.LOG_FILE)
        file_handler.setLevel(getattr(logging, config.logging.LEVEL))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def validate_project_dir(path: Path) -> None:
    """
    Validate that a directory is a valid project directory.
    
    Args:
        path: Path to validate
    
    Raises:
        FileNotFoundError: If directory doesn't exist
        ValueError: If directory doesn't appear to be a project
    """
    logger = logging.getLogger(__name__)
    
    if not path.exists():
        raise FileNotFoundError(f"Project directory does not exist: {path}")
    
    if not path.is_dir():
        raise ValueError(f"Path is not a directory: {path}")
    
    # Check for common project files
    project_indicators = [
        "package.json",
        "requirements.txt",
        "pyproject.toml",
        "Cargo.toml",
        "go.mod",
        "pom.xml",
        "build.gradle",
        ".git",
    ]
    
    has_indicator = any((path / indicator).exists() for indicator in project_indicators)
    
    if not has_indicator:
        logger.warning(
            f"No package manager files found in {path} - might not be a valid project. "
            f"Looking for one of: {', '.join(project_indicators)}"
        )


def validate_output_format(format_str: str) -> str:
    """
    Validate and normalize output format.
    
    Args:
        format_str: Format string to validate
    
    Returns:
        Normalized format string
    
    Raises:
        ValueError: If format is not supported
    """
    normalized = format_str.lower().strip()
    
    if normalized not in config.output.SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported output format: {format_str}. "
            f"Must be one of: {', '.join(config.output.SUPPORTED_FORMATS)}"
        )
    
    return normalized


def safe_path(base: Path, user_path: str) -> Path:
    """
    Ensure a path is within the base directory (prevent path traversal).
    
    Args:
        base: Base directory that should contain the path
        user_path: User-provided path (potentially unsafe)
    
    Returns:
        Resolved safe path
    
    Raises:
        ValueError: If path traversal is detected
    """
    base = base.resolve()
    full_path = (base / user_path).resolve()
    
    # Check if resolved path is within base
    try:
        full_path.relative_to(base)
    except ValueError:
        raise ValueError(
            f"Path traversal detected: {user_path} resolves outside {base}"
        )
    
    return full_path


def get_cache_key(project_path: Path, **kwargs) -> str:
    """
    Generate a cache key for a project analysis.
    
    Args:
        project_path: Path to the project
        **kwargs: Additional parameters to include in cache key
    
    Returns:
        Cache key string
    """
    # Include project path and modification time
    key_parts = [str(project_path.resolve())]
    
    # Add kwargs
    for k, v in sorted(kwargs.items()):
        key_parts.append(f"{k}={v}")
    
    # Create hash
    key_string = "|".join(key_parts)
    return hashlib.sha256(key_string.encode()).hexdigest()[:16]


def get_cached_analysis(
    project_path: Path,
    cache_dir: Path,
    **kwargs
) -> Optional[Dict[str, Any]]:
    """
    Retrieve cached analysis if available and fresh.
    
    Args:
        project_path: Project that was analyzed
        cache_dir: Directory containing cache files
        **kwargs: Additional parameters used in analysis
    
    Returns:
        Cached analysis dict or None if not available/stale
    """
    if not config.cache.ENABLED:
        return None
    
    logger = logging.getLogger(__name__)
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    cache_key = get_cache_key(project_path, **kwargs)
    cache_file = cache_dir / f"analysis_{cache_key}.json"
    
    if not cache_file.exists():
        logger.debug(f"No cache found for {project_path}")
        return None
    
    # Check if cache is fresh
    cache_age = time.time() - cache_file.stat().st_mtime
    if cache_age > config.cache.TTL_SECONDS:
        logger.info(f"Cache expired for {project_path} (age: {cache_age:.0f}s)")
        return None
    
    try:
        with open(cache_file) as f:
            data = json.load(f)
        logger.info(f"Using cached analysis for {project_path} (age: {cache_age:.0f}s)")
        return data
    except (json.JSONDecodeError, IOError) as e:
        logger.warning(f"Failed to read cache file: {e}")
        return None


def save_cached_analysis(
    project_path: Path,
    cache_dir: Path,
    analysis_data: Dict[str, Any],
    **kwargs
) -> None:
    """
    Save analysis results to cache.
    
    Args:
        project_path: Project that was analyzed
        cache_dir: Directory to store cache files
        analysis_data: Analysis results to cache
        **kwargs: Additional parameters used in analysis
    """
    if not config.cache.ENABLED:
        return
    
    logger = logging.getLogger(__name__)
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    cache_key = get_cache_key(project_path, **kwargs)
    cache_file = cache_dir / f"analysis_{cache_key}.json"
    
    try:
        with open(cache_file, 'w') as f:
            json.dump(analysis_data, f, indent=2)
        logger.debug(f"Saved analysis cache to {cache_file}")
    except IOError as e:
        logger.warning(f"Failed to save cache: {e}")


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
    
    Returns:
        Formatted string like "2m 30s" or "45s"
    """
    if seconds < 60:
        return f"{seconds:.0f}s"
    
    minutes = int(seconds // 60)
    remaining_seconds = int(seconds % 60)
    
    if minutes < 60:
        return f"{minutes}m {remaining_seconds}s"
    
    hours = minutes // 60
    remaining_minutes = minutes % 60
    return f"{hours}h {remaining_minutes}m {remaining_seconds}s"


def format_file_size(bytes_size: int) -> str:
    """
    Format file size in bytes to human-readable string.
    
    Args:
        bytes_size: Size in bytes
    
    Returns:
        Formatted string like "1.5 MB" or "256 KB"
    """
    size = float(bytes_size)
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"
