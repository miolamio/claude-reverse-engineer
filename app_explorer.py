"""
App Explorer - Dynamic Application Analysis
============================================

Explores a running application using browser automation to:
- Discover all pages and routes
- Test interactive elements
- Capture screenshots
- Monitor network requests
- Extract user flows
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from urllib.parse import urljoin, urlparse
import subprocess
import time


class AppExplorer:
    """Explores a running web application dynamically."""
    
    def __init__(self, base_url: str, output_dir: Path):
        self.base_url = base_url.rstrip('/')
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.exploration_result = {
            'pages': [],
            'interactions': [],
            'api_calls': [],
            'user_flows': [],
            'screenshots': []
        }
        
        self.visited_urls: Set[str] = set()
        self.playwright_available = False
    
    async def explore(self) -> Dict[str, Any]:
        """Run full exploration of the application."""
        print("🌐 Starting dynamic application exploration...")
        
        # Check if Playwright is available
        try:
            from playwright.async_api import async_playwright
            self.playwright_available = True
        except ImportError:
            print("⚠️  Playwright not installed. Install with: pip install playwright && playwright install")
            print("    Continuing with limited exploration...")
            return self.exploration_result
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            )
            
            # Enable request interception
            page = await context.new_page()
            
            # Monitor network requests
            page.on('request', lambda request: self._on_request(request))
            page.on('response', lambda response: self._on_response(response))
            
            try:
                # Start exploration from base URL
                await self._explore_page(page, self.base_url)
                
                # Explore discovered pages
                await self._crawl_pages(page)
                
                print("✅ Dynamic exploration complete")
            except Exception as e:
                print(f"❌ Error during exploration: {e}")
            finally:
                await browser.close()
        
        return self.exploration_result
    
    async def _explore_page(self, page, url: str) -> None:
        """Explore a single page."""
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        print(f"  → Exploring: {url}")
        
        try:
            # Navigate to page
            response = await page.goto(url, wait_until='networkidle', timeout=30000)
            
            if not response or response.status >= 400:
                print(f"    ⚠️  Failed to load (status: {response.status if response else 'unknown'})")
                return
            
            # Wait for page to be ready
            await page.wait_for_load_state('domcontentloaded')
            await asyncio.sleep(1)  # Give dynamic content time to load
            
            # Take screenshot
            screenshot_path = self.output_dir / 'screenshots' / f"{len(self.exploration_result['screenshots'])}.png"
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            await page.screenshot(path=str(screenshot_path), full_page=True)
            
            # Extract page information
            page_info = await self._extract_page_info(page, url)
            page_info['screenshot'] = str(screenshot_path.relative_to(self.output_dir))
            
            self.exploration_result['pages'].append(page_info)
            self.exploration_result['screenshots'].append(str(screenshot_path.relative_to(self.output_dir)))
            
            # Find and test interactive elements
            await self._test_interactions(page, url)
            
            print(f"    ✓ Found {len(page_info['links'])} links, {len(page_info['buttons'])} buttons, {len(page_info['forms'])} forms")
            
        except Exception as e:
            print(f"    ❌ Error exploring page: {e}")
    
    async def _extract_page_info(self, page, url: str) -> Dict[str, Any]:
        """Extract information from a page."""
        info = {
            'url': url,
            'title': await page.title(),
            'links': [],
            'buttons': [],
            'forms': [],
            'inputs': [],
            'interactive_elements': []
        }
        
        # Extract links
        links = await page.query_selector_all('a[href]')
        for link in links:
            href = await link.get_attribute('href')
            text = (await link.text_content() or '').strip()
            if href:
                full_url = urljoin(url, href)
                # Only include internal links
                if urlparse(full_url).netloc == urlparse(self.base_url).netloc:
                    info['links'].append({'href': full_url, 'text': text})
        
        # Extract buttons
        buttons = await page.query_selector_all('button, input[type="submit"], input[type="button"]')
        for button in buttons:
            text = (await button.text_content() or '').strip()
            button_type = await button.get_attribute('type') or 'button'
            info['buttons'].append({'text': text, 'type': button_type})
        
        # Extract forms
        forms = await page.query_selector_all('form')
        for form in forms:
            action = await form.get_attribute('action') or ''
            method = await form.get_attribute('method') or 'get'
            inputs = await form.query_selector_all('input, textarea, select')
            
            form_inputs = []
            for inp in inputs:
                input_type = await inp.get_attribute('type') or 'text'
                input_name = await inp.get_attribute('name') or ''
                input_placeholder = await inp.get_attribute('placeholder') or ''
                form_inputs.append({
                    'type': input_type,
                    'name': input_name,
                    'placeholder': input_placeholder
                })
            
            info['forms'].append({
                'action': action,
                'method': method.upper(),
                'inputs': form_inputs
            })
        
        # Extract all inputs
        all_inputs = await page.query_selector_all('input, textarea, select')
        for inp in all_inputs:
            input_type = await inp.get_attribute('type') or 'text'
            input_name = await inp.get_attribute('name') or ''
            info['inputs'].append({'type': input_type, 'name': input_name})
        
        return info
    
    async def _test_interactions(self, page, url: str) -> None:
        """Test interactive elements on the page."""
        # Test clicking visible buttons (non-submit)
        buttons = await page.query_selector_all('button:not([type="submit"])')
        
        for i, button in enumerate(buttons[:5]):  # Limit to first 5 buttons
            try:
                is_visible = await button.is_visible()
                if not is_visible:
                    continue
                
                text = (await button.text_content() or '').strip()
                
                # Click and observe
                await button.click()
                await asyncio.sleep(0.5)  # Wait for any effects
                
                self.exploration_result['interactions'].append({
                    'type': 'button_click',
                    'page': url,
                    'element': text or f'button_{i}',
                    'success': True
                })
            except Exception as e:
                pass  # Button might not be clickable
    
    async def _crawl_pages(self, page) -> None:
        """Crawl all discovered pages."""
        # Get all unique URLs from discovered links
        urls_to_visit = set()
        for page_info in self.exploration_result['pages']:
            for link in page_info['links']:
                url = link['href']
                if url not in self.visited_urls:
                    urls_to_visit.add(url)
        
        # Visit each URL (limit to prevent infinite crawling)
        max_pages = 20
        for url in list(urls_to_visit)[:max_pages]:
            await self._explore_page(page, url)
    
    def _on_request(self, request) -> None:
        """Handle network request."""
        # Only track API calls (JSON, not static assets)
        if request.resource_type in ['xhr', 'fetch']:
            self.exploration_result['api_calls'].append({
                'method': request.method,
                'url': request.url,
                'type': 'request'
            })
    
    def _on_response(self, response) -> None:
        """Handle network response."""
        # Track API responses
        if response.request.resource_type in ['xhr', 'fetch']:
            # Already tracked in request, just note the status
            for api_call in self.exploration_result['api_calls']:
                if api_call['url'] == response.url and api_call.get('type') == 'request':
                    api_call['status'] = response.status
                    api_call['type'] = 'complete'
                    break
    
    def save_exploration(self, output_path: Path) -> None:
        """Save exploration results to JSON file."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.exploration_result, f, indent=2)
        
        print(f"\n💾 Exploration saved to: {output_path}")


async def explore_application(
    base_url: str,
    output_dir: Path,
    output_path: Optional[Path] = None
) -> Dict[str, Any]:
    """
    Explore a running application and return interaction data.
    
    Args:
        base_url: Base URL of the application
        output_dir: Directory to save screenshots and artifacts
        output_path: Optional path to save exploration results
    
    Returns:
        Dictionary with exploration results
    """
    explorer = AppExplorer(base_url, output_dir)
    results = await explorer.explore()
    
    if output_path:
        explorer.save_exploration(output_path)
    
    return results


def start_dev_server(project_path: Path) -> Optional[subprocess.Popen]:
    """
    Try to start the development server for the project.
    
    Returns:
        Process object if successful, None otherwise
    """
    print("🚀 Attempting to start development server...")
    
    project_path = Path(project_path)
    
    # Check for init.sh
    init_sh = project_path / 'init.sh'
    if init_sh.exists():
        print("  → Found init.sh, executing...")
        try:
            process = subprocess.Popen(
                ['bash', str(init_sh)],
                cwd=project_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            time.sleep(5)  # Give server time to start
            return process
        except Exception as e:
            print(f"    ❌ Failed to run init.sh: {e}")
    
    # Try npm run dev
    if (project_path / 'package.json').exists():
        print("  → Trying 'npm run dev'...")
        try:
            process = subprocess.Popen(
                ['npm', 'run', 'dev'],
                cwd=project_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            time.sleep(5)
            return process
        except Exception as e:
            print(f"    ❌ Failed: {e}")
    
    # Try python server
    for py_file in ['app.py', 'main.py', 'server.py']:
        if (project_path / py_file).exists():
            print(f"  → Trying 'python {py_file}'...")
            try:
                process = subprocess.Popen(
                    ['python', py_file],
                    cwd=project_path,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                time.sleep(3)
                return process
            except Exception as e:
                print(f"    ❌ Failed: {e}")
    
    print("  ⚠️  Could not automatically start server")
    return None


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python app_explorer.py <base_url> [output_dir]")
        sys.exit(1)
    
    url = sys.argv[1]
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('./exploration_output')
    
    asyncio.run(explore_application(url, output, output / 'exploration.json'))
