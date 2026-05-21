# General Claude Slack – Civil 3D Drawing QA/QC Review Bot

A multi-agent Slack bot that reviews Civil 3D wellfield engineering drawings (PDFs) against a comprehensive QA/QC checklist using Claude's vision and document-understanding capabilities.

---

## What It Does

Upload one or two PDFs to the Slack channel and the bot runs a full automated review:

| Files Uploaded | Mode |
|---|---|
| 1 PDF | Full QA/QC review (global + sheet-specific + title block) |
| 2 PDFs | Redline comparison + full QA/QC on revised drawing |

### Review Coverage

- **Global checks** – typos, missing arrows/north arrows/scale bars, font inconsistencies, overlapping text, lineweights, revision clouds, legends, hidden layers, CAD standards
- **Sheet-specific checks** – tailored to detected sheet type:
  - Cover Page
  - Title Block
  - W1001 – Pre-Construction / Existing Conditions
  - W1002 – Proposed System Layout
  - W1101–W110x – Plan & Profile Sheets
  - W1301–W130x – Detail Sheets
- **Redline implementation review** – classifies each markup as Correctly Implemented, Partially Implemented, Not Implemented, or Unclear
- **Unintended change detection** – flags any modifications outside the redline scope

---

## Architecture

```
app.py                        ← Slack bot (Socket Mode, slack-bolt)
config.py                     ← Environment variables & model config
requirements.txt

agents/
  orchestrator.py             ← Coordinates the full multi-agent pipeline
  classifier.py               ← Identifies sheet type (Cover, W1001, etc.)
  global_reviewer.py          ← Global QA/QC checks (all drawings)
  sheet_reviewer.py           ← Sheet-specific + title block checks
  redline_reviewer.py         ← Redline markup comparison (2 PDFs)
  report_builder.py           ← Aggregates findings into report dict

checklist/
  data.py                     ← Full structured QA/QC checklist

utils/
  file_handler.py             ← Slack file download + Anthropic Files API
  slack_formatter.py          ← Block Kit report formatting
```

### Agent Pipeline

```
Slack file upload
       │
       ▼
  Download PDFs from Slack
       │
       ▼
  Upload to Anthropic Files API (reused across all agents)
       │
       ├─ [1 PDF] ──────────────────────────────────────────┐
       │                                                      │
       │   SheetClassifier → identifies W1001/W1002/etc.     │
       │   GlobalReviewer  → 19 global checklist items       │
       │   SheetReviewer   → sheet + title block checklist   │
       │   ReportBuilder   → structured findings dict         │
       │                                                      │
       └─ [2 PDFs] ─────────────────────────────────────────┘
                                                              │
           SheetClassifier (revised drawing)                  │
           RedlineReviewer → markup-by-markup comparison      │
           GlobalReviewer  → on revised drawing               │
           SheetReviewer   → on revised drawing               │
           ReportBuilder   → combined redline + QA report     │
                                                              │
                                                              ▼
                                                    Slack Block Kit report
                                                    (posted in thread)
```

---

## Setup

### 1. Slack App Configuration

1. Create a Slack app at https://api.slack.com/apps
2. Enable **Socket Mode** (Settings → Socket Mode)
3. Add **Bot Token Scopes**: `chat:write`, `files:read`, `channels:history`, `groups:history`, `im:history`, `mpim:history`
4. Subscribe to **Bot Events**: `message.channels`, `message.groups`, `message.im`, `message.mpim`, `file_shared`
5. Install to workspace and copy the tokens

### 2. Environment Variables

```bash
cp .env.example .env
```

Edit `.env`:
```
SLACK_BOT_TOKEN=xoxb-...
SLACK_APP_TOKEN=xapp-...
SLACK_SIGNING_SECRET=...
ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Install & Run

```bash
pip install -r requirements.txt
python app.py
```

---

## Usage

### Single Drawing Review
Upload any Civil 3D drawing PDF to the channel. The bot will:
1. Auto-detect the sheet type from filename and content
2. Apply global QA/QC checks
3. Apply sheet-specific checklist
4. Verify title block
5. Post a structured report in-thread

### Redline Comparison Review
Upload two PDFs (marked-up drawing first, revised drawing second). Include words like `redline`, `compare`, or `revised` in your message to confirm redline mode. The bot will:
1. Identify every redline markup in the first PDF
2. Check each markup against the revised drawing
3. Classify each as Correctly / Partially / Not Implemented / Unclear
4. Flag any unintended changes in the revised drawing
5. Run full QA/QC on the revised drawing

### Help
Send `help` to the bot channel for a quick reference.

---

## Models Used

| Task | Model |
|---|---|
| Sheet classification | `claude-sonnet-4-6` (fast) |
| Global review | `claude-opus-4-7` (thorough) |
| Sheet-specific review | `claude-opus-4-7` (thorough) |
| Redline comparison | `claude-opus-4-7` (thorough) |

Prompt caching is enabled on all large system prompts to reduce latency and cost.

---

## Report Format

Each review generates a Slack Block Kit report with:
- **Summary** – status counts (🟢 Pass / 🔴 Fail / 🟡 Warning / ⚫ N/A)
- **Critical Issues** – all Fail findings surfaced at the top
- **Global Review** – item-by-item findings
- **Sheet-Specific Review** – checklist findings for the detected sheet type
- **Title Block Review** – title block checklist findings
- **Redline Review** – markup-by-markup status (redline mode only)
- **Unintended Changes** – any unrequested modifications (redline mode only)
