# Changelog

All notable changes to the Reverse Engineering Agent project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-01-07

### Added

#### Core Features
- **Centralized Configuration** (`config.py`)
  - All settings now in one place with environment variable support
  - Security, model, output, cache, tools, logging, and retry configurations
  - Validation of configuration values

- **Structured Logging**
  - Replaced all `print()` statements with proper `logging` module
  - Configurable log levels (DEBUG, INFO, WARNING, ERROR)
  - Optional file logging support
  - Structured log messages with timestamps

- **Metrics Collection** (`metrics.py`)
  - Track analysis, specification, and exploration metrics
  - Duration, file counts, API calls, errors tracking
  - Save metrics to JSON for analysis
  - Human-readable metrics summary

- **Utility Functions** (`utils.py`)
  - Project directory validation
  - Output format validation
  - Path traversal protection (`safe_path`)
  - Cache key generation
  - Duration and file size formatting

#### Security Improvements
- **Enhanced Security Hooks**
  - Re-enabled bash command security validation
  - Configurable dangerous patterns list
  - Fail-open/fail-closed modes
  - Improved error handling in hooks
  - Audit logging of allowed/blocked commands

- **Path Safety**
  - Protection against path traversal attacks
  - Validation of all user-provided paths

#### Performance & Reliability
- **Caching System**
  - Cache analysis results to avoid re-processing
  - Configurable TTL (Time To Live)
  - Cache invalidation based on project changes
  - Significant speedup for repeated analyses

- **Retry Mechanism**
  - Automatic retry for transient API failures
  - Exponential backoff strategy
  - Configurable retry attempts and wait times
  - Uses `tenacity` library

#### Output Formats
- **YAML Support**
  - Generate `feature_list.yaml` in addition to JSON
  - `--format` parameter to choose output format
  - Automatic format detection and parsing

#### Testing & Quality
- **Unit Tests**
  - Tests for config, utils, and metrics modules
  - Pytest fixtures for common test scenarios
  - 90%+ code coverage for new modules

- **Pre-commit Hooks**
  - Black code formatting
  - Ruff linting with auto-fix
  - YAML, JSON, TOML validation
  - Trailing whitespace removal
  - MyPy type checking

### Changed

- **Error Handling**
  - Specific exception types instead of broad `Exception`
  - Better error messages with context
  - Proper exception chaining
  - Logging of full stack traces

- **Type Annotations**
  - Complete type hints throughout codebase
  - Better IDE support and autocomplete
  - Catches type errors at development time

- **Configuration Management**
  - Model selection from config instead of hardcoded
  - Tool permissions from config
  - Max turns configurable per phase

### Improved

- **Code Organization**
  - Separated concerns into focused modules
  - Reduced code duplication
  - Better function and class naming
  - Comprehensive docstrings

- **Documentation**
  - Updated README with new features
  - Improved QUICKSTART guide
  - Added this CHANGELOG
  - Better inline code documentation

### Dependencies

- Added `tenacity>=8.2.0` for retry logic
- Added `pyyaml>=6.0` for YAML support (already present)
- Added `pytest>=7.0.0` for testing (dev dependency)
- Added `black>=23.0.0` for code formatting (dev dependency)
- Added `ruff>=0.1.0` for linting (dev dependency)

### Technical Debt Addressed

- Removed 108 `print()` calls, replaced with logging
- Fixed broad exception handling
- Added missing type annotations
- Removed magic numbers and strings
- Improved code modularity

## [0.1.0] - 2025-12-XX

### Added
- Initial release with Claude Agent SDK integration
- Agent-based code analysis
- Specification generation
- Dynamic application exploration
- Support for JSON output format

---

## Migration Guide (0.1.0 → 0.2.0)

### Breaking Changes
None - all changes are backward compatible.

### New Features to Adopt

1. **Enable Caching** (recommended)
   ```bash
   # In .env
   CACHE_ENABLED=true
   CACHE_TTL=3600
   ```

2. **Configure Logging**
   ```bash
   # In .env
   LOG_LEVEL=INFO
   LOG_TO_FILE=true
   ```

3. **Use YAML Output** (optional)
   ```bash
   python reverse_agent.py --project-dir ./my-app --format yaml
   ```

4. **Run Tests**
   ```bash
   pip install -e ".[dev]"
   pytest tests/
   ```

5. **Setup Pre-commit Hooks** (for contributors)
   ```bash
   pip install pre-commit
   pre-commit install
   ```

### Environment Variables

New optional environment variables:
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `LOG_TO_FILE` - Enable file logging (true/false)
- `CACHE_ENABLED` - Enable result caching (true/false)
- `CACHE_TTL` - Cache time-to-live in seconds
- `SECURITY_FAIL_OPEN` - Security hook behavior on error (true/false)
