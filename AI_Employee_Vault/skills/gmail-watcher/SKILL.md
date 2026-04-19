---
name: gmail-watcher
description: |
  Monitor Gmail for new unread emails and create action files in the Obsidian vault.
  Use when tasks require checking Gmail for new messages, triaging emails,
  or creating action items from incoming emails. NOT for sending emails.
---

# Gmail Watcher Skill

Monitors Gmail for new unread messages and creates `.md` action files in `/Needs_Action/`.

## Prerequisites

1. Gmail API credentials (`credentials.json`)
2. First-time OAuth authorization (opens browser)
3. Token cached in `.gmail_token.json`

## Setup

### Step 1: Get Gmail API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json` to vault root

### Step 2: Install Dependencies

```bash
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### Step 3: First Authorization

```bash
python scripts/gmail_watcher.py
# Browser opens → Sign in → Allow access
# Token saved to .gmail_token.json
```

## Usage

### Start Gmail Watcher

```bash
python scripts/gmail_watcher.py
```

This runs continuously, checking for new emails every 120 seconds.

### What It Does

1. Checks Gmail for unread messages
2. Extracts: From, Subject, Date, Snippet
3. Creates action file in `/Needs_Action/GMAIL_{id}_{timestamp}.md`
4. Marks email as processed (won't duplicate)
5. Logs to `/Logs/YYYY-MM-DD.jsonl`

### Action File Format

```markdown
---
type: email
from: sender@example.com
subject: Invoice #1234
date: Mon, 30 Mar 2026 10:00:00 +0000
received: 2026-03-30T10:05:00
priority: high
status: pending
gmail_id: 1234567890
---

# Email Received

## Sender Information
- **From:** sender@example.com
- **Subject:** Invoice #1234
- **Date:** Mon, 30 Mar 2026 10:00:00 +0000

## Preview
Please find attached the invoice for...

## Suggested Actions
- [ ] Read full email content
- [ ] Determine if reply is needed
- [ ] Check Company Handbook for response rules
- [ ] Draft reply if required (needs approval for new contacts)
- [ ] Move to /Done when complete
```

## Priority Detection

Emails are auto-prioritized based on subject keywords:

| Keywords | Priority |
|----------|----------|
| urgent, asap, emergency, important, invoice, payment | high |
| (default) | normal |

## Configuration

| Env Variable | Default | Description |
|--------------|---------|-------------|
| `VAULT_PATH` | `C:/Q 4/.../AI_Employee_Vault` | Path to vault |
| `GMAIL_CREDENTIALS` | `credentials.json` | Path to OAuth credentials |
| `WATCHER_INTERVAL` | `120` | Check interval (seconds) |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Token expired | Delete `.gmail_token.json` and re-authorize |
| API quota exceeded | Wait or increase quota in Google Cloud |
| Credentials not found | Check `GMAIL_CREDENTIALS` env var |

## Security Notes

⚠️ **Never commit `credentials.json` or `.gmail_token.json` to git**
⚠️ **Add to `.gitignore` immediately**
