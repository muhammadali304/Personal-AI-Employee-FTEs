"""
Approval Manager for AI Employee - Silver Tier

Manages the Human-in-the-Loop (HITL) approval workflow.
Monitors /Pending_Approval/ and /Approved/ folders for action requests.

Usage:
    python approval_manager.py [vault_path]
    
Example:
    python approval_manager.py "C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault"
"""

import os
import sys
import time
import logging
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('ApprovalManager')


class ApprovalManager:
    """Manages approval workflow for sensitive actions."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.pending_path = self.vault_path / 'Pending_Approval'
        self.approved_path = self.vault_path / 'Approved'
        self.rejected_path = self.vault_path / 'Rejected'
        self.done_path = self.vault_path / 'Done'
        self.logs_path = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure directories exist
        for folder in [self.pending_path, self.approved_path, self.rejected_path, 
                       self.done_path, self.logs_path]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Approval expiry time (24 hours)
        self.expiry_hours = int(os.environ.get('APPROVAL_EXPIRY_HOURS', '24'))
        
        logger.info(f"ApprovalManager initialized for vault: {vault_path}")
    
    def get_pending_approvals(self) -> List[Path]:
        """Get list of pending approval requests."""
        if not self.pending_path.exists():
            return []
        
        return list(self.pending_path.glob('*.md'))
    
    def get_approved_actions(self) -> List[Path]:
        """Get list of approved actions ready for execution."""
        if not self.approved_path.exists():
            return []
        
        return list(self.approved_path.glob('*.md'))
    
    def check_expired_approvals(self) -> List[Path]:
        """Check for expired approval requests."""
        expired = []
        now = datetime.now()
        
        for approval_file in self.pending_path.glob('*.md'):
            try:
                content = approval_file.read_text(encoding='utf-8')
                
                # Extract created timestamp from frontmatter
                lines = content.split('\n')
                created_time = None
                
                for line in lines:
                    if line.startswith('created:'):
                        created_str = line.split(':', 1)[1].strip()
                        created_time = datetime.fromisoformat(created_str)
                        break
                
                if created_time:
                    age = now - created_time
                    if age > timedelta(hours=self.expiry_hours):
                        expired.append(approval_file)
                        logger.warning(f"Approval expired: {approval_file.name} ({age})")
                        
            except Exception as e:
                logger.error(f"Error checking expiry for {approval_file.name}: {e}")
        
        return expired
    
    def expire_approvals(self, expired_files: List[Path]):
        """Move expired approvals to rejected with reason."""
        for approval_file in expired_files:
            try:
                # Add expiry note
                content = approval_file.read_text(encoding='utf-8')
                expiry_note = f"""

## Expired
This approval request expired after {self.expiry_hours} hours.
- Expired at: {datetime.now().isoformat()}
- Please resubmit if still needed.
"""
                content += expiry_note
                approval_file.write_text(content, encoding='utf-8')
                
                # Move to rejected
                rejected_path = self.rejected_path / f"EXPIRED_{approval_file.name}"
                approval_file.rename(rejected_path)
                
                logger.info(f"Moved expired approval to rejected: {approval_file.name}")
                
            except Exception as e:
                logger.error(f"Error expiring approval {approval_file.name}: {e}")
    
    def execute_approved_action(self, approval_file: Path) -> Dict:
        """
        Execute an approved action.
        
        This method determines the action type and executes it.
        In Silver Tier, this logs the action and moves file to Done.
        """
        try:
            # Read approval file
            content = approval_file.read_text(encoding='utf-8')
            
            # Extract action type from frontmatter
            lines = content.split('\n')
            action_type = 'unknown'
            action_details = {}
            
            in_frontmatter = False
            for line in lines:
                if line == '---':
                    in_frontmatter = not in_frontmatter
                    continue
                if in_frontmatter and ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                    action_details[key] = value
                    
                    if key == 'action':
                        action_type = value
            
            # Log the execution
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': f'{action_type}_executed',
                'file': approval_file.name,
                'details': action_details,
                'result': 'success'
            }
            
            log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
            
            # Move to Done
            done_path = self.done_path / approval_file.name
            approval_file.rename(done_path)
            
            logger.info(f"Executed approved action: {action_type} ({approval_file.name})")
            
            return {
                'status': 'success',
                'action_type': action_type,
                'file': approval_file.name
            }
            
        except Exception as e:
            logger.error(f"Error executing approved action: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def update_dashboard(self):
        """Update Dashboard.md with approval status."""
        if not self.dashboard.exists():
            return
        
        try:
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Count pending approvals
            pending_count = len(self.get_pending_approvals())
            approved_count = len(self.get_approved_actions())
            
            # Update pending approvals count
            if '| Pending Approvals |' in content:
                content = content.replace(
                    '| Pending Approvals | 0 |',
                    f'| Pending Approvals | {pending_count} |'
                )
            
            # Update timestamp
            content = content.replace(
                f'last_updated: {content.split("last_updated:")[1].split("Z")[0]}Z',
                f'last_updated: {datetime.now().isoformat()}Z'
            )
            
            self.dashboard.write_text(content, encoding='utf-8')
            
        except Exception as e:
            logger.error(f"Error updating dashboard: {e}")
    
    def run(self, check_interval: int = 30):
        """Run the approval manager continuously."""
        logger.info(f"Starting Approval Manager (checking every {check_interval} seconds)")
        
        try:
            while True:
                # Check for expired approvals
                expired = self.check_expired_approvals()
                if expired:
                    self.expire_approvals(expired)
                
                # Execute approved actions
                approved = self.get_approved_actions()
                for approval_file in approved:
                    self.execute_approved_action(approval_file)
                
                # Update dashboard
                self.update_dashboard()
                
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("Approval Manager stopped by user")
    
    def run_once(self):
        """Process approvals once and exit."""
        # Check for expired approvals
        expired = self.check_expired_approvals()
        if expired:
            self.expire_approvals(expired)
        
        # Execute approved actions
        approved = self.get_approved_actions()
        results = []
        for approval_file in approved:
            result = self.execute_approved_action(approval_file)
            results.append(result)
        
        # Update dashboard
        self.update_dashboard()
        
        logger.info(f"Processed {len(approved)} approved action(s)")
        return results


def main():
    """Main entry point."""
    vault_path = os.environ.get('VAULT_PATH', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault')
    
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    
    if not Path(vault_path).exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    manager = ApprovalManager(vault_path)
    
    if '--once' in sys.argv:
        manager.run_once()
    else:
        manager.run()


if __name__ == '__main__':
    main()
