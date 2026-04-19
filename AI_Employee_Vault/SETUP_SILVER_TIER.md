# 🚀 Silver Tier Setup Guide - AI Employee

Complete step-by-step guide to set up the Silver Tier AI Employee with Gmail Watcher and LinkedIn Auto-Poster.

---

## ✅ Checklist

- [x] Set up Gmail Watcher with existing credentials.json
- [x] Set up LinkedIn automation (Playwright-based)
- [x] Install required Python packages for Gmail API
- [ ] Test Gmail Watcher authentication
- [ ] Test LinkedIn Watcher
- [x] Update orchestrator to work with both watchers
- [x] Create Silver Tier setup guide

---

## 📋 Prerequisites

1. Python 3.13+ installed
2. Qwen Code installed and working
3. credentials.json for Gmail API (download from Google Cloud Console)
4. LinkedIn account (for auto-posting)

---

## 🔧 Step 1: Install Dependencies

```bash
cd "C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts"
pip install -r requirements_silver.txt
playwright install chromium
```

**Expected output:**
- ✅ google-api-python-client installed
- ✅ playwright installed
- ✅ Chromium browser downloaded

---

## 📧 Step 2: Set Up Gmail Watcher

### 2.1 Get Gmail API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable **Gmail API**:
   - Navigate to APIs & Services > Library
   - Search for "Gmail API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to APIs & Services > Credentials
   - Click "Create Credentials" > "OAuth client ID"
   - Application type: **Desktop app**
   - Download **credentials.json**
5. **Replace** `C:\Q 4\Personal-Ai-Employee-FTEs\credentials.json` with your downloaded file

### 2.2 Test Gmail Watcher Authentication

```bash
python "C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts\gmail_watcher.py"
```

**What happens:**
1. Browser opens automatically
2. Sign in to your Gmail account
3. Grant permissions
4. Token saved to `AI_Employee_Vault/.gmail_token.json`
5. Watcher starts monitoring for new emails

**To stop:** Press `Ctrl+C`

### 2.3 Verify Gmail Watcher Works

1. Send yourself a test email with subject: "Test Invoice"
2. Wait 120 seconds (default check interval)
3. Check `AI_Employee_Vault/Needs_Action/` folder
4. You should see: `GMAIL_{id}_{timestamp}.md`

---

## 💼 Step 3: Set Up LinkedIn Auto-Poster

### 3.1 Install Playwright Browsers

```bash
playwright install chromium
```

### 3.2 First-Time LinkedIn Login

```bash
python "C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts\linkedin_poster.py"
```

**What happens:**
1. Browser opens to LinkedIn.com
2. **Manually log in** to your LinkedIn account
3. Browser session saved to `C:/linkedin_session`
4. Press `Ctrl+C` to stop after login

### 3.3 Test LinkedIn Posting

1. Create a draft post in `AI_Employee_Vault/Pending_Approval/`:

```markdown
---
type: linkedin_post_draft
created: 2026-04-10T10:00:00Z
status: draft
priority: normal
---

# LinkedIn Post Draft

## Content

🚀 Exciting update! Testing the AI Employee Silver Tier.

#AI #Automation #Test

## To Approve
Move to `/Approved/` folder.
```

2. **Approve** by moving file to `AI_Employee_Vault/Approved/`
3. LinkedIn Poster will automatically detect and publish
4. Check LinkedIn profile to verify post

---

## 🔄 Step 4: Update Orchestrator for Both Watchers

The orchestrator now supports:
- ✅ Gmail Watcher integration
- ✅ LinkedIn Poster integration
- ✅ Qwen Code reasoning loop
- ✅ Approval workflow

### Start All Services

**Terminal 1 - Gmail Watcher:**
```bash
python "C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts\gmail_watcher.py"
```

**Terminal 2 - LinkedIn Poster:**
```bash
python "C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts\linkedin_poster.py"
```

**Terminal 3 - Approval Manager:**
```bash
python "C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts\approval_manager.py"
```

**Terminal 4 - Main Orchestrator:**
```bash
python "C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts\orchestrator.py"
```

---

## ✅ Verification Checklist

### Gmail Watcher
- [ ] credentials.json in project root
- [ ] OAuth token saved to `.gmail_token.json`
- [ ] New emails create action files in `Needs_Action/`
- [ ] Logs appear in `Logs/YYYY-MM-DD.jsonl`

### LinkedIn Poster
- [ ] Playwright Chromium installed
- [ ] LinkedIn session saved to `C:/linkedin_session`
- [ ] Draft posts in `Pending_Approval/` get published
- [ ] Posted files move to `Done/`

### Orchestrator
- [ ] Qwen Code processes tasks
- [ ] Plans created in `Plans/` folder
- [ ] Dashboard.md updated
- [ ] Approval workflow functional

---

## 🐛 Troubleshooting

### Gmail Watcher Issues

| Problem | Solution |
|---------|----------|
| Credentials not found | Ensure `credentials.json` is in project root |
| OAuth fails | Delete `.gmail_token.json` and retry |
| No emails detected | Check OAuth scopes include `gmail.readonly` |
| API quota exceeded | Wait or increase quota in Google Cloud |

### LinkedIn Poster Issues

| Problem | Solution |
|---------|----------|
| Not logged in | Re-run poster and log in manually |
| Post not publishing | Check content length (<3000 chars) |
| Browser crashes | Restart Playwright: `playwright install` |

### General Issues

| Problem | Solution |
|---------|----------|
| Python import errors | Re-run `pip install -r requirements_silver.txt` |
| Orchestrator not responding | Check Qwen Code is installed: `qwen --version` |
| Approval not executing | Move file from `Pending_Approval/` to `Approved/` |

---

## 📚 Next Steps

After Silver Tier is working:

1. **Upgrade to Gold Tier:**
   - Add Odoo accounting integration
   - Integrate Facebook/Instagram/Twitter
   - Add weekly CEO briefing

2. **Production Deployment:**
   - Set up Windows Task Scheduler
   - Enable auto-start on login
   - Configure logging and monitoring

---

## 📞 Support

- **Hackathon Document:** `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Qwen Code:** https://github.com/QwenLM
- **Gmail API:** https://developers.google.com/gmail/api
- **Playwright:** https://playwright.dev

---

*AI Employee Silver Tier - Setup Complete!* 🎉
