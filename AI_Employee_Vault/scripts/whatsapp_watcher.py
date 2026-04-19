"""
WhatsApp Watcher for AI Employee - Silver Tier

Monitors WhatsApp Web for new messages containing specific keywords.
Uses Playwright for browser automation.

Setup Required:
1. Install Playwright: pip install playwright && playwright install
2. First login to WhatsApp Web (scan QR code)
3. Browser session is cached for future use

Usage:
    python whatsapp_watcher.py [vault_path] [session_path]
    
Example:
    python whatsapp_watcher.py "C:/Vault" "C:/whatsapp_session"
"""

import os
import sys
import time
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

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
logger = logging.getLogger('WhatsAppWatcher')


class WhatsAppWatcher:
    """Watches WhatsApp Web for new messages with keywords."""
    
    def __init__(self, vault_path: str, session_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs_path = self.vault_path / 'Logs'
        self.session_path = Path(session_path)
        self.processed_messages_file = self.vault_path / '.whatsapp_processed.json'
        self.processed_messages = set()
        
        # Keywords to watch for
        self.keywords = os.environ.get('WHATSAPP_KEYWORDS', 'urgent,asap,invoice,payment,help').split(',')
        self.keywords = [kw.strip().lower() for kw in self.keywords]
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Load processed messages
        self._load_processed()
        
        logger.info(f"WhatsAppWatcher initialized for vault: {vault_path}")
        logger.info(f"Watching for keywords: {self.keywords}")
    
    def _load_processed(self):
        """Load previously processed message IDs."""
        if self.processed_messages_file.exists():
            try:
                with open(self.processed_messages_file, 'r') as f:
                    self.processed_messages = set(json.load(f))
                logger.info(f"Loaded {len(self.processed_messages)} previously processed messages")
            except Exception as e:
                logger.warning(f"Could not load processed messages: {e}")
                self.processed_messages = set()
    
    def _save_processed(self, msg_id: str):
        """Save a processed message ID."""
        self.processed_messages.add(msg_id)
        try:
            with open(self.processed_messages_file, 'w') as f:
                json.dump(list(self.processed_messages), f)
        except Exception as e:
            logger.warning(f"Could not save processed message: {e}")
    
    def _check_for_messages(self) -> List[Dict]:
        """Check WhatsApp Web for new messages with keywords."""
        messages = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context (maintains session)
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=True,
                    viewport={'width': 1280, 'height': 720}
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to WhatsApp Web
                logger.info("Navigating to WhatsApp Web...")
                page.goto('https://web.whatsapp.com', timeout=60000)
                
                # Wait for chat list to load
                try:
                    page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                except PlaywrightTimeout:
                    logger.warning("Chat list not found. Make sure you're logged in.")
                    browser.close()
                    return messages
                
                # Find unread messages
                logger.info("Scanning for unread messages...")
                unread_chats = page.query_selector_all('[aria-label*="unread"]')
                
                for chat in unread_chats:
                    try:
                        # Get chat name
                        chat_name = chat.inner_text()
                        
                        # Check for keywords
                        chat_lower = chat_name.lower()
                        matched_keywords = [kw for kw in self.keywords if kw in chat_lower]
                        
                        if matched_keywords:
                            # Get message preview
                            preview = chat.inner_text()[:200]
                            
                            messages.append({
                                'chat': chat_name.split('\n')[0],  # First line is usually name
                                'preview': preview,
                                'keywords': matched_keywords,
                                'timestamp': datetime.now().isoformat()
                            })
                    except Exception as e:
                        logger.debug(f"Error processing chat: {e}")
                        continue
                
                browser.close()
                
        except Exception as e:
            logger.error(f"Error checking WhatsApp: {e}")
        
        return messages
    
    def _create_action_file(self, msg: Dict) -> Path:
        """Create an action file in Needs_Action folder."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_id = f"WHATSAPP_{msg['chat'].replace(' ', '_')}_{timestamp}"
        
        content = f"""---
type: whatsapp_message
from: {msg['chat']}
preview: {msg['preview']}
received: {msg['timestamp']}
priority: high
status: pending
keywords_matched: {', '.join(msg['keywords'])}
---

# WhatsApp Message Received

## Sender Information
- **From:** {msg['chat']}
- **Preview:** {msg['preview']}
- **Received:** {msg['timestamp']}

## Keywords Matched
{', '.join(msg['keywords'])}

## Suggested Actions
- [ ] Read full conversation context
- [ ] Determine if reply is needed
- [ ] Check Company Handbook for response rules
- [ ] Draft reply if required (needs approval for new contacts)
- [ ] Move to /Done when complete

## Notes
*Add your notes here*

---
*Created by WhatsAppWatcher v0.1 (Silver Tier)*
"""
        
        filepath = self.needs_action / f"{file_id}.md"
        filepath.write_text(content, encoding='utf-8')
        
        # Log the action
        self._log_action(msg, filepath)
        
        logger.info(f"Created action file for WhatsApp: {msg['chat']}")
        return filepath
    
    def _log_action(self, msg: Dict, filepath: Path):
        """Log the WhatsApp detection."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': 'whatsapp_check',
            'from': msg['chat'],
            'keywords': msg['keywords'],
            'action_file': str(filepath),
            'result': 'success'
        }
        
        log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def check_for_new_messages(self) -> int:
        """Check for new WhatsApp messages with keywords."""
        try:
            messages = self._check_for_messages()
            new_count = 0
            
            for msg in messages:
                msg_id = f"{msg['chat']}_{msg['timestamp']}"
                if msg_id not in self.processed_messages:
                    self._create_action_file(msg)
                    self._save_processed(msg_id)
                    new_count += 1
            
            if new_count > 0:
                logger.info(f"Found {new_count} new WhatsApp message(s) with keywords")
            
            return new_count
            
        except Exception as e:
            logger.error(f"Error checking WhatsApp messages: {e}")
            return 0
    
    def run(self, check_interval: int = 30):
        """Run the WhatsApp watcher continuously."""
        logger.info(f"Starting WhatsApp watcher (checking every {check_interval} seconds)")
        
        try:
            while True:
                try:
                    self.check_for_new_messages()
                except Exception as e:
                    logger.error(f"Error in watcher loop: {e}")
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("WhatsApp watcher stopped by user")


def main():
    """Main entry point."""
    # Default paths
    vault_path = os.environ.get('VAULT_PATH', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault')
    session_path = os.environ.get('WHATSAPP_SESSION', 'C:/whatsapp_session')
    
    # Allow command line overrides
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    if len(sys.argv) > 2:
        session_path = sys.argv[2]
    
    # Check if vault exists
    if not Path(vault_path).exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    # Create and run watcher
    watcher = WhatsAppWatcher(vault_path, session_path)
    watcher.run()


if __name__ == '__main__':
    main()
