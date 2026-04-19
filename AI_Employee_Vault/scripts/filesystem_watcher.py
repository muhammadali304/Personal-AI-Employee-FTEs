"""
File System Watcher for AI Employee - Bronze Tier

Monitors a drop folder for new files and creates action items in the Obsidian vault.
This is the simpler alternative to Gmail Watcher for getting started.

Usage:
    python filesystem_watcher.py [vault_path] [drop_folder]
    
Example:
    python filesystem_watcher.py "C:/Vault" "C:/Drop"
"""

import os
import sys
import time
import logging
import hashlib
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('FileSystemWatcher')


class DropFolderHandler(FileSystemEventHandler):
    """Handles file creation events in the drop folder."""
    
    def __init__(self, vault_path: str, processed_file: str = 'processed_files.txt'):
        super().__init__()
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logs_path = self.vault_path / 'Logs'
        self.processed_file = Path(processed_file)
        self.processed_hashes = set()
        
        # Load previously processed files
        self._load_processed()
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized DropFolderHandler for vault: {vault_path}")
    
    def _load_processed(self):
        """Load hashes of previously processed files."""
        if self.processed_file.exists():
            with open(self.processed_file, 'r') as f:
                self.processed_hashes = set(line.strip() for line in f)
    
    def _save_processed(self, file_hash: str):
        """Save a file hash to the processed list."""
        self.processed_hashes.add(file_hash)
        with open(self.processed_file, 'a') as f:
            f.write(f"{file_hash}\n")
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of a file."""
        hash_md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _create_action_file(self, source_path: Path) -> Path:
        """Create an action file in Needs_Action folder."""
        # Generate unique ID
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_id = f"FILE_{source_path.stem}_{timestamp}"
        
        # Get file info
        stat = source_path.stat()
        file_size = stat.st_size
        file_type = source_path.suffix.lower()
        
        # Create action file content
        content = f"""---
type: file_drop
source: {source_path.name}
original_path: {source_path}
size: {file_size}
file_type: {file_type}
received: {datetime.now().isoformat()}
priority: normal
status: pending
---

# File Drop for Processing

## Source Information
- **Original File:** `{source_path.name}`
- **Size:** {file_size:,} bytes
- **Type:** {file_type}
- **Received:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Suggested Actions
- [ ] Review file contents
- [ ] Categorize file
- [ ] Take appropriate action
- [ ] Move to /Done when complete

## Notes
*Add your notes here*

---
*Created by FileSystemWatcher v0.1 (Bronze Tier)*
"""
        
        # Write action file
        action_path = self.needs_action / f"{file_id}.md"
        action_path.write_text(content, encoding='utf-8')
        
        # Log the action
        self._log_action(source_path, action_path)
        
        logger.info(f"Created action file: {action_path.name}")
        return action_path
    
    def _log_action(self, source: Path, action: Path):
        """Log the file drop action."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': 'file_drop',
            'source': str(source),
            'action_file': str(action),
            'result': 'success'
        }
        
        log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a') as f:
            import json
            f.write(json.dumps(log_entry) + '\n')
    
    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return
        
        source_path = Path(event.src_path)
        
        # Skip hidden files and temp files
        if source_path.name.startswith('.') or source_path.suffix in ['.tmp', '.part', '.crdownload']:
            return
        
        # Wait for file to be fully written
        time.sleep(0.5)
        
        # Check if already processed
        try:
            file_hash = self._get_file_hash(source_path)
            if file_hash in self.processed_hashes:
                logger.debug(f"File already processed: {source_path.name}")
                return
            
            # Create action file
            self._create_action_file(source_path)
            
            # Mark as processed
            self._save_processed(file_hash)
            
        except Exception as e:
            logger.error(f"Error processing file {source_path}: {e}")
    
    def run_monitor(self, drop_folder: str, interval: int = 5):
        """Run the file system monitor."""
        drop_path = Path(drop_folder)
        drop_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Starting file system monitor on: {drop_path}")
        logger.info(f"Watching for new files every {interval} seconds")
        
        observer = Observer()
        observer.schedule(self, str(drop_path), recursive=False)
        observer.start()
        
        try:
            while True:
                time.sleep(interval)
        except KeyboardInterrupt:
            logger.info("Stopping file system watcher...")
            observer.stop()
        observer.join()
        logger.info("File system watcher stopped")


def main():
    """Main entry point."""
    # Default paths
    vault_path = os.environ.get('VAULT_PATH', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault')
    drop_folder = os.environ.get('DROP_FOLDER', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault/Inbox')
    
    # Allow command line overrides
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    if len(sys.argv) > 2:
        drop_folder = sys.argv[2]
    
    # Check if vault exists
    if not Path(vault_path).exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    # Create handler and run
    handler = DropFolderHandler(vault_path)
    handler.run_monitor(drop_folder)


if __name__ == '__main__':
    main()
