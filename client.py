"""
Client Configuration for Claude Agent SDK
==========================================

Creates and configures ClaudeSDKClient with:
- Model selection
- System prompts
- Tools (Read, Write, Bash, etc.)
- MCP servers
- Security hooks
"""

import logging
from pathlib import Path
from typing import Optional, Dict, Any
from claude_code_sdk import (
    ClaudeSDKClient,
    ClaudeCodeOptions as ClaudeAgentOptions,
    HookMatcher
)

from config import config
from utils import setup_logging
from prompt_loader import (
    load_system_prompt,
    load_analysis_system_prompt,
    load_specification_system_prompt
)

logger = setup_logging(__name__)


async def bash_security_hook(input_data: Dict[str, Any], tool_use_id: str, context: Any) -> Dict[str, Any]:
    """
    Security hook to validate bash commands before execution.
    
    Blocks dangerous commands and patterns.
    
    Args:
        input_data: Tool input data containing command
        tool_use_id: Unique ID for this tool use
        context: Execution context
    
    Returns:
        Hook response dict (empty to allow, or with deny decision)
    """
    try:
        # Validate input structure
        if not isinstance(input_data, dict):
            logger.warning("Invalid input_data type in security hook")
            return {}
        
        tool_name = input_data.get("tool_name")
        tool_input = input_data.get("tool_input", {})
        
        # Only check Bash commands
        if tool_name != "Bash":
            return {}
        
        command = tool_input.get("command", "")
        
        if not command:
            return {}
        
        # Check for dangerous patterns from config
        for pattern in config.security.DANGEROUS_PATTERNS:
            if pattern in command:
                logger.warning(
                    f"Blocked dangerous command: {command[:100]}... "
                    f"(matched pattern: {pattern})"
                )
                return {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            f"Dangerous command pattern detected: {pattern}. "
                            f"This command could cause system damage."
                        ),
                    }
                }
        
        # Log allowed command for audit
        logger.debug(f"Allowing bash command: {command[:100]}...")
        return {}
        
    except Exception as e:
        logger.error(f"Security hook error: {e}", exc_info=True)
        
        # Fail closed in production, fail open in development
        if config.security.FAIL_OPEN_ON_ERROR:
            logger.warning("Security hook failed, allowing command (fail-open mode)")
            return {}
        else:
            logger.error("Security hook failed, denying command (fail-closed mode)")
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": "Security hook error - denying for safety",
                }
            }


def create_client(
    project_dir: Path,
    model: Optional[str] = None,
    system_prompt: Optional[str] = None,
    max_turns: int = 1000,
    yolo_mode: bool = False
) -> ClaudeSDKClient:
    """
    Create a configured ClaudeSDKClient for reverse engineering.
    
    Uses system-installed Claude Code CLI (no API key needed).
    
    Args:
        project_dir: Working directory for the agent
        model: Claude model to use (defaults to env ANTHROPIC_MODEL)
        system_prompt: Custom system prompt
        max_turns: Maximum conversation turns
        yolo_mode: If True, auto-accept all file edits
    
    Returns:
        Configured ClaudeSDKClient instance
    """
    # Get model from config or parameter
    if model is None:
        model = config.model.DEFAULT_MODEL
    
    logger.debug(f"Creating client with model: {model}")
    
    # Load system prompt from file
    if system_prompt is None:
        system_prompt = load_system_prompt()
    
    # Configure allowed tools from config
    allowed_tools = config.tools.ALLOWED_TOOLS.copy()
    
    # Permission mode - use bypassPermissions to avoid prompts
    permission_mode = (
        config.tools.PERMISSION_MODE_YOLO if yolo_mode 
        else config.tools.PERMISSION_MODE_SAFE
    )
    
    logger.info(f"Client permission mode: {permission_mode}")
    
    # Create options - SDK will use system Claude Code CLI automatically
    options = ClaudeAgentOptions(
        model=model,
        system_prompt=system_prompt,
        cwd=str(project_dir),
        max_turns=max_turns,
        allowed_tools=allowed_tools,
        permission_mode=permission_mode,
        
        # Security hooks - enabled with improved error handling
        hooks={
            "PreToolUse": [
                HookMatcher(matcher="Bash", hooks=[bash_security_hook]),
            ],
        },
        
        # MCP servers can be added here
        mcp_servers={},
    )
    
    # ClaudeSDKClient will automatically use system Claude Code CLI
    # No API key needed - it uses your authenticated Claude Code installation
    logger.info(f"Created ClaudeSDKClient for {project_dir}")
    return ClaudeSDKClient(options=options)


def create_analysis_client(
    project_dir: Path,
    output_dir: Path,
    model: Optional[str] = None
) -> ClaudeSDKClient:
    """
    Create a client specifically configured for code analysis.
    
    Args:
        project_dir: Project to analyze
        output_dir: Where to save analysis results
        model: Claude model to use
    
    Returns:
        Configured ClaudeSDKClient
    """
    system_prompt = load_analysis_system_prompt(project_dir, output_dir)
    
    return create_client(
        project_dir=project_dir,
        model=model,
        system_prompt=system_prompt,
        max_turns=config.model.MAX_TURNS_ANALYSIS,
        yolo_mode=True  # Auto-accept writes for analysis output
    )


def create_specification_client(
    project_dir: Path,
    analysis_data: Dict[str, Any],
    model: Optional[str] = None
) -> ClaudeSDKClient:
    """
    Create a client configured for generating specifications.
    
    Args:
        project_dir: Project directory
        analysis_data: Results from code analysis
        model: Claude model to use
    
    Returns:
        Configured ClaudeSDKClient
    """
    # Summarize analysis for context
    tech_stack = analysis_data.get('tech_stack', {})
    routes_count = len(analysis_data.get('routes', []))
    components_count = len(analysis_data.get('components', []))
    
    tech_stack_str = ', '.join(tech_stack.values()) if tech_stack else 'Unknown'
    
    system_prompt = load_specification_system_prompt(
        project_name=project_dir.name,
        tech_stack=tech_stack_str,
        routes_count=routes_count,
        components_count=components_count
    )
    
    return create_client(
        project_dir=project_dir,
        model=model,
        system_prompt=system_prompt,
        max_turns=config.model.MAX_TURNS_SPECIFICATION,
        yolo_mode=True
    )
