---
name: email-sending
description: |
  Send emails via SMTP with human-in-the-loop approval workflow.
  Use when tasks require sending emails, replying to messages, or forwarding documents.
  ALWAYS requires approval for new recipients or amounts >$100.
---

# Email Sending Skill

Sends emails via SMTP with mandatory human approval for sensitive actions.

## Prerequisites

1. SMTP credentials (email address + app password)
2. DRY_RUN mode enabled during development

## Setup

### Step 1: Configure Email Credentials

Add to `.env` file:

```env
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
DRY_RUN=true
```

**For Gmail:**
1. Enable 2-Step Verification
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use 16-character app password (no spaces)

### Step 2: Verify DRY_RUN

```bash
# Should log "[DRY RUN] Would send email to..."
python scripts/mcp_email_server.py
```

## Usage

### Send Email (Requires Approval)

When Qwen Code detects an email needs sending:

1. **Create approval request** in `/Pending_Approval/`:

```markdown
---
type: email_approval_request
created: 2026-03-30T10:00:00Z
status: pending
action: send_email
to: client@example.com
subject: Invoice #1234 - March 2026
attachment: /Vault/Invoices/2026-03_Client.pdf
---

# Email Approval Request

## Action Details
- **Action:** Send Email
- **To:** client@example.com
- **Subject:** Invoice #1234 - March 2026
- **Attachment:** /Vault/Invoices/2026-03_Client.pdf

## Email Body

Dear Client,

Please find attached your invoice for March 2026.

Amount: $1,500.00
Due Date: April 15, 2026

Thank you for your business!

---

## To Approve
Move this file to `/Approved/` folder.

## To Reject
Move this file to `/Rejected/` folder.
```

2. **Human reviews and moves file to `/Approved/`**

3. **MCP Email Server detects approval and sends email**

### DRY_RUN Mode (Development)

When `DRY_RUN=true`:
- Email is NOT actually sent
- Action is logged to `/Logs/YYYY-MM-DD.jsonl`
- Returns: `{"status": "dry_run", "message": "Email would be sent to..."}`

### Production Mode

Set `DRY_RUN=false` in `.env`:
- Email is actually sent
- Still requires approval workflow
- Logs success/failure

## Approval Rules

Per Company Handbook:

| Scenario | Auto-Send | Require Approval |
|----------|-----------|------------------|
| Reply to known contact | ❌ | ✅ Always |
| Reply to new contact | ❌ | ✅ Always |
| Forward document | ❌ | ✅ Always |
| Bulk send (>3 recipients) | ❌ | ✅ Always |
| Contains payment link | ❌ | ✅ Always |

## Logging

All email actions logged to `/Logs/YYYY-MM-DD.jsonl`:

```json
{
  "timestamp": "2026-03-30T10:05:00Z",
  "action_type": "email_send",
  "to": "client@example.com",
  "subject": "Invoice #1234",
  "result": "success"
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failed | Regenerate app password |
| SMTP connection timeout | Check firewall/antivirus |
| Email not sending | Verify recipient address format |

## Security Notes

⚠️ **Never store email password in vault**
⚠️ **Always use app passwords (not main password)**
⚠️ **Keep DRY_RUN=true during development**
⚠️ **Log all sent emails for audit trail**
