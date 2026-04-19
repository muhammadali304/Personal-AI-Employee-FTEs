# Personal AI Employee FTEs - Project Context

## Project Overview

This is a **hackathon project** for building a "Digital FTE" (Full-Time Equivalent) — an autonomous AI agent that manages personal and business affairs 24/7. The architecture is **local-first, agent-driven, with human-in-the-loop** safeguards.

**Core Concept:** Transform Claude Code from a chatbot into a proactive business partner that:
- Monitors Gmail, WhatsApp, and filesystems via "Watcher" scripts
- Reasons about tasks and creates action plans in Obsidian (Markdown-based dashboard)
- Executes actions through MCP (Model Context Protocol) servers
- Requires human approval for sensitive actions (payments, emails to new contacts)

**Tagline:** *Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.*

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    EXTERNAL SOURCES                         │
│     Gmail │ WhatsApp │ Bank APIs │ Files │ Social Media    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              PERCEPTION LAYER (Watchers)                    │
│   Gmail Watcher │ WhatsApp Watcher │ Finance Watcher       │
│   (Python scripts running as daemons)                       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              OBSIDIAN VAULT (Local Memory/GUI)              │
│  /Needs_Action/ │ /Plans/ │ /Done/ │ /Pending_Approval/    │
│  Dashboard.md │ Company_Handbook.md │ Business_Goals.md    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              REASONING LAYER (Claude Code)                  │
│   Read → Think → Plan → Write → Request Approval            │
│   Uses "Ralph Wiggum" Stop hook for persistence             │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌──────────────────┐          ┌────────────────────────┐
│  HUMAN-IN-LOOP   │          │     ACTION LAYER       │
│  Review & Approve│          │   MCP Servers          │
│  /Pending_→Approved│         │  Email │ Browser │     │
└──────────────────┘          │  Payment │ Calendar    │
                              └───────────┬────────────┘
                                          │
                                          ▼
                              ┌────────────────────────┐
                              │    EXTERNAL ACTIONS    │
                              │  Send │ Post │ Pay     │
                              └────────────────────────┘
```

## Key Files & Directories

| File/Directory | Purpose |
|----------------|---------|
| `Personal AI Employee Hackathon 0_...md` | **Main documentation** - Complete architectural blueprint, hackathon tiers (Bronze/Silver/Gold/Platinum), tutorials, and reference implementations |
| `skills-lock.json` | Tracks installed agent skills (currently: `browsing-with-playwright`) |
| `.agents/skills/` | Installed Claude Agent Skills |
| `.agents/skills/browsing-with-playwright/` | Playwright MCP browser automation skill |
| `.qwen/skills/` | Qwen-specific skill configurations |

## Installed Skills

### browsing-with-playwright
Browser automation using Playwright MCP for web scraping, form submission, and UI testing.

**Server Management:**
```bash
# Start
bash .agents/skills/browsing-with-playwright/scripts/start-server.sh

# Stop
bash .agents/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify
python3 .agents/skills/browsing-with-playwright/scripts/verify.py
```

**Usage Pattern:**
1. Navigate: `browser_navigate`
2. Snapshot: `browser_snapshot` (get element refs)
3. Interact: `browser_click`, `browser_type`, `browser_fill_form`
4. Extract: `browser_evaluate` or snapshot content

## Development Conventions

### Coding Style
- **Python:** Standard PEP 8 for watcher scripts and orchestrator
- **Node.js:** Standard conventions for MCP servers
- **Markdown:** Obsidian-compatible with YAML frontmatter

### Testing Practices
- All watcher scripts follow the `BaseWatcher` abstract pattern
- Dry-run mode required for all action scripts (`DRY_RUN` env var)
- Verification scripts provided for each MCP server

### Security Principles
1. **Never store credentials in vault** - Use `.env` files (gitignored) or system keychain
2. **Human-in-the-loop for sensitive actions** - Payments, new recipients, large amounts
3. **Audit logging required** - All actions logged to `/Vault/Logs/YYYY-MM-DD.json`
4. **Sandboxing** - Development mode with `--dry-run` flags

### Agent Skills Pattern
All AI functionality should be implemented as [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) that Claude Code can invoke.

## Hackathon Tiers

| Tier | Time | Requirements |
|------|------|--------------|
| **Bronze** | 8-12h | Obsidian vault, 1 Watcher, Claude reading/writing, basic folders |
| **Silver** | 20-30h | 2+ Watchers, LinkedIn posting, Plan.md generation, 1 MCP server, HITL workflow |
| **Gold** | 40+h | Full integration, Odoo accounting, social media integration, weekly audit, Ralph Wiggum loop |
| **Platinum** | 60+h | Cloud deployment 24/7, Cloud/Local split, Odoo on VM, A2A messaging |

## Key Concepts

### Watchers
Lightweight Python scripts running as daemons that monitor external sources and create `.md` files in `/Needs_Action/` when events occur.

### Ralph Wiggum Loop
A Stop hook pattern that keeps Claude Code working autonomously until a task is complete by intercepting exit attempts and re-injecting prompts.

### Human-in-the-Loop (HITL)
For sensitive actions, Claude creates an approval request file in `/Pending_Approval/`. The action only executes after a human moves it to `/Approved/`.

### MCP Servers
Model Context Protocol servers are Claude's "hands" for external actions (email, browser automation, payments, calendar).

## Common Workflows

### Processing an Incoming Request
1. Watcher detects event → creates file in `/Needs_Action/`
2. Orchestrator triggers Claude Code
3. Claude reads, reasons, creates `Plan.md`
4. For sensitive actions: creates `/Pending_Approval/` file
5. Human reviews and moves to `/Approved/`
6. Orchestrator triggers MCP server for action
7. Files moved to `/Done/`, dashboard updated

### Weekly Business Audit
1. Scheduled trigger (cron/Task Scheduler)
2. Claude reads `Business_Goals.md`, `Tasks/Done/`, bank transactions
3. Generates "Monday Morning CEO Briefing" with:
   - Revenue summary
   - Bottleneck analysis
   - Proactive suggestions (e.g., unused subscriptions)

## Resources

- **Main Tutorial:** `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Claude Code Docs:** https://platform.claude.com/docs
- **MCP Specification:** https://modelcontextprotocol.io
- **Obsidian:** https://obsidian.md
- **Playwright:** https://playwright.dev

## Security Reminders

⚠️ **Critical Rules:**
- Never commit `.env` files with credentials
- Always use `DRY_RUN` mode during development
- Require approval for payments >$100 or new recipients
- Log all actions for audit trails
- Rotate credentials monthly

## Weekly Research Meeting

- **When:** Wednesdays 10:00 PM PKT
- **Zoom:** https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1
- **YouTube:** https://www.youtube.com/@panaversity
