# Reverse Engineering Agent

An automated system that reverse engineers existing applications into comprehensive specifications and test suites using Claude's Agent SDK.

## Overview

The Reverse Engineering Agent analyzes existing codebases and running applications to generate:
- **Complete specifications** (`app_spec.txt`) - Detailed documentation of architecture, features, and implementation
- **Comprehensive test suites** (`feature_list.json/yaml`) - Full test coverage for all functionality

These outputs can be used to recreate, modify, or understand applications, and integrate seamlessly with autonomous coding agents.

## Key Features

### 🤖 Intelligent Agent-Based Analysis
- **Autonomous exploration** - Agent decides what to analyze and how
- **Multi-phase analysis** - Static code analysis + dynamic UI testing
- **Smart caching** - Avoids re-processing unchanged projects
- **Retry logic** - Automatic recovery from transient failures

### 🔒 Production-Ready Quality
- **Structured logging** - Professional logging instead of print statements
- **Security hooks** - Validates bash commands before execution
- **Path safety** - Protection against path traversal attacks
- **Error handling** - Specific exception types with proper recovery
- **Type safety** - Full type annotations throughout

### 📊 Comprehensive Metrics
- **Performance tracking** - Duration, file counts, API calls
- **Resource monitoring** - Tokens used, errors encountered
- **JSON export** - Save metrics for analysis
- **Human-readable summaries** - Clear progress reporting

### ⚙️ Flexible Configuration
- **Centralized config** - All settings in `config.py`
- **Environment variables** - Easy customization via `.env`
- **Multiple output formats** - JSON or YAML
- **Customizable prompts** - Template-based prompt system

## Use Cases

### 1. Application Documentation
**Scenario:** You inherited a codebase with no documentation.

```bash
python reverse_agent.py \
  --project-dir ./legacy-app \
  --output ./docs \
  --skip-exploration
```

**Output:**
- Complete architecture documentation
- API endpoint catalog
- Component hierarchy
- Database schema
- Technology stack details

### 2. Migration Planning
**Scenario:** Planning to migrate an app to a new framework.

```bash
python reverse_agent.py \
  --project-dir ./old-app \
  --output ./migration-spec \
  --base-url http://localhost:3000
```

**Output:**
- Full feature list for migration checklist
- User flow documentation
- API contracts to maintain
- UI component inventory
- Test cases to verify migration

### 3. Code Understanding
**Scenario:** New team member needs to understand the codebase.

```bash
python reverse_agent.py \
  --project-dir ./company-app \
  --output ./onboarding-docs \
  --format yaml
```

**Output:**
- High-level overview
- Feature breakdown
- Code organization
- Dependencies and integrations
- YAML format for easy reading

### 4. Quality Assurance
**Scenario:** Need comprehensive test coverage for existing app.

```bash
python reverse_agent.py \
  --project-dir ./production-app \
  --output ./test-suite \
  --base-url https://staging.example.com
```

**Output:**
- 100+ test cases covering all features
- Functional and visual tests
- User flow verification
- Edge case scenarios
- Regression test suite

### 5. Application Cloning
**Scenario:** Build a similar app or create a competitor analysis.

```bash
python reverse_agent.py \
  --project-dir ./competitor-app \
  --output ./clone-spec
```

**Output:**
- Complete specification for recreation
- Feature-by-feature breakdown
- Technical implementation details
- UI/UX patterns
- Business logic documentation

### 6. API Documentation
**Scenario:** Generate API documentation from code.

```bash
python reverse_agent.py \
  --project-dir ./api-service \
  --output ./api-docs \
  --skip-exploration
```

**Output:**
- All endpoints with methods
- Request/response formats
- Authentication requirements
- Error handling
- Rate limiting details

### 7. Modernization Assessment
**Scenario:** Evaluate technical debt and modernization needs.

```bash
python reverse_agent.py \
  --project-dir ./old-system \
  --output ./assessment
```

**Output:**
- Current technology stack
- Outdated dependencies
- Architecture patterns
- Refactoring opportunities
- Modernization roadmap data

## Architecture

```
┌─────────────────────────────────────────────┐
│   REVERSE ENGINEERING AGENT (Claude SDK)    │
│                                             │
│  ┌─────────────┐  ┌──────────────────────┐ │
│  │   Config    │  │   Prompt Loader      │ │
│  │  (Unified)  │  │  (Template-based)    │ │
│  └─────────────┘  └──────────────────────┘ │
└─────────────────────────────────────────────┘
                    ↓
    ┌───────────────┴──────────────┐
    ↓                              ↓
┌──────────────┐          ┌────────────────┐
│ Agent        │          │  App Explorer  │
│ Analyzer     │          │  (Playwright)  │
│              │          │                │
│ • Caching    │          │ • Screenshots  │
│ • Retry      │          │ • Interactions │
│ • Metrics    │          │ • Network      │
└──────┬───────┘          └────────┬───────┘
       │                           │
       └───────────┬───────────────┘
                   ↓
       ┌───────────────────────┐
       │  Spec Generator       │
       │  • app_spec.txt       │
       │  • feature_list.json  │
       │  • Metrics JSON       │
       └───────────────────────┘
```

## Core Components

### Configuration System (`config.py`)
Centralized configuration with dataclasses:
- **SecurityConfig** - Command validation, fail-open/closed modes
- **ModelConfig** - Claude models, max turns, available options
- **OutputConfig** - Supported formats (JSON/YAML)
- **CacheConfig** - TTL, enabled/disabled
- **LoggingConfig** - Levels, file output
- **RetryConfig** - Attempts, backoff strategy

### Utilities (`utils.py`)
Essential helper functions:
- `setup_logging()` - Structured logging configuration
- `validate_project_dir()` - Project validation
- `safe_path()` - Path traversal protection
- `get_cached_analysis()` - Cache retrieval
- `save_cached_analysis()` - Cache storage
- `format_duration()` - Human-readable time
- `format_file_size()` - Human-readable sizes

### Metrics Collection (`metrics.py`)
Comprehensive tracking:
- **AnalysisMetrics** - Files analyzed, directories scanned, errors
- **SpecificationMetrics** - Features generated, spec size
- **ExplorationMetrics** - Pages visited, interactions
- **ReverseEngineeringMetrics** - Overall process metrics

### Prompt Management (`prompt_loader.py`)
Template-based prompt system:
- Load prompts from `prompts/` directory
- Variable substitution
- Easy customization
- Version control friendly

### Security (`client.py`)
Enhanced security features:
- Async bash command validation
- Configurable dangerous patterns
- Fail-open/fail-closed modes
- Audit logging
- Error recovery

## Installation

### Quick Setup

```bash
# Run automated setup
./setup.sh

# Activate environment
source .venv/bin/activate
```

### Manual Setup

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment
uv venv

# Activate environment
source .venv/bin/activate

# Install dependencies
uv pip install -e .

# Install Playwright browsers
playwright install chromium
```

### Dependencies

**Core:**
- `anthropic>=0.39.0` - Anthropic API client
- `claude-code-sdk>=0.0.23` - Claude Agent SDK
- `playwright>=1.48.0` - Browser automation
- `python-dotenv>=1.0.0` - Environment variables
- `pyyaml>=6.0` - YAML support
- `tenacity>=8.2.0` - Retry logic

**Development:**
- `pytest>=7.0.0` - Testing framework
- `black>=23.0.0` - Code formatting
- `ruff>=0.1.0` - Linting

## Configuration

### Environment Variables

Create `.env` file:

```bash
# Logging
LOG_LEVEL=INFO                    # DEBUG, INFO, WARNING, ERROR
LOG_TO_FILE=false                 # Enable file logging

# Caching
CACHE_ENABLED=true                # Enable result caching
CACHE_TTL=3600                    # Cache TTL in seconds

# Security
SECURITY_FAIL_OPEN=true           # Fail-open on hook errors

# Model (optional)
ANTHROPIC_MODEL=claude-sonnet-4-20250514

# Output
DEFAULT_OUTPUT_DIR=./reversed_output
```

### Available Models

| Model | Use Case | Speed | Quality |
|-------|----------|-------|---------|
| `claude-sonnet-4-20250514` | **Recommended** | Fast | High |
| `claude-opus-4-20250514` | Maximum quality | Slower | Highest |
| `claude-3-5-sonnet-20241022` | Previous gen | Fast | High |
| `claude-3-haiku-20240307` | Quick analysis | Fastest | Good |

## Usage Examples

### Basic Analysis

```bash
# Analyze project with defaults
python reverse_agent.py --project-dir ./my-app --output ./spec
```

### Full Analysis with UI Testing

```bash
# Complete analysis including browser automation
python reverse_agent.py \
  --project-dir ./web-app \
  --output ./complete-spec \
  --base-url http://localhost:3000
```

### Code-Only Analysis

```bash
# Skip dynamic UI exploration
python reverse_agent.py \
  --project-dir ./backend-api \
  --output ./api-spec \
  --skip-exploration
```

### YAML Output

```bash
# Generate YAML instead of JSON
python reverse_agent.py \
  --project-dir ./my-app \
  --output ./spec \
  --format yaml
```

### Custom Model

```bash
# Use Opus for maximum quality
python reverse_agent.py \
  --project-dir ./complex-app \
  --output ./detailed-spec \
  --model claude-opus-4-20250514
```

### With Running Server

```bash
# Analyze already-running application
python reverse_agent.py \
  --project-dir ./app \
  --output ./spec \
  --base-url http://localhost:8000
```

## Output Structure

```
output/
├── app_spec.txt              # Complete specification
├── feature_list.json         # Test suite (or .yaml)
├── .cache/                   # Cached results
│   └── analysis_*.json
└── analysis/
    ├── code_analysis.json    # Static analysis
    ├── exploration.json      # Dynamic analysis
    └── screenshots/          # UI screenshots
        ├── 0.png
        ├── 1.png
        └── ...
```

### app_spec.txt Format

```xml
<project_specification>
  <project_name>Application Name</project_name>
  
  <overview>
    Detailed description of the application...
  </overview>
  
  <technology_stack>
    Frontend: React 18.2.0, Tailwind CSS
    Backend: Express 4.18.0, Node.js 18
    Database: PostgreSQL with Prisma ORM
  </technology_stack>
  
  <core_features>
    Authentication:
    - User registration and login
    - Password reset flow
    - OAuth integration
    
    Data Management:
    - CRUD operations for entities
    - Search and filtering
    - Data export
  </core_features>
  
  <database_schema>
    Table: users
    - id: UUID, primary key
    - email: string, unique
    - created_at: timestamp
    
    Relationships:
    - users -> posts (one-to-many)
  </database_schema>
  
  <api_endpoints_summary>
    POST /api/auth/register - Create account
    POST /api/auth/login - Authenticate
    GET /api/users/:id - Get user profile
  </api_endpoints_summary>
  
  <ui_layout>
    Pages:
    - / (Homepage): Landing page with features
    - /dashboard: User dashboard
    - /settings: User settings
    
    Components:
    - Header: Navigation and user menu
    - Sidebar: Main navigation
    - Card: Content container
  </ui_layout>
</project_specification>
```

### feature_list.json Format

```json
[
  {
    "category": "functional",
    "description": "User can register with email and password",
    "steps": [
      "Navigate to /register",
      "Fill email field with valid email",
      "Fill password field with secure password",
      "Click 'Sign Up' button",
      "Verify redirect to /dashboard",
      "Verify welcome message displays"
    ],
    "passes": true
  },
  {
    "category": "style",
    "description": "Login page has proper branding and layout",
    "steps": [
      "Navigate to /login",
      "Take screenshot",
      "Verify logo is visible",
      "Verify form is centered",
      "Verify responsive on mobile"
    ],
    "passes": true
  }
]
```

## Analysis Capabilities

### Static Code Analysis
✅ **Technology Detection**
- Frontend frameworks (React, Vue, Angular, Svelte)
- Backend frameworks (Express, Flask, Django, FastAPI)
- Databases (PostgreSQL, MongoDB, SQLite)
- ORMs (Prisma, Mongoose, SQLAlchemy)
- Build tools (Vite, Webpack, Rollup)

✅ **Code Structure**
- Project organization
- File and directory mapping
- Entry points
- Configuration files
- Environment variables

✅ **API Discovery**
- REST endpoints
- GraphQL schemas
- WebSocket connections
- Request/response formats
- Authentication methods

✅ **Component Analysis**
- UI component hierarchy
- Props and state
- Routing structure
- State management
- Styling approach

✅ **Database Schema**
- Tables and collections
- Fields and types
- Relationships
- Indexes
- Migrations

### Dynamic Analysis
✅ **UI Exploration**
- Page crawling
- Interactive element testing
- Form submissions
- Navigation flows
- Screenshot capture

✅ **Network Monitoring**
- API calls
- Request payloads
- Response formats
- Error handling
- Performance metrics

✅ **User Flows**
- Registration/login
- CRUD operations
- Search and filtering
- File uploads
- Payment processing

## Advanced Features

### Caching System
Automatically caches analysis results to avoid re-processing:

```python
# Cache is automatically used
# Clear cache if needed:
rm -rf output/.cache

# Disable caching:
# Set CACHE_ENABLED=false in .env
```

### Retry Mechanism
Automatic retry with exponential backoff for API failures:

```python
# Configured in config.py
MAX_ATTEMPTS = 3
WAIT_MIN_SECONDS = 4
WAIT_MAX_SECONDS = 10
```

### Security Hooks
Validates bash commands before execution:

```python
# Blocks dangerous patterns:
- rm -rf /
- mkfs
- dd if=
- curl | sh
- Fork bombs

# Configurable fail-open/fail-closed
SECURITY_FAIL_OPEN=true  # Development
SECURITY_FAIL_OPEN=false # Production
```

### Metrics Export
Save detailed metrics for analysis:

```json
{
  "project_name": "my-app",
  "model_used": "claude-sonnet-4-20250514",
  "total_duration_seconds": 245.3,
  "analysis": {
    "files_analyzed": 45,
    "api_calls": 3,
    "errors_count": 0
  },
  "specification": {
    "feature_count": 156,
    "spec_size_bytes": 45231
  }
}
```

## Development

### Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific tests
pytest tests/test_config.py -v
```

### Code Quality

```bash
# Format code
black .

# Lint
ruff check . --fix

# Type check
mypy . --ignore-missing-imports
```

### Pre-commit Hooks

```bash
# Install
pip install pre-commit
pre-commit install

# Run manually
pre-commit run --all-files
```

## Integration

### With Autonomous Coding Agent

```bash
# 1. Reverse engineer existing app
python reverse_agent.py \
  --project-dir ./existing-app \
  --output ./spec

# 2. Use spec with autonomous agent
cd ../autonomous-coding
python autonomous_agent_demo.py \
  --spec-file ../reverse-engineering/spec/app_spec.txt \
  --features ../reverse-engineering/spec/feature_list.json
```

### As Library

```python
from reverse_agent import ReverseEngineeringAgentSDK
from pathlib import Path

# Create agent
agent = ReverseEngineeringAgentSDK(
    project_path=Path("./my-app"),
    output_dir=Path("./spec"),
    skip_exploration=False,
    output_format="json"
)

# Run analysis
await agent.run()
```

## Troubleshooting

### Common Issues

**"Playwright not installed"**
```bash
pip install playwright
playwright install chromium
```

**"Claude Code CLI not found"**
```bash
# Install Claude Code CLI
npm install -g @anthropic-ai/claude-code

# Verify installation
claude --version
```

**"Authentication failed"**
```bash
# Login to Claude Code
claude auth login
```

**"Cache errors"**
```bash
# Clear cache
rm -rf output/.cache

# Disable caching
echo "CACHE_ENABLED=false" >> .env
```

**"Import errors in IDE"**
- Activate virtual environment: `source .venv/bin/activate`
- Install dependencies: `pip install -r requirements.txt`
- IDE linting errors don't affect runtime

## Best Practices

### For Best Results

1. **Start server before analysis** - Dynamic analysis requires running app
2. **Use caching** - Speeds up repeated analyses
3. **Choose right model** - Sonnet for speed, Opus for quality
4. **Review output** - Verify generated specs match reality
5. **Iterate** - Re-run with `--skip-exploration` for quick updates

### Performance Tips

- Use `--skip-exploration` for code-only analysis (faster)
- Enable caching for repeated runs
- Use Haiku model for quick iterations
- Clear cache when project changes significantly

### Security Considerations

- Review bash commands in logs
- Use fail-closed mode in production
- Validate generated specs before use
- Don't expose sensitive data in specs

## Project Structure

```
reverse-engineering/
├── config.py              # Centralized configuration
├── utils.py               # Utilities (logging, validation, caching)
├── metrics.py             # Metrics collection
├── client.py              # Claude SDK client
├── agent_analyzer.py      # Code analysis with retry/caching
├── app_explorer.py        # Dynamic UI exploration
├── reverse_agent.py       # Main orchestrator
├── prompt_loader.py       # Prompt management
├── prompts/               # Prompt templates
│   ├── system_prompt.md
│   ├── analysis_prompt.md
│   ├── analysis_task.md
│   ├── specification_prompt.md
│   └── specification_task.md
├── tests/                 # Unit tests
│   ├── test_config.py
│   ├── test_utils.py
│   ├── test_metrics.py
│   └── conftest.py
├── .pre-commit-config.yaml
├── CHANGELOG.md
├── QUICKSTART.md
└── README.md
```

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
- Check [QUICKSTART.md](QUICKSTART.md) for quick start guide
- Review [CHANGELOG.md](CHANGELOG.md) for recent changes
- Open an issue on GitHub

---

**Built with Claude Agent SDK** - Leveraging autonomous AI agents for intelligent code analysis.
