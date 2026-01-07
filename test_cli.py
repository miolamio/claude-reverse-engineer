#!/usr/bin/env python
"""
Quick test to verify Claude Code SDK uses system CLI
"""
import asyncio
import os
from claude_code_sdk import ClaudeSDKClient, ClaudeCodeOptions

# Remove any API key from environment
if 'ANTHROPIC_API_KEY' in os.environ:
    del os.environ['ANTHROPIC_API_KEY']
    print("✓ Removed ANTHROPIC_API_KEY from environment")
else:
    print("✓ No ANTHROPIC_API_KEY in environment")

async def test_cli():
    print("\n🧪 Testing Claude Code SDK with system CLI...\n")
    
    options = ClaudeCodeOptions(
        model="claude-sonnet-4-20250514",
        system_prompt="You are a helpful assistant.",
        cwd=".",
        max_turns=1,
        allowed_tools=["Read"],
        permission_mode='acceptEdits'
    )
    
    try:
        async with ClaudeSDKClient(options=options) as client:
            await client.query("Say hello and tell me what directory you're in")
            
            async for msg in client.receive_response():
                msg_type = type(msg).__name__
                print(f"📨 {msg_type}")
                
                if hasattr(msg, 'content'):
                    for block in msg.content:
                        block_type = type(block).__name__
                        if block_type == "TextBlock":
                            print(f"   💬 {block.text[:100]}...")
        
        print("\n✅ Test successful! SDK is using system Claude Code CLI")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        print("\nMake sure:")
        print("  1. Claude Code CLI is installed: claude --version")
        print("  2. You're authenticated in Claude Code")

if __name__ == '__main__':
    asyncio.run(test_cli())
