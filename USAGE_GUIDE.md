# How to Use the Drawing QA/QC Reviewer on Claude.ai

No installation. No code. Works entirely in your browser.

---

## One-Time Setup (5 minutes)

### 1. Open Claude Projects
Go to **claude.ai** → click **Projects** in the left sidebar → **New Project**

Name it something like: `Civil 3D Drawing QA/QC Reviewer`

### 2. Add the Project Instructions
Inside your new project, click **Edit project instructions** (or the pencil icon).

Open the file `claude_project_instructions.md` from this repo, copy the entire contents, and paste it into the instructions field. Save.

That's it. The project is now configured as a dedicated QA/QC reviewer.

---

## Reviewing a Drawing (Single PDF)

1. Open your project on claude.ai
2. Start a new conversation
3. Click the **paperclip / attachment icon** and upload your drawing PDF
4. Send a message like:

   > Please review this drawing.

   Or just upload the file — Claude will start reviewing automatically.

Claude will:
- Detect the sheet type (W1001, W1002, W1101, W1301, Cover, etc.)
- Check every item in the global checklist
- Check every item in the sheet-specific checklist
- Check the title block
- Output a full markdown report with Pass / Fail / Warning / N/A for every item

---

## Redline Comparison Review (Two PDFs)

1. Open your project on claude.ai
2. Start a new conversation
3. Upload **both PDFs** — the marked-up drawing first, the revised drawing second
4. Send a message like:

   > First file is the redlined drawing, second is the revised version. Please run a redline comparison review.

Claude will:
- Read every markup/cloud/annotation in the first drawing
- Check if each was implemented in the revised drawing
- Classify each markup: Correctly Implemented / Partially Implemented / Not Implemented / Unclear
- Flag any unintended changes in the revised drawing (changes not in the redlines)
- Run full QA/QC on the revised drawing
- Output a combined report

---

## Tips

### Getting better results
- Upload the **highest quality PDF** you can export from Civil 3D (not a scanned photo)
- If the drawing has multiple sheets, export each sheet as a separate PDF and review one at a time
- For redlines: annotate PDFs digitally (Bluebeam, Adobe Acrobat) rather than scanned paper markups — Claude reads digital annotations more accurately

### Asking follow-up questions
After the initial report, you can ask:
- *"Focus on the profile section only and describe what you see"*
- *"Is the north arrow present and correct?"*
- *"List all text that appears to be overlapping"*
- *"What is the drawing number shown in the title block?"*

### Saving reports
- Copy the report markdown and paste it into Word / Notion / your QA system
- Or use your browser's print-to-PDF to save the Claude chat as a PDF

### Multiple drawings in one session
You can upload multiple PDFs in the same conversation for batch review. Start each upload with a message like:
> Now review this second drawing.

---

## What Claude Can and Cannot See in a PDF

| Can see | Cannot see |
|---|---|
| All visible text and labels | Layer states (on/off/frozen) |
| Symbols, linework, annotations | Which objects are on which layer |
| Title block content | Xref attachment status |
| Redline clouds and markups | Plot style assignments |
| Scale bars, north arrows | File path metadata |
| Drawing content and geometry | Civil 3D object properties |

For items Claude cannot verify from the plotted PDF, it will mark them ➖ N/A and explain why.

---

## Checklist Coverage

| Category | Items covered |
|---|---|
| Global (all sheets) | 19 checks |
| Cover Page | 3 review items + 6 additional checks |
| Title Block (all sheets) | 8 review items + 7 additional checks |
| W1001 Existing Conditions | 11 review items + 7 additional checks |
| W1002 Proposed Layout | 13 review items + 7 additional checks |
| W1101 Plan & Profile | 9 review items + 12 additional checks |
| W1301 Detail Sheets | 6 review items + 9 additional checks |
| Redline Implementation | Markup-by-markup classification |
| Unintended Change Detection | 16 change types monitored |
