"""
Orchestrator for AI Employee - Silver Tier with Qwen Code Integration

Main orchestration script that:
1. Monitors Needs_Action folder for new tasks
2. Triggers Qwen Code to process tasks
3. Updates Dashboard.md with activity
4. Manages Gmail and LinkedIn watchers
5. Manages the overall workflow

Usage:
    python orchestrator.py [vault_path]
    
Example:
    python orchestrator.py "C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault"
"""

import os
import sys
import time
import logging
import subprocess
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('Orchestrator')


class Orchestrator:
    """Main orchestrator for the AI Employee system."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done_folder = self.vault_path / 'Done'
        self.plans_folder = self.vault_path / 'Plans'
        self.logs_path = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        self.handbook = self.vault_path / 'Company_Handbook.md'
        self.business_goals = self.vault_path / 'Business_Goals.md'
        self.pending_path = self.vault_path / 'Pending_Approval'
        
        # Ensure directories exist
        for folder in [self.needs_action, self.done_folder, self.plans_folder, self.logs_path, self.pending_path]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files
        self.processed_files = set()
        
        logger.info(f"Orchestrator initialized for vault: {vault_path}")
    
    def get_pending_tasks(self) -> List[Path]:
        """Get list of pending task files in Needs_Action."""
        if not self.needs_action.exists():
            return []
        
        pending = []
        for file in self.needs_action.glob('*.md'):
            if file.name not in self.processed_files:
                pending.append(file)
        
        return pending
    
    def process_task(self, task_file: Path) -> bool:
        """
        Process a single task file using Qwen Code.
        
        Qwen Code analyzes the task, reads Company_Handbook.md for rules,
        and creates a detailed action plan. Automatically creates approval requests
        if required.
        """
        logger.info(f"Processing task: {task_file.name}")

        try:
            # Read the task file
            content = task_file.read_text(encoding='utf-8')

            # Log the task
            self._log_task(task_file, 'started')

            # Call Qwen Code to analyze and create plan
            qwen_response = self.run_qwen_code(content, task_file.name)

            plan_path = None
            if qwen_response:
                # Create plan based on Qwen's analysis
                plan_path = self._create_plan_from_qwen(task_file, qwen_response)
            else:
                # Fallback if Qwen Code fails
                logger.warning("Qwen Code returned no response, using fallback plan")
                plan_path = self._create_plan(task_file)

            # AUTOMATIC APPROVAL CHECK
            # If the plan mentions "approval required", create the request file automatically
            if plan_path and plan_path.exists():
                plan_content = plan_path.read_text(encoding='utf-8')
                if 'approval' in plan_content.lower() and 'required' in plan_content.lower():
                    logger.info("Approval required detected! Creating approval request automatically...")
                    self._create_approval_request(task_file, plan_content)
                else:
                    logger.info("No approval required. Task ready for execution.")

            # Update dashboard
            self._update_dashboard(task_file, 'processed')

            # Log completion
            self._log_task(task_file, 'completed')

            # Mark as processed
            self.processed_files.add(task_file.name)
            
            # Move original task file to Done/ to prevent re-processing
            try:
                done_path = self.done_folder / task_file.name
                task_file.rename(done_path)
                logger.info(f"Moved task to Done/: {task_file.name}")
            except Exception as move_err:
                logger.warning(f"Could not move task to Done/: {move_err}")

            logger.info(f"Task processed successfully: {task_file.name}")
            return True

        except Exception as e:
            logger.error(f"Error processing task {task_file.name}: {e}")
            self._update_dashboard(task_file, 'error')
            # Mark as processed to prevent infinite loop on error
            self.processed_files.add(task_file.name)
            return False

    def run_qwen_code(self, task_content: str, task_name: str) -> Optional[str]:
        """
        Run Qwen Code CLI to analyze a task and return the response.
        
        Qwen Code reads the task, Company Handbook, and Business Goals,
        then provides a detailed action plan.
        """
        # Build the prompt for Qwen Code
        handbook_content = self.handbook.read_text(encoding='utf-8') if self.handbook.exists() else "No handbook found."
        goals_content = self.business_goals.read_text(encoding='utf-8') if self.business_goals.exists() else "No business goals found."

        prompt = f"""You are an AI Employee assistant. Analyze the following task and create a detailed action plan.

## Task File: {task_name}

{task_content}

## Company Handbook (Rules to Follow)

{handbook_content[:3000]}  # Truncate to avoid token limits

## Business Goals

{goals_content[:2000]}  # Truncate to avoid token limits

## Your Task

1. Analyze the task and identify what type of action is needed
2. Check the Company Handbook for any rules that apply
3. Create a step-by-step action plan with checkboxes
4. Flag if human approval is required (based on Handbook rules)
5. Suggest any relevant categorization or next steps

Respond in this exact format:

```json
{{
    "task_type": "email|file|payment|meeting|other",
    "priority": "low|normal|high|urgent",
    "requires_approval": true/false,
    "approval_reason": "Why approval is needed (if applicable)",
    "actions": [
        {{
            "step": 1,
            "action": "Description of action",
            "auto_execute": true/false
        }}
    ],
    "categorization": "How to categorize this task",
    "estimated_time": "Estimated time to complete",
    "notes": "Any additional notes or considerations"
}}
```

After the JSON, provide a markdown summary for the plan file."""

        try:
            # Run Qwen Code CLI
            # On Windows, use shell=True to find .cmd files in PATH
            import platform
            
            # Use stdin to pass prompt (avoids quote escaping issues)
            if platform.system() == 'Windows':
                # Windows: use shell=True for .cmd resolution, stdin for prompt
                # Encode to utf-8 to handle emojis and special characters
                result = subprocess.run(
                    'qwen',
                    capture_output=True,
                    timeout=300,
                    cwd=str(self.vault_path),
                    shell=True,
                    input=prompt.encode('utf-8')  # Encode to bytes for Windows
                )
                # Decode stdout if it's bytes
                if isinstance(result.stdout, bytes):
                    result.stdout = result.stdout.decode('utf-8', errors='replace')
                if isinstance(result.stderr, bytes):
                    result.stderr = result.stderr.decode('utf-8', errors='replace')
            else:
                # Unix/Linux/Mac: direct subprocess call with stdin
                result = subprocess.run(
                    ['qwen'],
                    input=prompt,
                    capture_output=True,
                    text=True,
                    timeout=300,
                    cwd=str(self.vault_path)
                )
            
            if result.returncode == 0:
                logger.info(f"Qwen Code responded successfully")
                return result.stdout
            else:
                logger.error(f"Qwen Code error (exit code {result.returncode}): {result.stderr}")
                return None

        except subprocess.TimeoutExpired:
            logger.error("Qwen Code timed out after 300 seconds")
            return None
        except FileNotFoundError:
            logger.error("Qwen Code CLI not found. Make sure 'qwen' is installed and in PATH.")
            logger.info("Try running: qwen --version  (to verify installation)")
            return None
        except Exception as e:
            logger.error(f"Error running Qwen Code: {type(e).__name__}: {e}")
            logger.info("Tip: Try running 'qwen --prompt \"test\"' to verify Qwen Code works")
            return None
    
    def _create_plan(self, task_file: Path):
        """Create a simple plan file for the task (fallback method)."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plan_id = f"PLAN_{task_file.stem}_{timestamp}"

        plan_content = f"""---
created: {datetime.now().isoformat()}
status: pending_approval
source_task: {task_file.name}
---

# Plan for: {task_file.stem}

## Objective
Process the incoming task from {task_file.name}

## Steps
- [x] Task detected by Orchestrator
- [ ] Review task details
- [ ] Determine required actions
- [ ] Execute actions (requires approval for sensitive operations)
- [ ] Move to /Done when complete

## Notes
*Bronze Tier: Manual review required for all actions*

---
*Created by Orchestrator v0.1 (Bronze Tier)*
"""

        plan_path = self.plans_folder / f"{plan_id}.md"
        plan_path.write_text(plan_content, encoding='utf-8')

        logger.info(f"Created plan file: {plan_path.name}")

    def _create_plan_from_qwen(self, task_file: Path, qwen_response: str):
        """
        Create a plan file based on Qwen Code's analysis.
        
        Parses Qwen's JSON response and creates a structured plan file.
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plan_id = f"PLAN_{task_file.stem}_{timestamp}"
        
        # Try to extract JSON from Qwen's response
        json_data = self._extract_json_from_response(qwen_response)
        
        if json_data:
            # Build plan from structured data
            task_type = json_data.get('task_type', 'other')
            priority = json_data.get('priority', 'normal')
            requires_approval = json_data.get('requires_approval', False)
            approval_reason = json_data.get('approval_reason', '')
            actions = json_data.get('actions', [])
            categorization = json_data.get('categorization', 'General')
            estimated_time = json_data.get('estimated_time', 'Unknown')
            notes = json_data.get('notes', '')
            
            # Build action items
            action_items = []
            for action in actions:
                checkbox = "[ ]" if action.get('auto_execute', False) == False else "[x]"
                action_items.append(f"- {checkbox} {action.get('action', 'Unknown action')}")
            
            # Determine status
            status = 'pending_approval' if requires_approval else 'ready'
            
            plan_content = f"""---
created: {datetime.now().isoformat()}
status: {status}
source_task: {task_file.name}
task_type: {task_type}
priority: {priority}
requires_approval: {str(requires_approval).lower()}
analyzed_by: Qwen Code
---

# Plan for: {task_file.stem}

## Analysis by Qwen Code

| Attribute | Value |
|-----------|-------|
| Task Type | {task_type} |
| Priority | {priority} |
| Requires Approval | {"Yes" if requires_approval else "No"} |
| Category | {categorization} |
| Estimated Time | {estimated_time} |

## Objective
{json_data.get('notes', 'Process the incoming task')}

## Required Actions

{'\n'.join(action_items) if action_items else '- [ ] Review and determine next steps'}

## Approval Required
{"Yes" if requires_approval else "No"}
{f"**Reason:** {approval_reason}" if requires_approval and approval_reason else ''}

## Notes from Qwen Code

{notes if notes else 'No additional notes.'}

---
*Created by Orchestrator v0.1 with Qwen Code analysis*
"""
        else:
            # Fallback to simple plan if JSON parsing fails
            logger.warning("Could not parse Qwen JSON response, using fallback")
            plan_content = f"""---
created: {datetime.now().isoformat()}
status: pending_analysis
source_task: {task_file.name}
---

# Plan for: {task_file.stem}

## Qwen Code Analysis

Qwen Code provided the following analysis:

{qwen_response}

---
*Created by Orchestrator v0.1 with Qwen Code*
"""
        
        plan_path = self.plans_folder / f"{plan_id}.md"
        plan_path.write_text(plan_content, encoding='utf-8')
        
        logger.info(f"Created Qwen-analyzed plan file: {plan_path.name}")
        return plan_path

    def _create_approval_request(self, task_file: Path, plan_content: str):
        """Automatically creates a file in Pending_Approval based on the plan."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_id = f"AUTO_APPROVAL_{task_file.stem}_{timestamp}"
        
        # Extract email details from the original task file's frontmatter
        task_content = task_file.read_text(encoding='utf-8')
        to_email = "Unknown"
        subject_line = "Unknown"
        
        lines = task_content.split('\n')
        for line in lines:
            if line.startswith('from:'):
                to_email = line.split(':', 1)[1].strip()
            elif line.startswith('subject:'):
                subject_line = line.split(':', 1)[1].strip()
        
        # Extract plan actions
        actions_section = ""
        if '## Required Actions' in plan_content:
            actions_section = plan_content.split('## Required Actions')[1].split('##')[0]

        request_content = f"""---
type: email_approval_request
created: {datetime.now().isoformat()}
status: pending
action: send_email
to: {to_email}
subject: {subject_line}
---

# Approval Request

## Context
Qwen Code analyzed the email and determined **Human Approval is Required**.

## Plan Analysis
{plan_content[:500]}

## Required Actions
{actions_section}

---
## Action Required
Please review the plan above.

1. **To Approve:** Move this file to `/Approved/`.
2. **To Reject:** Move this file to `/Rejected/`.
"""    
        filepath = self.pending_path / f"{file_id}.md"
        filepath.write_text(request_content, encoding='utf-8')
        logger.info(f"Created approval request: {filepath.name} (To: {to_email})")
        return filepath

    def _extract_json_from_response(self, response: str) -> Optional[dict]:
        """
        Extract JSON from Qwen Code's response.
        
        Handles markdown code blocks and plain JSON.
        """
        try:
            # Look for JSON in markdown code blocks (with or without 'json' language tag)
            import re
            
            # Try multiple patterns
            patterns = [
                r'```json\s*([\{{].*?[\}}])\s*```',  # ```json { ... } ```
                r'```\s*([\{{].*?[\}}])\s*```',       # ``` { ... } ```
                r'\{[\s\S]*?\}',                       # Any JSON object
            ]
            
            for pattern in patterns:
                json_match = re.search(pattern, response, re.DOTALL)
                if json_match:
                    json_str = json_match.group(1)
                    try:
                        return json.loads(json_str)
                    except json.JSONDecodeError:
                        continue
            
            # If all patterns fail, try to extract and clean JSON
            json_match = re.search(r'\{[\s\S]*?\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                # Clean up common issues
                json_str = json_str.strip()
                return json.loads(json_str)
            
            return None
            
        except json.JSONDecodeError as e:
            logger.debug(f"JSON decode error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error extracting JSON: {e}")
            return None
    
    def _update_dashboard(self, task_file: Path, status: str):
        """Update the dashboard with recent activity."""
        if not self.dashboard.exists():
            logger.warning("Dashboard not found, skipping update")
            return
        
        content = self.dashboard.read_text(encoding='utf-8')
        
        # Create activity entry
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        status_emoji = {'processed': '✅', 'error': '❌', 'started': '⏳'}.get(status, '⚪')
        activity_entry = f"- [{timestamp}] {status_emoji} {task_file.name}"
        
        # Find the Recent Activity section and add entry
        if '## ✅ Recent Activity' in content:
            lines = content.split('\n')
            new_lines = []
            for i, line in enumerate(lines):
                new_lines.append(line)
                if line == '## ✅ Recent Activity':
                    # Insert after this line
                    new_lines.append('')
                    new_lines.append(activity_entry)
                    # Skip empty lines until we hit next section or content
                    j = i + 1
                    while j < len(lines) and lines[j].strip() == '':
                        j += 1
                    # Continue with rest
                    continue
            content = '\n'.join(new_lines)
        else:
            # Add section if it doesn't exist
            content += f"\n\n## ✅ Recent Activity\n\n{activity_entry}\n"
        
        # Update timestamp
        content = content.replace(
            'last_updated: 2026-03-30T00:00:00Z',
            f'last_updated: {datetime.now().isoformat()}Z'
        )
        
        # Update pending tasks count
        pending_count = len(list(self.needs_action.glob('*.md')))
        content = content.replace(
            '| Pending Tasks | 0 |',
            f'| Pending Tasks | {pending_count} |'
        )
        
        self.dashboard.write_text(content, encoding='utf-8')
        logger.info("Dashboard updated")
    
    def _log_task(self, task_file: Path, status: str):
        """Log task processing to daily log file."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': 'task_process',
            'task_file': str(task_file),
            'status': status,
            'actor': 'orchestrator'
        }
        
        log_file = self.logs_path / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a') as f:
            import json
            f.write(json.dumps(log_entry) + '\n')
    
    def run_claude_code(self, prompt: str) -> Optional[str]:
        """
        Run Claude Code with a specific prompt.
        
        This is a placeholder for Bronze Tier. In higher tiers,
        this would actually invoke Claude Code CLI.
        """
        logger.info(f"Would run Claude Code with prompt: {prompt[:100]}...")
        
        # For Bronze Tier, we simulate Claude Code processing
        # In Silver/Gold tiers, uncomment below:
        """
        try:
            result = subprocess.run(
                ['claude', '--prompt', prompt],
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(self.vault_path)
            )
            return result.stdout
        except subprocess.TimeoutExpired:
            logger.error("Claude Code timed out")
            return None
        except Exception as e:
            logger.error(f"Claude Code error: {e}")
            return None
        """
        return f"Bronze Tier simulation: Task would be processed by Claude Code"
    
    def run(self, check_interval: int = 30):
        """Run the orchestrator loop."""
        logger.info(f"Starting orchestrator (checking every {check_interval} seconds)")
        logger.info("Press Ctrl+C to stop")
        
        try:
            while True:
                # Check for pending tasks
                pending = self.get_pending_tasks()
                
                if pending:
                    logger.info(f"Found {len(pending)} pending task(s)")
                    for task in pending:
                        self.process_task(task)
                else:
                    logger.debug("No pending tasks")
                
                # Wait before next check
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("Orchestrator stopped by user")
    
    def run_once(self):
        """Process all pending tasks once and exit."""
        pending = self.get_pending_tasks()
        
        if not pending:
            logger.info("No pending tasks")
            return 0
        
        logger.info(f"Processing {len(pending)} task(s)")
        success_count = 0
        
        for task in pending:
            if self.process_task(task):
                success_count += 1
        
        logger.info(f"Processed {success_count}/{len(pending)} tasks successfully")
        return success_count


def main():
    """Main entry point."""
    # Check for --once flag first
    run_once = '--once' in sys.argv
    
    # Filter out flags to get positional args
    positional_args = [arg for arg in sys.argv if not arg.startswith('--')]
    
    # Default vault path
    vault_path = os.environ.get('VAULT_PATH', 'C:/Q 4/Personal-Ai-Employee-FTEs/AI_Employee_Vault')
    
    # Allow command line override
    if len(positional_args) > 1:
        vault_path = positional_args[1]
    
    # Check if vault exists
    if not Path(vault_path).exists():
        logger.error(f"Vault path does not exist: {vault_path}")
        sys.exit(1)
    
    # Create orchestrator
    orchestrator = Orchestrator(vault_path)
    
    # Run based on flag
    if run_once:
        orchestrator.run_once()
    else:
        orchestrator.run()


if __name__ == '__main__':
    main()
