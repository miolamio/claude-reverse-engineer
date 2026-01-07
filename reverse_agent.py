"""
Reverse Engineering Agent - SDK Version
========================================

Uses Claude Agent SDK for intelligent code analysis and specification generation.
"""

import asyncio
import argparse
import sys
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from agent_analyzer import analyze_with_agent, generate_spec_with_agent
from app_explorer import explore_application, start_dev_server


class ReverseEngineeringAgentSDK:
    """Main orchestrator using Claude Agent SDK."""
    
    def __init__(
        self,
        project_path: Path,
        output_dir: Path,
        base_url: Optional[str] = None,
        skip_exploration: bool = False,
        model: Optional[str] = None,
        output_format: str = "json"
    ):
        self.project_path = Path(project_path)
        self.output_dir = Path(output_dir)
        self.base_url = base_url
        self.skip_exploration = skip_exploration
        self.model = model or os.environ.get('ANTHROPIC_MODEL', 'claude-sonnet-4-20250514')
        
        # Create output directories
        self.analysis_dir = self.output_dir / 'analysis'
        self.analysis_dir.mkdir(parents=True, exist_ok=True)
        
        self.server_process = None
    
    async def run(self) -> None:
        """Execute the full reverse engineering pipeline with SDK."""
        print("\n" + "=" * 70)
        print("  REVERSE ENGINEERING AGENT (Claude Agent SDK)")
        print("=" * 70)
        print(f"\nProject: {self.project_path}")
        print(f"Output: {self.output_dir}")
        print(f"Model: {self.model}")
        print()
        
        # Phase 1: Agent-Based Code Analysis
        print("\n" + "=" * 70)
        print("  PHASE 1: AGENT-BASED CODE ANALYSIS")
        print("=" * 70)
        print("\nThe agent will:")
        print("  • Explore the project structure")
        print("  • Read and understand key files")
        print("  • Extract technology stack")
        print("  • Find API routes and UI components")
        print("  • Analyze database schema")
        print()
        
        code_analysis = await analyze_with_agent(
            self.project_path,
            self.analysis_dir,
            self.model
        )
        
        # Phase 2: Dynamic Application Exploration (optional)
        exploration_data = {'pages': [], 'interactions': [], 'api_calls': []}
        
        if not self.skip_exploration:
            print("\n" + "=" * 70)
            print("  PHASE 2: DYNAMIC APPLICATION EXPLORATION")
            print("=" * 70)
            
            # Try to start server if URL not provided
            if not self.base_url:
                self.server_process = start_dev_server(self.project_path)
                if self.server_process:
                    for port in [3000, 5000, 8000, 8080]:
                        self.base_url = f"http://localhost:{port}"
                        print(f"  → Will try: {self.base_url}")
                        break
            
            if self.base_url:
                try:
                    exploration_data = await explore_application(
                        self.base_url,
                        self.analysis_dir,
                        self.analysis_dir / 'exploration.json'
                    )
                except Exception as e:
                    print(f"⚠️  Exploration failed: {e}")
                    print("  Continuing with code analysis only...")
            else:
                print("⚠️  No base URL provided and could not start server")
                print("  Skipping dynamic exploration...")
        else:
            print("\n⏭️  Skipping dynamic exploration (--skip-exploration)")
        
        # Phase 3: Agent-Based Specification Generation
        print("\n" + "=" * 70)
        print("  PHASE 3: AGENT-BASED SPECIFICATION GENERATION")
        print("=" * 70)
        print("\nThe agent will:")
        print("  • Analyze the code analysis results")
        print("  • Generate comprehensive app_spec.txt")
        print("  • Create feature_list.json with comprehensive test coverage")
        print()
        
        try:
            app_spec, feature_list = await generate_spec_with_agent(
                self.project_path,
                code_analysis,
                self.output_dir,
                self.model,
                self.output_format
            )
            
            # Summary
            print("\n" + "=" * 70)
            print("  REVERSE ENGINEERING COMPLETE")
            print("=" * 70)
            print(f"\n✅ Successfully reverse engineered: {self.project_path.name}")
            print(f"\n📁 Output directory: {self.output_dir.resolve()}")
            print(f"\n📄 Generated files:")
            if app_spec:
                print(f"   - app_spec.txt ({len(app_spec)} chars)")
            if feature_list:
                print(f"   - feature_list.json ({len(feature_list)} test cases)")
            print(f"\n📊 Analysis data:")
            print(f"   - {self.analysis_dir / 'code_analysis.json'}")
            if not self.skip_exploration:
                print(f"   - {self.analysis_dir / 'exploration.json'}")
            
            print("\n" + "-" * 70)
            print("  NEXT STEPS:")
            print("-" * 70)
            print("\n1. Review the generated specification:")
            print(f"   cat {self.output_dir / 'app_spec.txt'}")
            print("\n2. Review the feature list:")
            print(f"   cat {self.output_dir / 'feature_list.json'}")
            print("\n3. Use with autonomous coding agent:")
            print(f"   cd ../autonomous-coding")
            print(f"   python autonomous_agent_demo.py --project-dir {self.output_dir}")
            print()
            
        except Exception as e:
            print(f"\n❌ Error during specification generation: {e}")
            print("   Check that Claude Code CLI is installed and configured")
            sys.exit(1)
        
        finally:
            # Cleanup
            if self.server_process:
                print("\n🛑 Stopping development server...")
                self.server_process.terminate()
                try:
                    self.server_process.wait(timeout=5)
                except:
                    self.server_process.kill()


async def main():
    """Main entry point."""
    # Load environment variables from .env file (but not ANTHROPIC_API_KEY)
    load_dotenv()
    
    # Remove ANTHROPIC_API_KEY from environment if present
    # SDK will use system Claude Code CLI instead
    if 'ANTHROPIC_API_KEY' in os.environ:
        del os.environ['ANTHROPIC_API_KEY']
    
    parser = argparse.ArgumentParser(
        description='Reverse engineer an existing application using Claude Agent SDK',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage (agent will analyze code)
  python reverse_agent_sdk.py --project-dir ./my_app --output ./reversed_spec
  
  # With running server for UI exploration
  python reverse_agent_sdk.py --project-dir ./my_app --output ./reversed_spec --base-url http://localhost:3000
  
  # Skip dynamic exploration (code analysis only)
  python reverse_agent_sdk.py --project-dir ./my_app --output ./reversed_spec --skip-exploration
  
  # Use specific Claude model
  python reverse_agent.py --project-dir ./my_app --model claude-opus-4-20250514
  
  # Generate feature_list in YAML format
  python reverse_agent.py --project-dir ./my_app --format yaml

Requirements:
  - Claude Code CLI must be installed: npm install -g @anthropic-ai/claude-code
  - ANTHROPIC_API_KEY in .env (optional if you have Anthropic subscription)
        """
    )
    
    parser.add_argument(
        '--project-dir',
        type=Path,
        required=True,
        help='Path to the project to reverse engineer'
    )
    
    parser.add_argument(
        '--output',
        type=Path,
        default=Path(os.environ.get('DEFAULT_OUTPUT_DIR', './reversed_output')),
        help='Output directory for generated specifications (default: from .env or ./reversed_output)'
    )
    
    parser.add_argument(
        '--base-url',
        type=str,
        help='Base URL of running application (e.g., http://localhost:3000)'
    )
    
    parser.add_argument(
        '--skip-exploration',
        action='store_true',
        default=os.environ.get('DEFAULT_SKIP_EXPLORATION', 'false').lower() == 'true',
        help='Skip dynamic application exploration (code analysis only)'
    )
    
    parser.add_argument(
        '--model',
        type=str,
        help='Claude model to use (default: from .env or claude-sonnet-4-20250514)'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['json', 'yaml'],
        default='json',
        help='Output format for feature_list (default: json)'
    )
    
    args = parser.parse_args()
    
    # Validate project directory
    if not args.project_dir.exists():
        print(f"❌ Error: Project directory does not exist: {args.project_dir}")
        sys.exit(1)
    
    # Run reverse engineering
    agent = ReverseEngineeringAgentSDK(
        args.project_dir,
        args.output,
        args.base_url,
        args.skip_exploration,
        args.model
    )
    
    await agent.run()


if __name__ == '__main__':
    asyncio.run(main())
