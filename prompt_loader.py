"""
Prompt Loader Module
====================

Loads prompts from markdown files in the prompts/ directory.
Supports template variable substitution.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

from utils import setup_logging

logger = setup_logging(__name__)

# Base directory for prompts
PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt(prompt_name: str, **kwargs) -> str:
    """
    Load a prompt from a markdown file and substitute variables.
    
    Args:
        prompt_name: Name of the prompt file (without .md extension)
        **kwargs: Variables to substitute in the prompt template
    
    Returns:
        Formatted prompt string
    
    Raises:
        FileNotFoundError: If prompt file doesn't exist
    """
    prompt_file = PROMPTS_DIR / f"{prompt_name}.md"
    
    if not prompt_file.exists():
        logger.error(f"Prompt file not found: {prompt_file}")
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")
    
    try:
        prompt_template = prompt_file.read_text(encoding='utf-8')
        
        # Substitute variables
        if kwargs:
            prompt = prompt_template.format(**kwargs)
        else:
            prompt = prompt_template
        
        logger.debug(f"Loaded prompt: {prompt_name}")
        return prompt
        
    except KeyError as e:
        logger.error(f"Missing template variable in {prompt_name}: {e}")
        raise ValueError(f"Missing template variable in prompt {prompt_name}: {e}")
    except Exception as e:
        logger.error(f"Error loading prompt {prompt_name}: {e}", exc_info=True)
        raise


def load_system_prompt() -> str:
    """
    Load the default system prompt for reverse engineering.
    
    Returns:
        System prompt string
    """
    return load_prompt("system_prompt")


def load_analysis_system_prompt(project_dir: Path, output_dir: Path) -> str:
    """
    Load the system prompt for code analysis.
    
    Args:
        project_dir: Project directory being analyzed
        output_dir: Output directory for analysis results
    
    Returns:
        Formatted system prompt
    """
    return load_prompt(
        "analysis_prompt",
        project_dir=str(project_dir),
        output_dir=str(output_dir)
    )


def load_specification_system_prompt(
    project_name: str,
    tech_stack: str,
    routes_count: int,
    components_count: int
) -> str:
    """
    Load the system prompt for specification generation.
    
    Args:
        project_name: Name of the project
        tech_stack: Technology stack summary
        routes_count: Number of API routes
        components_count: Number of UI components
    
    Returns:
        Formatted system prompt
    """
    return load_prompt(
        "specification_prompt",
        project_name=project_name,
        tech_stack=tech_stack,
        routes_count=routes_count,
        components_count=components_count
    )


def load_analysis_task_prompt(project_path: Path, output_dir: Path) -> str:
    """
    Load the task prompt for code analysis.
    
    Args:
        project_path: Path to project being analyzed
        output_dir: Output directory for results
    
    Returns:
        Formatted task prompt
    """
    return load_prompt(
        "analysis_task",
        project_path=str(project_path),
        output_dir=str(output_dir)
    )


def load_specification_task_prompt(
    project_path: Path,
    output_dir: Path,
    tech_stack: Dict[str, Any],
    routes: list,
    components: list,
    database: Dict[str, Any],
    output_format: str = "json"
) -> str:
    """
    Load the task prompt for specification generation.
    
    Args:
        project_path: Project directory
        output_dir: Output directory
        tech_stack: Technology stack data
        routes: API routes list
        components: UI components list
        database: Database schema data
        output_format: Output format (json or yaml)
    
    Returns:
        Formatted task prompt
    """
    # Format data for prompt
    tech_stack_json = json.dumps(tech_stack, indent=2)
    database_json = json.dumps(database, indent=2)
    
    routes_count = len(routes)
    routes_sample = json.dumps(routes[:10], indent=2)
    if routes_count > 10:
        routes_sample += "\n... and more"
    
    components_count = len(components)
    components_sample = json.dumps(components[:10], indent=2)
    if components_count > 10:
        components_sample += "\n... and more"
    
    # Determine file extension and format example
    feature_file_ext = "yaml" if output_format == "yaml" else "json"
    feature_file_name = f"feature_list.{feature_file_ext}"
    
    if output_format == "yaml":
        format_example = """```yaml
- category: functional
  description: Test description
  steps:
    - 'Step 1: Action'
    - 'Step 2: Verification'
  passes: true
```"""
    else:
        format_example = """```json
[
  {
    "category": "functional",
    "description": "Test description",
    "steps": [
      "Step 1: Action",
      "Step 2: Verification"
    ],
    "passes": true
  }
]
```"""
    
    return load_prompt(
        "specification_task",
        output_dir=str(output_dir.resolve()),
        project_name=project_path.name,
        tech_stack_json=tech_stack_json,
        routes_count=routes_count,
        routes_sample=routes_sample,
        components_count=components_count,
        components_sample=components_sample,
        database_json=database_json,
        feature_file_name=feature_file_name,
        output_format=output_format.upper(),
        format_example=format_example
    )


def list_available_prompts() -> list[str]:
    """
    List all available prompt files.
    
    Returns:
        List of prompt names (without .md extension)
    """
    if not PROMPTS_DIR.exists():
        logger.warning(f"Prompts directory not found: {PROMPTS_DIR}")
        return []
    
    prompts = []
    for file in PROMPTS_DIR.glob("*.md"):
        prompts.append(file.stem)
    
    return sorted(prompts)
