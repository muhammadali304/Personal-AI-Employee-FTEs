---
name: whatsapp-watcher
description: |
  Monitor WhatsApp messages for keywords and create action files in the Obsidian vault.
  Use when tasks require checking WhatsApp for urgent messages, invoice requests,
  or payment notifications. Uses Playwright for WhatsApp Web automation.
---

# WhatsApp Watcher Skill

Monitors WhatsApp Web for new messages containing specific keywords and creates action files.

## Prerequisites

1. Playwright MCP server installed (`browsing-with-playwright` skill)
2. WhatsApp Web logged in (scan QR code once)
3. Browser session persisted

## Setup

### Step 1: Install Playwright

```bash
# Already installed via browsing-with-playwright skill
# Verify:
bash .agents/skills/browsing-with-playwright/scripts/verify.py
```

### Step 2: First Login

```bash
# Start browser
bash .agents/skills/browsing-with-playwright/scripts/start-server.sh

# Navigate to WhatsApp Web
browser_navigate {"url": "https://web.whatsapp.com"}

# Scan QR code with phone
# Session saved automatically
```

## Usage

### Start WhatsApp Watcher

```bash
python scripts/whatsapp_watcher.py
```

This runs continuously, checking for new messages every 30 seconds.

### What It Does

1. Opens WhatsApp Web via Playwright
2. Scans for unread messages
3. Checks for keywords: urgent, asap, invoice, payment, help
4. Creates action file in `/Needs_Action/WHATSAPP_{chat}_{timestamp}.md`
5. Logs to `/Logs/YYYY-MM-DD.jsonl`

### Action File Format

```markdown
---
type: whatsapp_message
from: +1234567890
chat: Client A
message: Hey, can you send me the invoice?
received: 2026-03-30T10:05:00
priority: high
status: pending
keywords_matched: invoice
---

# WhatsApp Message Received

## Sender Information
- **From:** +1234567890
- **Chat:** Client A
- **Message:** Hey, can you send me the invoice?

## Keywords Matched
- invoice

## Suggested Actions
- [ ] Read full conversation context
- [ ] Check if invoice exists
- [ ] Generate invoice if needed
- [ ] Reply to sender (requires approval)
- [ ] Move to /Done when complete
```

## Keyword Detection

| Keyword | Priority | Action |
|---------|----------|--------|
| urgent, asap, emergency | high | Immediate attention |
| invoice, payment, bill | high | Financial action |
| help, support | normal | Customer service |
| (default) | low | FYI only |

## Configuration

| Env Variable | Default | Description |
|--------------|---------|-------------|
| `VAULT_PATH` | `C:/Q 4/.../AI_Employee_Vault` | Path to vault |
| `WHATSAPP_SESSION` | `~/.whatsapp_session` | Browser session path |
| `WATCHER_INTERVAL` | `30` | Check interval (seconds) |
| `KEYWORDS` | `urgent,asap,invoice,payment,help` | Comma-separated keywords |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Not logged in | Re-scan QR code manually |
| Browser crashed | Restart Playwright server |
| Messages not detected | Check keyword list |

## Security Notes

⚠️ **Never store WhatsApp session data in vault**
⚠️ **Session stored in system temp folder**
⚠️ **Log all detected messages for audit trail**
