"""
Gmail Watcher for AI Employee - Silver Tier

Monitors Gmail for new unread messages and creates action files in the Obsidian vault.
Uses Gmail API with OAuth2 authentication.

Setup:
1. credentials.json must be in the project root directory
2. First run will open browser for OAuth authorization
3. Token is cached for future use

Usage:
    python gmail_watcher.py [vault_path]
    
Example:
    python gmail_watcher.py "C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault"
"""

import os
import sys
import time
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Gmail API imports
try:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print("Missing Gmail dependencies. Install with:")
    print("pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('GmailWatcher')

# If modifying SCOPES, delete the file token.json
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']


class GmailWatcher:
    """Watches Gmail for new unread messages and creates action files."""
    
    def __init__(self, vault_path: str, credentials_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs_path = self.vault_path / 'Logs'
        self.credentials_path = Path(credentials_path)
        self.token_path = self.vault_path / '.gmail_token.json'
        self.processed_ids_file = self.vault_path / '.gmail_processed_ids.json'
        self.processed_ids = set()
        self.service = None
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        
        # Load processed IDs
        self._load_processed_ids()
        
        # Authenticate
        self._authenticate()
        
        logger.info(f"GmailWatcher initialized for vault: {vault_path}")
    
    def _load_processed_ids(self):
        """Load previously processed message IDs."""
        if self.processed_ids_file.exists():
            try:
                with open(self.processed_ids_file, 'r') as f:
                    self.processed_ids = set(json.load(f))
                logger.info(f"Loaded {len(self.processed_ids)} previously processed IDs")
            except Exception as e:
                logger.warning(f"Could not load processed IDs: {e}")
                self.processed_ids = set()
    
    def _save_processed_id(self, msg_id: str):
        """Save a processed message ID."""
        self.processed_ids.add(msg_id)
        try:
            with open(self.processed_ids_file, 'w') as f:
                json.dump(list(self.processed_ids), f)
        except Exception as e:
            logger.warning(f"Could not save processed ID: {e}")
    
    def _authenticate(self):
        """Authenticate with Gmail API."""
        creds = None
        
        # Load token if it exists
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)
            except Exception as e:
                logger.warning(f"Could not load token: {e}")
                creds = None
        
        # If no valid credentials, run OAuth flow
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing expired token...")
                creds.refresh(Request())
            else:
                if not self.credentials_path.exists():
                    logger.error(f"Credentials file not found at: {self.credentials_path}")
                    logger.info("Place credentials.json in the project root directory")
                    raise FileNotFoundError(f"Credentials file not found: {self.credentials_path}")
                
                logger.info("Starting OAuth authentication flow...")
                logger.info("Browser will open for authorization...")
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES)
                creds = flow.run_local_server(port=8080)
            
            # Save token
            try:
                with open(self.token_path, 'w') as f:
                    f.write(creds.to_json())
                logger.info("Token saved successfully")
            except Exception as e:
                logger.warning(f"Could not save token: {e}")
        
        # Build service
        self.service = build('gmail', 'v1', credentials=creds)
        logger.info("Gmail API authenticated successfully")
    
    def _get_unread_messages(self, max_results: int = 10) -> List[Dict]:
        """Get list of unread messages."""
        try:
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            return [{'id': m['id'], 'threadId': m.get('threadId', '')} for m in messages]
            
        except HttpError as error:
            logger.error(f"Gmail API error: {error}")
            return []
    
    def _get_message_details(self, msg_id: str) -> Optional[Dict]:
        """Get details of a specific message."""
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='metadata',
                metadataHeaders=['From', 'To', 'Subject', 'Date']
            ).execute()
            
            headers = {h['name']: h['value'] for h in message['payload']['headers']}
            
            return {
                'id': msg_id,
                'from': headers.get('From', 'Unknown'),
                'subject': headers.get('Subject', 'No Subject'),
                'date': headers.get('Date', 'Unknown'),
                'snippet': message.get('snippet', '')
            }
            
        except HttpError as error:
            logger.error(f"Error getting message {msg_id}: {error}")
            return None
    
    def _create_action_file(self, msg_details: Dict) -> Path:
        """Create an action file in Needs_Action folder."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_id = f"GMAIL_{msg_details['id']}_{timestamp}"
        
        # Determine priority based on keywords
        subject_lower = msg_details['subject'].lower()
        priority = 'normal'
        urgent_keywords = ['urgent', 'asap', 'emergency', 'important', 'invoice', 'payment']
        if any(kw in subject_lower for kw in urgent_keywords):
            priority = 'high'
        
        content = f"""---
type: email
from: {msg_details['from']}
subject: {msg_details['subject']}
date: {msg_details['date']}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
gmail_id: {msg_details['id']}
---

# Email Received

## Sender Information
- **From:** {msg_details['from']}
- **Subject:** {msg_details['subject']}
- **Date:** {msg_details['date']}

## Preview
{msg_details['snippet']}

## Suggested Actions
- [ ] Read full email content
- [ ] Determine if reply is needed
- [ ] Check Company Handbook for response rules
- [ ] Draft reply if required (needs approval for new contacts)
- [ ] Move to /Done when complete

## Notes
*Add your notes here*

---
*Created by GmailWatcher v0.1 (Silver Tier)*
"""
        
        filepath = self.needs_action / f"{file_id}.md"
        filepath.write_text(content, encoding='utf-8')
        
        # Log the action
        self._log_action(msg_details, filepath)
        
        logger.info(f"Created action file for email: {msg_details['subject'][:50]}...")
        return filepath
    
    def _log_action(self, msg_details: Dict, filepath: Path):
        """Log the email detection."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': 'gmail_check',
            'from': msg_details['from'],
            'subject': msg_details['subject'],
            'action_file': str(filepath),
            'result': 'success'
        }
        
        log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def check_for_new_emails(self) -> int:
        """Check for new unread emails and create action files."""
        try:
            messages = self._get_unread_messages(max_results=10)
            new_count = 0
            
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    msg_details = self._get_message_details(msg['id'])
                    if msg_details:
                        self._create_action_file(msg_details)
                        self._save_processed_id(msg['id'])
                        new_count += 1
            
            if new_count > 0:
                logger.info(f"Found {new_count} new unread email(s)")
            
            return new_count
            
        except Exception as e:
            logger.error(f"Error checking emails: {e}")
            return 0
    
    def run(self, check_interval: int = 120):
        """Run the Gmail watcher continuously."""
        logger.info(f"Starting Gmail watcher (checking every {check_interval} seconds)")
        
        try:
            while True:
                try:
                    self.check_for_new_emails()
                except Exception as e:
                    logger.error(f"Error in watcher loop: {e}")
                    # Try to re-authenticate
                    try:
                        self._authenticate()
                    except:
                        pass
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("Gmail watcher stopped by user")


def main():
    """Main entry point."""
    # Default paths
    vault_path = os.environ.get('VAULT_PATH', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault')
    
    # credentials.json should be in the project root (two levels up from scripts)
    project_root = Path(__file__).parent.parent.parent
    credentials_path = project_root / 'credentials.json'
    
    # Allow command line overrides
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    if len(sys.argv) > 2:
        credentials_path = Path(sys.argv[2])
    
    # Check if vault exists
    if not Path(vault_path).exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    # Check if credentials exist
    if not credentials_path.exists():
        logger.error(f"Credentials file not found: {credentials_path}")
        logger.info("Place credentials.json in the project root directory")
        sys.exit(1)
    
    # Create and run watcher
    watcher = GmailWatcher(vault_path, str(credentials_path))
    watcher.run()


if __name__ == '__main__':
    main()
