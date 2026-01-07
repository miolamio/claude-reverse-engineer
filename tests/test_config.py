"""
Tests for configuration module.
"""

import pytest
from config import (
    ReverseEngineeringConfig,
    SecurityConfig,
    ModelConfig,
    OutputConfig,
    CacheConfig,
)


def test_security_config_defaults():
    """Test SecurityConfig has expected defaults."""
    config = SecurityConfig()
    
    assert isinstance(config.DANGEROUS_PATTERNS, list)
    assert len(config.DANGEROUS_PATTERNS) > 0
    assert "rm -rf /" in config.DANGEROUS_PATTERNS
    assert isinstance(config.FAIL_OPEN_ON_ERROR, bool)


def test_model_config_defaults():
    """Test ModelConfig has expected defaults."""
    config = ModelConfig()
    
    assert config.DEFAULT_MODEL.startswith("claude-")
    assert config.MAX_TURNS > 0
    assert config.MAX_TURNS_ANALYSIS > 0
    assert config.MAX_TURNS_SPECIFICATION > 0
    assert isinstance(config.AVAILABLE_MODELS, list)


def test_output_config_defaults():
    """Test OutputConfig has expected defaults."""
    config = OutputConfig()
    
    assert "json" in config.SUPPORTED_FORMATS
    assert "yaml" in config.SUPPORTED_FORMATS
    assert config.DEFAULT_FORMAT in config.SUPPORTED_FORMATS


def test_cache_config_defaults():
    """Test CacheConfig has expected defaults."""
    config = CacheConfig()
    
    assert isinstance(config.ENABLED, bool)
    assert config.TTL_SECONDS > 0
    assert isinstance(config.CACHE_DIR, str)


def test_main_config_from_env():
    """Test creating config from environment."""
    config = ReverseEngineeringConfig.from_env()
    
    assert config.security is not None
    assert config.model is not None
    assert config.output is not None
    assert config.cache is not None
    assert config.tools is not None
    assert config.logging is not None
    assert config.retry is not None


def test_config_validation():
    """Test config validation."""
    config = ReverseEngineeringConfig.from_env()
    
    # Should not raise
    config.validate()


def test_config_validation_invalid_model():
    """Test config validation with invalid model."""
    config = ReverseEngineeringConfig.from_env()
    config.model.DEFAULT_MODEL = "invalid-model"
    
    with pytest.raises(ValueError, match="Invalid model"):
        config.validate()


def test_config_validation_invalid_format():
    """Test config validation with invalid output format."""
    config = ReverseEngineeringConfig.from_env()
    config.output.DEFAULT_FORMAT = "invalid-format"
    
    with pytest.raises(ValueError, match="Invalid output format"):
        config.validate()
