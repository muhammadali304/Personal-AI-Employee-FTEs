---
name: windows-task-scheduler
description: |
  Schedule recurring tasks via Windows Task Scheduler for AI Employee operations.
  Use when tasks need to run on a schedule (daily briefings, weekly audits,
  health checks, watcher startup). Creates and manages scheduled tasks.
---

# Windows Task Scheduler Integration Skill

Manages scheduled tasks for AI Employee operations via Windows Task Scheduler.

## Scheduled Tasks

### 1. Daily Briefing (8:00 AM)

Generates CEO briefing every morning:

```bash
# Command
python scripts/orchestrator.py --briefing

# Schedule
DAILY at 08:00

# Output
/Vault/Briefings/YYYY-MM-DD_Briefing.md
```

### 2. Weekly Audit (Sunday 10:00 PM)

Comprehensive business audit:

```bash
# Command
python scripts/orchestrator.py --audit

# Schedule
WEEKLY on SUNDAY at 22:00

# Output
/Vault/Briefings/YYYY-MM-DD_Weekly_Audit.md
```

### 3. Orchestrator Health Check (Every Hour)

Monitors orchestrator status:

```bash
# Command
python scripts/health_check.py

# Schedule
HOURLY

# Output
/Vault/Logs/health/YYYY-MM-DD.json
```

### 4. Start Watchers on Login

Starts all watchers when user logs in:

```bash
# Command
python scripts/start_watchers.py

# Schedule
ONLOGON

# Output
Background processes started
```

## Usage

### Create Scheduled Task

```bash
schtasks /Create /TN "AI_Employee_Daily_Briefing" ^
  /TR "python C:\Q 4\Personal-Ai-Employee-FTEs\AI_Employee_Vault\scripts\orchestrator.py --briefing" ^
  /SC DAILY /ST 08:00 /F
```

### List All AI Employee Tasks

```bash
schtasks /Query | findstr "AI_Employee"
```

### Remove Scheduled Task

```bash
schtasks /Delete /TN "AI_Employee_Daily_Briefing" /F
```

### View Task History

```bash
# View task details
schtasks /Query /TN "AI_Employee_Daily_Briefing" /FO LIST /V

# View last run result
schtasks /Query /TN "AI_Employee_Daily_Briefing" /FO LIST
```

## Task Configuration

### Daily Briefing Task

| Setting | Value |
|---------|-------|
| Task Name | `AI_Employee_Daily_Briefing` |
| Schedule | Daily |
| Time | 08:00 |
| Run As | SYSTEM |
| Run Level | HIGHEST |
| Action | Generate briefing report |

### Weekly Audit Task

| Setting | Value |
|---------|-------|
| Task Name | `AI_Employee_Weekly_Audit` |
| Schedule | Weekly |
| Day | Sunday |
| Time | 22:00 |
| Run As | SYSTEM |
| Run Level | HIGHEST |
| Action | Run comprehensive audit |

## Setup Script

Run once to create all tasks:

```bash
python scripts/task_scheduler_setup.py setup
```

This creates:
- ✅ Daily Briefing (8:00 AM)
- ✅ Weekly Audit (Sunday 10:00 PM)
- ✅ Health Check (Hourly)
- ✅ Start Watchers (On Login)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Task not running | Check Task Scheduler history |
| Access denied | Run as Administrator |
| Python not found | Use full path to python.exe |
| Task fails silently | Check output logs in `/Logs/` |

## Verification

After setup, verify tasks exist:

```bash
schtasks /Query /FO TABLE | findstr "AI_Employee"
```

Expected output:
```
AI_Employee_Daily_Briefing     Daily     8:00 AM
AI_Employee_Weekly_Audit       Weekly    10:00 PM
AI_Employee_Health_Check       Hourly    N/A
AI_Employee_Watcher_Start      At logon  N/A
```

## Security Notes

⚠️ **Tasks run as SYSTEM - ensure scripts are secure**
⚠️ **Never store credentials in scheduled task commands**
⚠️ **Review task history weekly for anomalies**
