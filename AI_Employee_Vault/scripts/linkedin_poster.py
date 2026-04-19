"""
LinkedIn Poster for AI Employee - Silver Tier

Posts updates to LinkedIn via Playwright browser automation.
Requires human approval before posting.

Usage:
    python linkedin_poster.py [vault_path] [session_path]
"""

import os
import sys
import time
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# Playwright imports
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Missing Playwright. Install with:")
    print("pip install playwright && playwright install")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('LinkedInPoster')


class LinkedInPoster:
    """Posts to LinkedIn via browser automation with approval workflow."""
    
    def __init__(self, vault_path: str, session_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs_path = self.vault_path / 'Logs'
        self.approved_path = self.vault_path / 'Approved'
        self.pending_path = self.vault_path / 'Pending_Approval'
        self.done_path = self.vault_path / 'Done'
        self.session_path = Path(session_path)
        
        # Ensure directories exist
        for folder in [self.needs_action, self.logs_path, self.approved_path, 
                       self.pending_path, self.done_path]:
            folder.mkdir(parents=True, exist_ok=True)
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"LinkedInPoster initialized for vault: {vault_path}")
        logger.info(f"Session path: {self.session_path}")
    
    def post_to_linkedin(self, content: str) -> Dict:
        """Post content to LinkedIn via browser automation."""
        browser = None
        try:
            with sync_playwright() as p:
                # Launch browser with maximum stability flags
                logger.info(f"Launching browser with session: {self.session_path}")
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,
                    viewport={'width': 1280, 'height': 720},
                    args=[
                        '--disable-infobars', '--no-sandbox', '--disable-extensions',
                        '--disable-gpu', '--disable-dev-shm-usage', '--disable-software-rasterizer',
                        '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows',
                        '--disable-renderer-backgrounding', '--disable-features=TranslateUI',
                        '--disable-component-update', '--no-first-run', '--no-default-browser-check',
                        '--password-store=basic', '--use-mock-keychain',
                    ],
                    ignore_default_args=['--enable-automation'],
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn
                logger.info("Navigating to LinkedIn...")
                page.goto('https://www.linkedin.com', timeout=60000, wait_until='domcontentloaded')
                
                # Wait for the feed to load
                logger.info("Waiting for LinkedIn feed to load...")
                try:
                    # Wait for the main feed area to be visible
                    page.wait_for_selector('div[id="main"]', timeout=30000)
                    logger.info("Feed loaded successfully!")
                except PlaywrightTimeout:
                    logger.warning("Feed didn't load as expected, but continuing...")
                
                # Click "Start a post" button - matches the current LinkedIn UI exactly
                logger.info("Looking for 'Start a post' button...")
                try:
                    # Method 1: Click the button by its visible text (most reliable)
                    page.click('text="Start a post"', timeout=15000)
                    logger.info("Clicked 'Start a post' button")
                except PlaywrightTimeout:
                    try:
                        # Method 2: Try aria-label as fallback
                        page.click('[aria-label="Start a post"]', timeout=5000)
                        logger.info("Clicked 'Start a post' via aria-label")
                    except PlaywrightTimeout:
                        logger.error("Could not find 'Start a post' button")
                        browser.close()
                        return {'status': 'error', 'message': 'Could not find Start a post button'}
                
                # Wait for the post dialog to appear
                logger.info("Waiting for post dialog to open...")
                try:
                    # LinkedIn uses a dialog/modal for creating posts
                    page.wait_for_selector('div[role="dialog"]', timeout=10000)
                    time.sleep(1)  # Wait for animation to complete
                    logger.info("Post dialog opened")
                except PlaywrightTimeout:
                    logger.warning("Post dialog didn't appear, but trying to continue...")
                
                # Click the text input area and type content
                logger.info("Focusing input field...")
                try:
                    # Click the input field inside the dialog
                    # LinkedIn uses a contenteditable div for the post input
                    page.click('div[role="dialog"] div[contenteditable="true"]', timeout=10000)
                except PlaywrightTimeout:
                    try:
                        # Fallback: click by placeholder text
                        page.click('[data-placeholder="Share a post"]', timeout=5000)
                    except PlaywrightTimeout:
                        # Last fallback: click any contenteditable in the dialog
                        page.click('div[role="dialog"] [contenteditable="true"]', timeout=5000)
                
                time.sleep(0.5)  # Small delay before typing
                
                # Type the content
                logger.info("Typing post content...")
                page.keyboard.type(content, delay=50)
                time.sleep(2)  # Wait for typing to complete
                
                # Click the "Post" button
                logger.info("Clicking 'Post' button...")
                try:
                    # Click the Post button in the dialog
                    page.click('text="Post"', timeout=10000)
                except PlaywrightTimeout:
                    try:
                        # Try button with role
                        page.click('button:has-text("Post")', timeout=5000)
                    except PlaywrightTimeout:
                        logger.error("Could not find 'Post' button")
                        browser.close()
                        return {'status': 'error', 'message': 'Could not find Post button'}
                
                time.sleep(3)  # Wait for post to be submitted
                
                # Verify success
                try:
                    # Look for "View post" or "Post" success indicator
                    page.wait_for_selector('text="View post"', timeout=10000)
                    logger.info("🎉 Post published successfully!")
                    result = {'status': 'success', 'message': 'Post published'}
                except PlaywrightTimeout:
                    # Check if we're back on the feed (indicates success)
                    if 'feed' in page.url:
                        logger.info("✅ Post appears to have been published (back on feed)")
                        result = {'status': 'success', 'message': 'Post published (verified by URL)'}
                    else:
                        logger.warning("Could not verify post success")
                        result = {'status': 'warning', 'message': 'Post may have been published'}
                
                browser.close()
                
                # Log the action
                self._log_action('linkedin_post', {
                    'content_preview': content[:100],
                    'result': result['status']
                })
                
                return result
                
        except Exception as e:
            logger.error(f"Error posting to LinkedIn: {e}")
            if browser:
                try:
                    browser.close()
                except:
                    pass
            return {'status': 'error', 'message': str(e)}
    
    def _log_action(self, action_type: str, details: Dict):
        """Log a LinkedIn action."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            **details
        }
        
        log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def process_approved_posts(self) -> List[Dict]:
        """Check for approved post drafts and publish them."""
        results = []
        
        for post_file in self.approved_path.glob('LINKEDIN_POST_*.md'):
            # Skip if it's a directory (cleanup bad state)
            if post_file.is_dir():
                logger.warning(f"Found directory instead of file: {post_file.name}. Deleting.")
                try:
                    import shutil
                    shutil.rmtree(post_file)
                except:
                    pass
                continue
                
            try:
                # Read post file
                content = post_file.read_text(encoding='utf-8')
                
                # Extract content from markdown
                lines = content.split('\n')
                post_content = []
                in_content = False
                
                for line in lines:
                    if '## Content' in line:
                        in_content = True
                        continue
                    if in_content and line.startswith('##'):
                        break
                    if in_content and line.strip():
                        post_content.append(line)
                
                full_content = '\n'.join(post_content).strip()
                
                if full_content:
                    # Post to LinkedIn
                    result = self.post_to_linkedin(full_content)
                    results.append(result)
                    
                    if result['status'] == 'success':
                        # Move to Done
                        done_path = self.done_path / post_file.name
                        # If a folder with same name exists, delete it first
                        if done_path.is_dir():
                            import shutil
                            shutil.rmtree(done_path)
                        post_file.rename(done_path)
                        logger.info(f"Moved {post_file.name} to Done/")
                    else:
                        logger.warning(f"Post failed: {result['message']}")
                else:
                    logger.warning(f"No content found in {post_file.name}")
                    
            except Exception as e:
                logger.error(f"Error processing approved post: {e}")
                results.append({'status': 'error', 'message': str(e)})
        
        return results
    
    def run(self, check_interval: int = 30):
        """Run the LinkedIn poster continuously."""
        logger.info(f"Starting LinkedIn Poster (checking every {check_interval} seconds)")
        logger.info("Instructions:")
        logger.info("1. A browser window will open when a post is ready")
        logger.info("2. Log in to LinkedIn in that window")
        logger.info("3. Leave the window open (session will be saved)")
        logger.info("4. Drop approved posts in the 'Approved' folder")
        
        try:
            while True:
                try:
                    # Process approved posts
                    results = self.process_approved_posts()
                    
                    if results:
                        for result in results:
                            logger.info(f"Processed: {result}")
                    
                except Exception as e:
                    logger.error(f"Error in LinkedIn poster loop: {e}")
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("LinkedIn Poster stopped by user")


def main():
    """Main entry point."""
    vault_path = os.environ.get('VAULT_PATH', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault')
    session_path = os.environ.get('LINKEDIN_SESSION', 'C:/linkedin_session')
    
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    if len(sys.argv) > 2:
        session_path = sys.argv[2]
    
    if not Path(vault_path).exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    poster = LinkedInPoster(vault_path, session_path)
    
    logger.info("LinkedIn Poster running...")
    logger.info("Press Ctrl+C to stop")
    
    try:
        while True:
            # Process approved posts
            results = poster.process_approved_posts()
            
            if results:
                for result in results:
                    logger.info(f"Processed: {result}")
            
            time.sleep(30)  # Check every 30 seconds
            
    except KeyboardInterrupt:
        logger.info("LinkedIn Poster stopped by user")


if __name__ == '__main__':
    main()
