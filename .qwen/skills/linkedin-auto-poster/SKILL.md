---
name: linkedin-auto-poster
description: |
  Automatically post updates on LinkedIn for business promotion and sales generation.
  Use when tasks require posting on LinkedIn, creating business updates,
  or sharing company news. ALWAYS requires human approval before posting.
---

# LinkedIn Auto-Poster Skill

Creates and posts LinkedIn updates for business promotion via Playwright browser automation.

## Prerequisites

1. Playwright MCP server installed (`browsing-with-playwright` skill)
2. LinkedIn account logged in via browser
3. Post content drafted and approved

## Setup

### Step 1: Install Playwright

```bash
# Already installed via browsing-with-playwright skill
# Verify:
bash .agents/skills/browsing-with-playwright/scripts/verify.py
```

### Step 2: Login to LinkedIn

```bash
# Start browser
bash .agents/skills/browsing-with-playwright/scripts/start-server.sh

# Navigate to LinkedIn
browser_navigate {"url": "https://www.linkedin.com"}

# Login manually (session saved)
```

## Usage

### Step 1: Create Post Draft

Create draft in `/Needs_Action/`:

```markdown
---
type: linkedin_post_draft
created: 2026-03-30T10:00:00Z
status: draft
priority: normal
---

# LinkedIn Post Draft

## Content
🚀 Exciting update! We're building AI-powered automation tools that help businesses save time and increase productivity.

Key features:
✅ 24/7 autonomous operation
✅ Local-first privacy
✅ Human-in-the-loop safety

#AI #Automation #BusinessGrowth

## Hashtags
#AI #Automation #BusinessGrowth #TechInnovation
```

### Step 2: Qwen Code Reviews Draft

Qwen Code checks:
- [ ] Professional tone
- [ ] No controversial topics
- [ ] Max 5 hashtags
- [ ] Links work (if any)
- [ ] Complies with Company Handbook

### Step 3: Human Approval

Move draft to `/Approved/` after review.

### Step 4: Post via Playwright

```bash
# 1. Start Playwright MCP server
bash .agents/skills/browsing-with-playwright/scripts/start-server.sh

# 2. Navigate to LinkedIn
browser_navigate {"url": "https://www.linkedin.com"}

# 3. Get page snapshot
browser_snapshot {}

# 4. Click "Start a post" (use ref from snapshot)
browser_click {"element": "Start a post", "ref": "e42"}

# 5. Type post content
browser_type {"element": "Share your thoughts...", "ref": "e45", "text": "POST_CONTENT_HERE"}

# 6. Click Post
browser_click {"element": "Post", "ref": "e50"}

# 7. Verify success
browser_snapshot {}
```

### Step 5: Log Post

Add to `/Logs/YYYY-MM-DD.jsonl`:

```json
{
  "timestamp": "2026-03-30T10:10:00Z",
  "action_type": "linkedin_post",
  "content_preview": "🚀 Exciting update! We're building...",
  "status": "posted",
  "approved_by": "human"
}
```

## Post Templates

### Business Update

```
📊 Weekly Business Update

This week we achieved:
✅ [Achievement 1]
✅ [Achievement 2]

Grateful for our amazing clients!

#BusinessUpdate #Growth
```

### Product Launch

```
🚀 New Product Launch!

We're excited to announce [Product] - [benefit].

Key features:
• Feature 1
• Feature 2

Learn more: [Link]

#ProductLaunch #Innovation
```

### Thought Leadership

```
💡 Industry Insight

[Share valuable insight]

Key takeaways:
1. [Point 1]
2. [Point 2]

What's your experience?

#ThoughtLeadership #Insights
```

## Approval Rules

Per Company Handbook:
- [x] ALL posts require human approval before publishing
- [x] No controversial topics without explicit approval
- [x] Maintain professional tone
- [x] Include relevant hashtags (max 5)
- [x] Verify links work before posting

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Not logged in | Open LinkedIn manually and log in |
| Post failed | Check content length (max 3000 chars) |
| Browser error | Restart Playwright MCP server |

## Security Notes

⚠️ **Never store LinkedIn credentials**
⚠️ **Always require human approval before posting**
⚠️ **Log all posts for audit trail**
