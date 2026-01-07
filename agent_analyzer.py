"""
Agent-Based Code Analyzer
==========================

Uses Claude Agent SDK to analyze codebases intelligently.
The agent can read files, run commands, and understand code structure.
"""

import asyncio
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

from claude_code_sdk import AssistantMessage, UserMessage, TextBlock, ToolUseBlock, ToolResultBlock
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from client import create_analysis_client, create_specification_client
from config import config
from utils import setup_logging, get_cached_analysis, save_cached_analysis
from metrics import AnalysisMetrics, SpecificationMetrics
from prompt_loader import load_analysis_task_prompt, load_specification_task_prompt

logger = setup_logging(__name__)


@retry(
    stop=stop_after_attempt(config.retry.MAX_ATTEMPTS),
    wait=wait_exponential(
        multiplier=config.retry.WAIT_MULTIPLIER,
        min=config.retry.WAIT_MIN_SECONDS,
        max=config.retry.WAIT_MAX_SECONDS
    ),
    retry=retry_if_exception_type((ConnectionError, TimeoutError)),
    reraise=True
)
async def query_with_retry(client, prompt: str):
    """
    Query Claude with automatic retry on transient failures.
    
    Args:
        client: ClaudeSDKClient instance
        prompt: Query prompt
    
    Raises:
        Exception: If all retry attempts fail
    """
    logger.debug("Sending query to Claude")
    await client.query(prompt)


async def analyze_with_agent(
    project_path: Path,
    output_dir: Path,
    model: Optional[str] = None,
    use_cache: bool = True
) -> Dict[str, Any]:
    """
    Analyze a project using Claude Agent SDK.
    
    The agent will:
    1. Explore the project structure
    2. Read and understand key files
    3. Extract technology stack, routes, components
    4. Save analysis to JSON
    
    Args:
        project_path: Path to project to analyze
        output_dir: Where to save analysis results
        model: Claude model to use
        use_cache: Whether to use cached results if available
    
    Returns:
        Analysis results dictionary
    """
    logger.info("Starting agent-based code analysis")
    logger.info(f"Project: {project_path}")
    logger.info(f"Output: {output_dir}")
    
    # Initialize metrics
    metrics = AnalysisMetrics()
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Check cache first
    if use_cache and config.cache.ENABLED:
        cache_dir = output_dir.parent / config.cache.CACHE_DIR
        cached = get_cached_analysis(project_path, cache_dir, model=model)
        if cached:
            logger.info("Using cached analysis results")
            return cached
    
    # Create analysis client
    try:
        client = create_analysis_client(project_path, output_dir, model)
    except Exception as e:
        logger.error(f"Failed to create analysis client: {e}", exc_info=True)
        raise
    
    # Load analysis task prompt from file
    prompt = load_analysis_task_prompt(project_path, output_dir)
    
    analysis_result = {
        'tech_stack': {},
        'routes': [],
        'components': [],
        'database': {},
        'file_structure': {},
        'dependencies': {}
    }
    
    try:
        async with client:
            # Send analysis request with retry
            await query_with_retry(client, prompt)
            metrics.api_calls += 1
            
            # Process response
            async for msg in client.receive_response():
                msg_type = type(msg).__name__
                
                if msg_type == "AssistantMessage":
                    for block in msg.content:
                        block_type = type(block).__name__
                        
                        if block_type == "TextBlock":
                            # Log agent's thoughts
                            logger.debug(f"Agent: {block.text[:200]}...")
                        
                        elif block_type == "ToolUseBlock":
                            # Track tool usage
                            tool_name = block.name
                            logger.debug(f"Using tool: {tool_name}")
                            
                            if tool_name == "Read":
                                metrics.files_analyzed += 1
                            elif tool_name == "ListDir":
                                metrics.directories_scanned += 1
                
                elif msg_type == "UserMessage":
                    # Tool results
                    for block in msg.content:
                        if type(block).__name__ == "ToolResultBlock":
                            is_error = getattr(block, "is_error", False)
                            if is_error:
                                logger.warning("Tool execution error")
                                metrics.errors_count += 1
            
            # Read the generated analysis file
            analysis_file = output_dir / 'code_analysis.json'
            if analysis_file.exists():
                try:
                    with open(analysis_file) as f:
                        analysis_result = json.load(f)
                    logger.info(f"Analysis complete: {analysis_file}")
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON in analysis file: {e}")
                    metrics.errors_count += 1
            else:
                logger.warning("Analysis file not created, using fallback")
        
        # Save to cache
        if config.cache.ENABLED:
            cache_dir = output_dir.parent / config.cache.CACHE_DIR
            save_cached_analysis(project_path, cache_dir, analysis_result, model=model)
        
    except ConnectionError as e:
        logger.error(f"Connection error during analysis: {e}")
        metrics.errors_count += 1
        raise
    except TimeoutError as e:
        logger.error(f"Timeout during analysis: {e}")
        metrics.errors_count += 1
        raise
    except Exception as e:
        logger.error(f"Error during agent analysis: {e}", exc_info=True)
        metrics.errors_count += 1
        raise
    finally:
        metrics.finish()
        logger.info(f"Analysis metrics: {metrics.to_dict()}")
    
    return analysis_result


async def generate_spec_with_agent(
    project_path: Path,
    analysis_data: Dict[str, Any],
    output_dir: Path,
    model: Optional[str] = None,
    output_format: str = "json"
) -> tuple[str, list]:
    """
    Generate app_spec.txt and feature_list (JSON or YAML) using Claude Agent SDK.
    
    Args:
        project_path: Project directory
        analysis_data: Results from code analysis
        output_dir: Where to save generated files
        model: Claude model to use
        output_format: Output format for feature_list ('json' or 'yaml')
    
    Returns:
        Tuple of (app_spec_content, feature_list)
    """
    logger.info("Starting agent-based specification generation")
    
    # Initialize metrics
    metrics = SpecificationMetrics()
    
    from client import create_specification_client
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create specification client
    try:
        client = create_specification_client(project_path, analysis_data, model)
    except Exception as e:
        logger.error(f"Failed to create specification client: {e}", exc_info=True)
        raise
    
    # Create context from analysis
    tech_stack = analysis_data.get('tech_stack', {})
    routes = analysis_data.get('routes', [])
    components = analysis_data.get('components', [])
    database = analysis_data.get('database', {})
    
    logger.info(f"Output will be saved to: {output_dir.resolve()}")
    
    # Convert to absolute path
    abs_output_dir = output_dir.resolve()
    
    # Determine file extension
    feature_file_ext = "yaml" if output_format == "yaml" else "json"
    feature_file_name = f"feature_list.{feature_file_ext}"
    
    # Load specification task prompt from file
    prompt = load_specification_task_prompt(
        project_path=project_path,
        output_dir=abs_output_dir,
        tech_stack=tech_stack,
        routes=routes,
        components=components,
        database=database,
        output_format=output_format
    )
    
    app_spec = ""
    feature_list = []
    
    try:
        async with client:
            # Send specification request with retry
            await query_with_retry(client, prompt)
            metrics.api_calls += 1
            
            # Process response
            async for msg in client.receive_response():
                msg_type = type(msg).__name__
                
                if msg_type == "AssistantMessage":
                    for block in msg.content:
                        if type(block).__name__ == "TextBlock":
                            logger.debug(f"Agent: {block.text[:150]}...")
                        elif type(block).__name__ == "ToolUseBlock":
                            logger.debug(f"Using: {block.name}")
            
            # Check both possible locations for generated files
            app_spec_path = abs_output_dir / "app_spec.txt"
            feature_list_path = abs_output_dir / feature_file_name
            
            # Also check if files were created in project directory
            project_output = project_path / "output"
            if not app_spec_path.exists() and (project_output / "app_spec.txt").exists():
                logger.info("Files created in project directory, moving to output directory")
                import shutil
                if (project_output / "app_spec.txt").exists():
                    shutil.copy(project_output / "app_spec.txt", app_spec_path)
                if (project_output / feature_file_name).exists():
                    shutil.copy(project_output / feature_file_name, feature_list_path)
            
            if app_spec_path.exists():
                try:
                    app_spec = app_spec_path.read_text()
                    metrics.spec_size_bytes = len(app_spec.encode('utf-8'))
                    logger.info(f"Generated: {app_spec_path}")
                except IOError as e:
                    logger.error(f"Failed to read app_spec.txt: {e}")
            
            if feature_list_path.exists():
                try:
                    with open(feature_list_path) as f:
                        if output_format == "yaml":
                            import yaml
                            feature_list = yaml.safe_load(f)
                        else:
                            feature_list = json.load(f)
                    metrics.feature_count = len(feature_list) if isinstance(feature_list, list) else 0
                    logger.info(f"Generated: {feature_list_path} ({metrics.feature_count} tests)")
                except (json.JSONDecodeError, IOError) as e:
                    logger.error(f"Failed to read feature list: {e}")
        
    except ConnectionError as e:
        logger.error(f"Connection error during specification generation: {e}")
        raise
    except TimeoutError as e:
        logger.error(f"Timeout during specification generation: {e}")
        raise
    except Exception as e:
        logger.error(f"Error during specification generation: {e}", exc_info=True)
        raise
    finally:
        metrics.finish()
        logger.info(f"Specification metrics: {metrics.to_dict()}")
    
    return app_spec, feature_list


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python agent_analyzer.py <project_path>")
        sys.exit(1)
    
    project_path = Path(sys.argv[1])
    output_dir = Path("./output/analysis")
    
    asyncio.run(analyze_with_agent(project_path, output_dir))
