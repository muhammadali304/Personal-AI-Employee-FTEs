# AI Employee - Silver Tier

**Personal AI Employee Hackathon 0 - Silver Tier Implementation**

A local-first, agent-driven autonomous assistant with human-in-the-loop safeguards.

**Now with Qwen Code + Gmail + LinkedIn Integration!** 🤖

---

## ✅ Silver Tier Deliverables

- [x] All Bronze requirements
- [x] **Gmail Watcher** - Monitors Gmail for new emails
- [x] **LinkedIn Auto-Poster** - Posts business updates automatically
- [x] **Email MCP Server** - Sends emails via Gmail API
- [x] **Approval Manager** - Human-in-the-Loop workflow
- [x] **Windows Task Scheduler** integration
- [x] **All AI functionality as Agent Skills** (7 skills in `.qwen/skills/`)

---

## 🐍 Python Scripts

| Script | Purpose | Command |
|--------|---------|---------|
| `gmail_watcher.py` | Monitor Gmail for new emails | `python scripts/gmail_watcher.py` |
| `linkedin_poster.py` | Post to LinkedIn automatically | `python scripts/linkedin_poster.py` |
| `email_mcp_server.py` | Send emails via Gmail API | `python scripts/email_mcp_server.py` |
| `approval_manager.py` | Manage HITL approvals | `python scripts/approval_manager.py` |
| `orchestrator.py` | Main orchestrator with Qwen Code | `python scripts/orchestrator.py` |
| `filesystem_watcher.py` | Monitor file drops (Bronze) | `python scripts/filesystem_watcher.py` |

---

## 🎯 Agent Skills (in `.qwen/skills/`)

| Skill | Purpose |
|-------|---------|
| `gmail-watcher` | Monitor Gmail for incoming emails |
| `whatsapp-watcher` | Monitor WhatsApp with keywords |
| `email-mcp-server` | Send emails via Gmail API |
| `linkedin-auto-poster` | Post updates on LinkedIn |
| `plan-generator` | Create Plan.md files with Qwen Code |
| `hitl-approval-workflow` | Human-in-the-Loop approval |
| `windows-task-scheduler` | Schedule recurring tasks |

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd AI_Employee_Vault/scripts
pip install -r requirements_silver.txt
playwright install
```

### 2. Gmail Setup (First Time Only)

Your `credentials.json` is already in the project root.

First run will open browser for OAuth authorization:

```bash
python scripts/gmail_watcher.py
# Browser opens → Sign in to Gmail → Allow access
# Token saved to AI_Employee_Vault/.gmail_token.json
```

### 3. LinkedIn Setup (First Time Only)

```bash
python scripts/linkedin_poster.py
# Browser opens → Login to LinkedIn
# Session saved to C:/linkedin_session
```

### 4. Start All Services

```bash
# Terminal 1: Gmail Watcher
python scripts/gmail_watcher.py

# Terminal 2: LinkedIn Poster
python scripts/linkedin_poster.py

# Terminal 3: Approval Manager
python scripts/approval_manager.py

# Terminal 4: Main Orchestrator (with Qwen Code)
python scripts/orchestrator.py
```

---

## 📋 Usage Examples

### Gmail Watcher

Automatically detects new unread emails and creates action files:

```
📧 New email detected → Creates Needs_Action/GMAIL_{id}_{timestamp}.md
→ Qwen Code analyzes → Creates Plan.md
→ Human approves reply → Email sent via MCP Server
```

### LinkedIn Auto-Poster

Create business posts that get automatically published:

1. **Create draft** in `/Pending_Approval/`:
```markdown
---
type: linkedin_post_draft
---
# LinkedIn Post Draft

## Content
🚀 Exciting update from our team!
...

## To Approve
Move to `/Approved/` folder.
```

2. **Human approves** by moving to `/Approved/`
3. **LinkedIn Poster detects** and publishes automatically
4. **File moved** to `/Done/`

### Email Sending with Approval

1. **Qwen Code creates** approval request in `/Pending_Approval/`
2. **Human reviews** and moves to `/Approved/`
3. **Email MCP Server** sends email via Gmail API
4. **File moved** to `/Done/`

---

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VAULT_PATH` | `C:/Q 4/.../AI_Employee_Vault` | Path to vault |
| `DRY_RUN` | `true` | Enable dry-run mode for emails |
| `LINKEDIN_SESSION` | `C:/linkedin_session` | Browser session path |
| `APPROVAL_EXPIRY_HOURS` | `24` | Approval expiry time |

---

## 📊 Monitoring

### Check Dashboard

Open `Dashboard.md` in Obsidian to see:
- Pending tasks count
- Pending approvals count
- Recent activity
- System status

### Check Logs

```bash
# View today's logs
type Logs\2026-03-30.jsonl
```

---

## ⚠️ Important Notes

1. **Gmail OAuth**: First run requires browser authorization
2. **LinkedIn Session**: Browser must stay logged in
3. **DRY_RUN Mode**: Enabled by default for emails - set `DRY_RUN=false` to actually send
4. **Human Approval**: All sensitive actions require human review

---

## 📈 Next Steps (Gold Tier)

1. Add Odoo Community accounting integration
2. Integrate Facebook, Instagram, Twitter (X)
3. Add weekly business audit with CEO briefing
4. Implement Ralph Wiggum loop for autonomous operation

---

## 📚 Resources

- [Hackathon Document](../Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Obsidian](https://obsidian.md)
- [Qwen Code](https://github.com/QwenLM)
- [Gmail API](https://developers.google.com/gmail/api)
- [Playwright](https://playwright.dev)

---

*AI Employee v0.2 - Silver Tier*
