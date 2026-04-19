---
name: hitl-approval-workflow
description: |
  Human-in-the-Loop approval workflow for sensitive actions.
  Use when tasks require human review before execution (payments, emails to new contacts,
  social media posts, file deletions). Creates approval request files and monitors for approval.
---

# Human-in-the-Loop (HITL) Approval Workflow Skill

Implements approval workflow for sensitive actions before execution.

## When Approval is Required

Per Company Handbook:

| Action Category | Auto-Approve Threshold | Always Require Approval |
|-----------------|------------------------|-------------------------|
| Email replies | To known contacts | New contacts, bulk sends |
| Payments | < $50 recurring | All new payees, > $100 |
| Social media | Scheduled posts | Replies, DMs |
| File operations | Create, read | Delete, move outside vault |

## Usage

### Step 1: Create Approval Request

When Qwen Code detects a sensitive action:

```markdown
---
type: approval_request
action: send_email
to: new-client@example.com
subject: Welcome to Our Services
amount: null
created: 2026-03-30T10:00:00Z
expires: 2026-03-31T10:00:00Z
status: pending
---

# Approval Request: Send Email

## Action Details
- **Action:** Send Email
- **To:** new-client@example.com (NEW CONTACT)
- **Subject:** Welcome to Our Services

## Why Approval Required
- New recipient (not in known contacts list)
- Per Company Handbook: "Always require approval for new contacts"

## Email Preview

Dear [Client],

Welcome to our services! We're excited to work with you.

[Full email body...]

---

## To Approve
Move this file to `/Approved/` folder.

## To Reject
Move this file to `/Rejected/` folder.

## Notes for Reviewer
- This is a first-time contact
- Email template used: welcome_v2.md
- No attachments or links
```

### Step 2: Human Reviews

Human opens `/Pending_Approval/` folder and:

1. **Reviews** the request details
2. **Checks** Company Handbook rules
3. **Decides**: Approve or Reject

### Step 3: Human Acts

**To Approve:**
- Move file from `/Pending_Approval/` → `/Approved/`

**To Reject:**
- Move file from `/Pending_Approval/` → `/Rejected/`
- Add rejection reason:

```markdown
## Rejection Reason
Email tone too formal. Please revise to be more conversational.

- Reviewed by: Human
- Date: 2026-03-30
```

### Step 4: Orchestrator Detects Approval

Orchestrator monitors `/Approved/` folder:

```python
# Check for approved requests
for approval_file in approved_path.glob('*.md'):
    # Execute the approved action
    execute_action(approval_file)
    # Move to Done
    approval_file.rename(done_path / approval_file.name)
```

### Step 5: Action Executed

After execution:
- File moved to `/Done/`
- Action logged to `/Logs/YYYY-MM-DD.jsonl`
- Dashboard updated

## Approval File Schema

```yaml
---
type: approval_request
action: <action_type>
to: <recipient_email>        # For emails
amount: <number>             # For payments
subject: <email_subject>     # For emails
created: <ISO_timestamp>
expires: <ISO_timestamp>     # Auto-expire after 24h
status: pending|approved|rejected
---
```

## Monitoring Approvals

### Check Pending Approvals

```bash
# List pending approvals
ls Pending_Approval/
```

### Check Approval History

```bash
# View today's approvals
cat Done/*APPROVAL*.md
```

### Audit Log

All approvals logged to `/Logs/YYYY-MM-DD.jsonl`:

```json
{
  "timestamp": "2026-03-30T10:05:00Z",
  "action_type": "approval_granted",
  "action": "send_email",
  "to": "client@example.com",
  "approved_by": "human",
  "result": "success"
}
```

## Escalation Rules

If approval not acted on within 24 hours:
- File marked as `expired`
- Notification added to Dashboard
- Qwen Code suggests follow-up action

## Security Notes

⚠️ **Never auto-approve payments to new recipients**
⚠️ **Never auto-approve emails to new contacts**
⚠️ **Always log approval decisions**
⚠️ **Human remains accountable for all actions**
