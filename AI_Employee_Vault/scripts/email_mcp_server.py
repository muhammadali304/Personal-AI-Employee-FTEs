"""
Email MCP Server for AI Employee - Silver Tier

Provides email sending capabilities via Gmail API.
This server exposes email sending functionality that the orchestrator can call.

Usage:
    python email_mcp_server.py [vault_path]
    
Example:
    python email_mcp_server.py "C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault"
"""

import os
import sys
import json
import logging
import time
import base64
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, List, Optional
from datetime import datetime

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
logger = logging.getLogger('MCPEmailServer')

# If modifying SCOPES, delete the file token.json
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']


class MCPEmailServer:
    """MCP server for email operations via Gmail API."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.logs_path = self.vault_path / 'Logs'
        self.approved_path = self.vault_path / 'Approved'
        self.pending_path = self.vault_path / 'Pending_Approval'
        
        # credentials.json should be in the project root
        project_root = Path(__file__).parent.parent
        self.credentials_path = project_root / 'credentials.json'
        self.token_path = self.vault_path / '.gmail_token.json'
        
        # Ensure directories exist
        self.logs_path.mkdir(parents=True, exist_ok=True)
        self.approved_path.mkdir(parents=True, exist_ok=True)
        self.pending_path.mkdir(parents=True, exist_ok=True)
        
        # Dry run mode
        self.dry_run = os.environ.get('DRY_RUN', 'false').lower() == 'true'
        
        # Authenticate
        self.service = self._authenticate()
        
        logger.info(f"MCP Email Server initialized for vault: {vault_path}")
        logger.info(f"Dry Run Mode: {'ON' if self.dry_run else 'OFF'}")
    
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
                    raise FileNotFoundError(f"Credentials file not found: {self.credentials_path}")
                
                logger.info("Starting OAuth authentication flow...")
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
        return build('gmail', 'v1', credentials=creds)
    
    def send_email(self, to: str, subject: str, body: str, 
                   html: bool = False, attachment: Optional[str] = None) -> Dict:
        """
        Send an email via Gmail API.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (text or HTML)
            html: Whether body is HTML
            attachment: Path to attachment file
        
        Returns:
            Dict with status and message
        """
        try:
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            
            # Add body
            if html:
                msg = MIMEText(body, 'html')
            else:
                msg = MIMEText(body, 'plain')
            message.attach(msg)
            
            # Add attachment if provided
            if attachment and Path(attachment).exists():
                with open(attachment, 'rb') as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename="{Path(attachment).name}"'
                    )
                    message.attach(part)
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            if self.dry_run:
                # Log intended action
                logger.info(f"[DRY RUN] Would send email to {to}")
                logger.info(f"[DRY RUN] Subject: {subject}")
                
                self._log_action('email_send_dry_run', {
                    'to': to,
                    'subject': subject,
                    'attachment': attachment
                })
                
                return {
                    'status': 'dry_run',
                    'message': f'Email would be sent to {to} (DRY_RUN mode)',
                    'to': to,
                    'subject': subject
                }
            
            # Actually send
            sent_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            logger.info(f"Email sent to {to}: {subject} (ID: {sent_message['id']})")
            
            # Log success
            self._log_action('email_send', {
                'to': to,
                'subject': subject,
                'message_id': sent_message['id'],
                'result': 'success'
            })
            
            return {
                'status': 'success',
                'message': f'Email sent to {to}',
                'to': to,
                'subject': subject,
                'message_id': sent_message['id']
            }
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            
            self._log_action('email_send', {
                'to': to,
                'subject': subject,
                'result': 'error',
                'error': str(e)
            })
            
            return {
                'status': 'error',
                'message': f'Failed to send email: {str(e)}'
            }
    
    def create_approval_request(self, to: str, subject: str, body: str,
                                attachment: Optional[str] = None) -> Path:
        """
        Create an approval request file for sending an email.
        
        This implements the Human-in-the-Loop pattern.
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_id = f"EMAIL_APPROVAL_{timestamp}"
        
        content = f"""---
type: email_approval_request
created: {datetime.now().isoformat()}
status: pending
action: send_email
to: {to}
subject: {subject}
attachment: {attachment if attachment else 'none'}
---

# Email Approval Request

## Action Details
- **Action:** Send Email
- **To:** {to}
- **Subject:** {subject}
- **Attachment:** {attachment if attachment else 'None'}

## Email Body

{body}

---

## To Approve
Move this file to `/Approved/` folder.

## To Reject
Move this file to `/Rejected/` folder.

---
*Created by MCP Email Server v0.1 (Silver Tier)*
"""
        
        filepath = self.pending_path / f"{file_id}.md"
        filepath.write_text(content, encoding='utf-8')
        
        logger.info(f"Created approval request: {filepath.name}")
        return filepath
    
    def _log_action(self, action_type: str, details: Dict):
        """Log an email action."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            **details
        }
        
        log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def process_approved_emails(self) -> List[Dict]:
        """
        Check for approved email requests and send them.
        
        This should be called by the orchestrator periodically.
        """
        results = []
        
        for approval_file in self.approved_path.glob('*APPROVAL*.md'):
            try:
                # Read approval file
                content = approval_file.read_text(encoding='utf-8')
                
                # Extract details from frontmatter
                lines = content.split('\n')
                details = {}
                in_frontmatter = False
                
                for line in lines:
                    if line == '---':
                        in_frontmatter = not in_frontmatter
                        continue
                    if in_frontmatter and ':' in line:
                        key, value = line.split(':', 1)
                        details[key.strip()] = value.strip()
                
                # Send email
                result = self.send_email(
                    to=details.get('to', ''),
                    subject=details.get('subject', ''),
                    body='Email approved and sent by AI Employee.',
                    attachment=details.get('attachment') if details.get('attachment') != 'none' else None
                )
                
                results.append(result)
                
                # Move to Done (handle existing files safely)
                done_path = self.vault_path / 'Done' / approval_file.name
                if done_path.exists():
                    done_path.unlink()  # Delete existing file first
                approval_file.rename(done_path)
                
            except Exception as e:
                logger.error(f"Error processing approved email: {e}")
                results.append({'status': 'error', 'message': str(e)})
        
        return results


def main():
    """Main entry point - runs as MCP server."""
    vault_path = os.environ.get('VAULT_PATH', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault')
    
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    
    if not Path(vault_path).exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    server = MCPEmailServer(vault_path)
    
    logger.info("MCP Email Server running...")
    logger.info("Press Ctrl+C to stop")
    
    try:
        while True:
            # Process approved emails
            results = server.process_approved_emails()
            
            if results:
                for result in results:
                    logger.info(f"Processed: {result}")
            
            time.sleep(10)  # Check every 10 seconds
            
    except KeyboardInterrupt:
        logger.info("MCP Email Server stopped by user")


if __name__ == '__main__':
    main()
