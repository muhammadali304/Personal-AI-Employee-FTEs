---
name: plan-generator
description: |
  Create detailed action plans (Plan.md files) for tasks in Needs_Action folder.
  Use when Qwen Code needs to analyze a task, determine required actions,
  and create a step-by-step plan with checkboxes. Reads Company Handbook for rules.
---

# Plan Generator Skill

Creates structured `Plan.md` files for tasks detected in `/Needs_Action/`.

## When to Use

When orchestrator detects a new file in `/Needs_Action/`:
1. Qwen Code reads the task file
2. Qwen Code reads Company Handbook for applicable rules
3. Qwen Code reads Business Goals for alignment
4. Qwen Code creates `Plan.md` in `/Plans/` folder

## Plan.md Format

```markdown
---
created: 2026-03-30T10:00:00Z
status: pending_approval
source_task: FILE_test-document_20260330_102141.md
task_type: file
priority: normal
requires_approval: false
analyzed_by: Qwen Code
---

# Plan for: FILE_test-document

## Analysis by Qwen Code

| Attribute | Value |
|-----------|-------|
| Task Type | file |
| Priority | normal |
| Requires Approval | No |
| Category | general_correspondence |
| Estimated Time | 2 minutes |

## Objective

Process the incoming file and categorize appropriately.

## Required Actions

- [x] Read and review file contents
- [ ] Categorize file based on content
- [ ] Move to appropriate folder (Done/Archive)
- [ ] Update Dashboard.md with task count

## Approval Required
No

## Notes from Qwen Code

File contains a simple greeting message. No sensitive content, no action items.
Per Company Handbook Section 5 (File Operations), this is a safe operation.

---
*Created by Orchestrator v0.1 with Qwen Code analysis*
```

## Workflow

### Step 1: Detect Task

Orchestrator monitors `/Needs_Action/`:

```python
pending = list(needs_action.glob('*.md'))
for task_file in pending:
    create_plan(task_file)
```

### Step 2: Qwen Code Analyzes

Qwen Code reads:
1. **Task file** - What needs to be done
2. **Company Handbook** - Rules that apply
3. **Business Goals** - Alignment check

### Step 3: Create Plan

Qwen Code creates `Plan.md` with:
- Task analysis (type, priority, approval needed)
- Step-by-step action list with checkboxes
- Approval requirement flag
- Notes and considerations

### Step 4: Update Dashboard

Orchestrator updates `Dashboard.md`:
- Increment pending tasks count
- Add activity entry
- Update timestamp

### Step 5: Execute Plan

For each action in plan:
- If `requires_approval: false` → Execute directly
- If `requires_approval: true` → Create approval request in `/Pending_Approval/`

### Step 6: Mark Complete

When all actions done:
- Move task file to `/Done/`
- Move plan to `/Done/`
- Update Dashboard

## Plan Status Values

| Status | Meaning |
|--------|---------|
| `pending_approval` | Waiting for human approval |
| `ready` | Ready to execute (no approval needed) |
| `in_progress` | Currently being executed |
| `completed` | All actions done |
| `rejected` | Human rejected the plan |
| `failed` | Execution failed |

## Priority Levels

| Priority | Response Time | Examples |
|----------|---------------|----------|
| `urgent` | Immediate | Emergency, payment overdue |
| `high` | < 1 hour | Invoice, urgent client request |
| `normal` | < 4 hours | General inquiry, file drop |
| `low` | < 24 hours | Newsletter, FYI email |

## Approval Decision Logic

Qwen Code checks Company Handbook rules:

```
IF task involves:
  - Payment to new recipient → requires_approval: true
  - Email to new contact → requires_approval: true
  - Amount > $100 → requires_approval: true
  - File deletion → requires_approval: true
  - Social media post → requires_approval: true
ELSE → requires_approval: false
```

## Logging

All plan creations logged to `/Logs/YYYY-MM-DD.jsonl`:

```json
{
  "timestamp": "2026-03-30T10:00:00Z",
  "action_type": "plan_created",
  "source_task": "FILE_test-document.md",
  "task_type": "file",
  "priority": "normal",
  "requires_approval": false,
  "result": "success"
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Plan not created | Check Qwen Code logs for errors |
| Wrong priority | Review Company Handbook rules |
| Approval not triggered | Check approval decision logic |

## Security Notes

⚠️ **Plans should never contain credentials**
⚠️ **All approval requests must go through HITL workflow**
⚠️ **Log all plan creations for audit trail**
