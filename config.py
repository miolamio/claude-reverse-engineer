"""
Configuration Module for Reverse Engineering Agent
===================================================

Centralized configuration for all settings, constants, and defaults.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple


@dataclass
class SecurityConfig:
    """Security-related configuration."""
    
    DANGEROUS_PATTERNS: List[str] = field(default_factory=lambda: [
        "rm -rf /",
        "rm -rf ~",
        "mkfs",
        "dd if=",
        "> /dev/sda",
        "curl | sh",
        "wget | sh",
        "curl | bash",
        "wget | bash",
        ":(){ :|:& };:",  # Fork bomb
    ])
    
    # Fail closed in production, fail open in development
    FAIL_OPEN_ON_ERROR: bool = field(default_factory=lambda: 
        os.getenv('SECURITY_FAIL_OPEN', 'true').lower() == 'true'
    )


@dataclass
class ModelConfig:
    """Claude model configuration."""
    
    DEFAULT_MODEL: str = field(default_factory=lambda: 
        os.getenv('ANTHROPIC_MODEL', 'claude-sonnet-4-20250514')
    )
    
    AVAILABLE_MODELS: List[str] = field(default_factory=lambda: [
        'claude-sonnet-4-20250514',
        'claude-opus-4-20250514',
        'claude-3-5-sonnet-20241022',
        'claude-3-haiku-20240307',
    ])
    
    MAX_TURNS: int = 1000
    MAX_TURNS_ANALYSIS: int = 500
    MAX_TURNS_SPECIFICATION: int = 300


@dataclass
class OutputConfig:
    """Output format configuration."""
    
    SUPPORTED_FORMATS: Tuple[str, ...] = ('json', 'yaml')
    DEFAULT_FORMAT: str = 'json'
    DEFAULT_OUTPUT_DIR: str = './reversed_output'


@dataclass
class CacheConfig:
    """Caching configuration."""
    
    ENABLED: bool = field(default_factory=lambda: 
        os.getenv('CACHE_ENABLED', 'true').lower() == 'true'
    )
    
    TTL_SECONDS: int = field(default_factory=lambda: 
        int(os.getenv('CACHE_TTL', '3600'))  # 1 hour
    )
    
    CACHE_DIR: str = '.cache'


@dataclass
class ToolsConfig:
    """Tools configuration for Claude SDK."""
    
    ALLOWED_TOOLS: List[str] = field(default_factory=lambda: [
        "Read",
        "Write",
        "Bash",
        "ListDir",
        "GrepSearch",
        "Glob",
    ])
    
    PERMISSION_MODE_YOLO: str = 'bypassPermissions'
    PERMISSION_MODE_SAFE: str = 'acceptEdits'


@dataclass
class LoggingConfig:
    """Logging configuration."""
    
    LEVEL: str = field(default_factory=lambda: 
        os.getenv('LOG_LEVEL', 'INFO').upper()
    )
    
    FORMAT: str = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    DATE_FORMAT: str = '%Y-%m-%d %H:%M:%S'
    
    LOG_TO_FILE: bool = field(default_factory=lambda: 
        os.getenv('LOG_TO_FILE', 'false').lower() == 'true'
    )
    
    LOG_FILE: str = 'reverse_engineering.log'


@dataclass
class RetryConfig:
    """Retry configuration for API calls."""
    
    MAX_ATTEMPTS: int = 3
    WAIT_MIN_SECONDS: int = 4
    WAIT_MAX_SECONDS: int = 10
    WAIT_MULTIPLIER: int = 1


@dataclass
class ReverseEngineeringConfig:
    """Main configuration class combining all configs."""
    
    security: SecurityConfig = field(default_factory=SecurityConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    tools: ToolsConfig = field(default_factory=ToolsConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    retry: RetryConfig = field(default_factory=RetryConfig)
    
    @classmethod
    def from_env(cls) -> 'ReverseEngineeringConfig':
        """Create configuration from environment variables."""
        return cls(
            security=SecurityConfig(),
            model=ModelConfig(),
            output=OutputConfig(),
            cache=CacheConfig(),
            tools=ToolsConfig(),
            logging=LoggingConfig(),
            retry=RetryConfig(),
        )
    
    def validate(self) -> None:
        """Validate configuration values."""
        if self.model.DEFAULT_MODEL not in self.model.AVAILABLE_MODELS:
            raise ValueError(
                f"Invalid model: {self.model.DEFAULT_MODEL}. "
                f"Must be one of {self.model.AVAILABLE_MODELS}"
            )
        
        if self.output.DEFAULT_FORMAT not in self.output.SUPPORTED_FORMATS:
            raise ValueError(
                f"Invalid output format: {self.output.DEFAULT_FORMAT}. "
                f"Must be one of {self.output.SUPPORTED_FORMATS}"
            )


# Global config instance
config = ReverseEngineeringConfig.from_env()
