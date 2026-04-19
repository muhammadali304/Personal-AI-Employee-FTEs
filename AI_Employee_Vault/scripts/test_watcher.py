"""Test script for File System Watcher"""
import sys
import time
sys.path.insert(0, r'C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts')

from filesystem_watcher import DropFolderHandler

print("Initializing watcher...")
handler = DropFolderHandler(r'C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault')

print("Checking Inbox folder...")
inbox = r'C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\Inbox'

import os
files = os.listdir(inbox)
print(f"Files in Inbox: {files}")

# Manually trigger processing for test file
from pathlib import Path
test_file = Path(inbox) / 'test-document.txt'
if test_file.exists():
    print(f"Processing test file: {test_file}")
    handler._create_action_file(test_file)
    print("Done!")
else:
    print("Test file not found!")
