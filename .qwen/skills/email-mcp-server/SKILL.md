---
name: email-mcp-server
description: |
  Send emails via Gmail API with human-in-the-loop approval workflow.
  Use when tasks require sending emails, replying to messages, or forwarding documents.
  ALWAYS requires approval for new recipients or sensitive content.
---

# Email MCP Server Skill

Sends emails via Gmail API with mandatory human approval for sensitive actions.

## Prerequisites

1. Gmail API credentials (`credentials.json`)
2. OAuth token cached (`.gmail_token.json`)
3. DRY_RUN mode enabled during development

## Setup

### Step 1: Get Gmail API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Gmail API
3. Create OAuth 2.0 credentials (Desktop app)
4. Download `credentials.json` to vault root

### Step 2: Install Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### Step 3: Configure Environment

Add to `.env` file:

```env
GMAIL_CREDENTIALS=credentials.json
DRY_RUN=true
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
---

# Email Approval Request

## Action Details
- **Action:** Send Email
- **To:** client@example.com
- **Subject:** Invoice #1234 - March 2026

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

3. **Email MCP Server detects approval and sends email**

### DRY_RUN Mode (Development)

When `DRY_RUN=true`:
- Email is NOT actually sent
- Action is logged to `/Logs/YYYY-MM-DD.jsonl`
- Returns: `{"status": "dry_run", "message": "Email would be sent to..."}`

### Production Mode

Set `DRY_RUN=false` in `.env`:
- Email is actually sent via Gmail API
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
| Authentication failed | Re-authorize OAuth token |
| API quota exceeded | Wait or increase quota |
| Email not sending | Verify recipient address format |

## Security Notes

⚠️ **Never store credentials in vault**
⚠️ **Always use OAuth tokens (not passwords)**
⚠️ **Keep DRY_RUN=true during development**
⚠️ **Log all sent emails for audit trail**
