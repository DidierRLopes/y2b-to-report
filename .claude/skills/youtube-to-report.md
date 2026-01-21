# YouTube to Sell-Side Research Report Skill

## Purpose
Transform YouTube video content into professional sell-side research reports with consistent styling, extracted insights, and relevant visual screenshots. Designed for weekly recurring reports.

---

## Quick Start

```bash
# 1. User provides YouTube URL
# 2. Extract transcript (browser method is most reliable)
# 3. Capture 3-6 screenshots at key timestamps
# 4. Generate markdown report
# 5. Convert to PDF

python .claude/skills/youtube-to-report/generate_pdf.py \
    output/report.md \
    --output output/report.pdf \
    --screenshots output/screenshots/
```

---

## Workflow Overview

### Step 1: Setup Output Directory
```bash
mkdir -p output/screenshots
```

### Step 2: Transcript Extraction

**RECOMMENDED: Browser-based extraction (most reliable)**

yt-dlp often fails with "Sign in to confirm you're not a bot" errors. The browser-based method is more reliable:

1. Navigate to the YouTube video using `mcp__claude-in-chrome__navigate`
2. Take a screenshot to confirm the page loaded
3. Extract transcript using JavaScript:

```javascript
// Click "...more" to expand description, then find transcript button
// OR access transcript panel directly:

// Method: Extract from YouTube's transcript panel
const transcriptButton = document.querySelector('button[aria-label="Show transcript"]');
if (transcriptButton) transcriptButton.click();

// Wait for panel to load, then extract:
const segments = Array.from(document.querySelectorAll('ytd-transcript-segment-renderer'))
  .map(seg => ({
    timestamp: seg.querySelector('.segment-timestamp')?.textContent?.trim(),
    text: seg.querySelector('.segment-text')?.textContent?.trim()
  }));
```

**ALTERNATIVE: yt-dlp (may require authentication)**
```bash
yt-dlp --write-auto-sub --sub-langs "en" --skip-download -o "output/%(title)s.%(ext)s" "<youtube_url>"
python .claude/skills/youtube-to-report/parse_vtt.py output/*.vtt --output-dir ./output/
```

### Step 3: Content Analysis

After extracting the transcript:
1. Read through the full transcript
2. Identify 4-7 major themes/sections
3. Extract key statistics, data points, and quotes
4. Map important visual moments to timestamps for screenshots
5. Note the video's main argument and conclusions

**What to look for:**
- Opening thesis/main argument
- Key data points and statistics
- Charts, graphs, or visual demonstrations
- Expert quotes or notable statements
- Predictions or actionable insights
- Conclusion/summary points

### Step 4: Screenshot Capture

**Process for each screenshot:**

1. Navigate to the YouTube video (if not already there)
2. Set the video to the target timestamp using JavaScript:
```javascript
const video = document.querySelector('video');
video.currentTime = 123; // seconds
video.pause();
```

3. Use the `mcp__claude-in-chrome__computer` tool with `action: "zoom"` to capture a specific region:
```json
{
  "action": "zoom",
  "region": [x0, y0, x1, y1],
  "tabId": <tab_id>
}
```

4. The zoom tool returns an image - save it to `output/screenshots/screenshot-XX-description.png`

**Screenshot naming convention:**
- `screenshot-01-spx-weekly.png`
- `screenshot-02-momentum-chart.png`
- `screenshot-03-data-table.png`
- etc.

**Screenshot priorities (in order):**
1. Data visualizations (charts, graphs)
2. Diagrams and frameworks
3. Key data tables
4. Notable quotes on screen
5. Title/intro slides

**Avoid:**
- Talking head shots without visual context
- Blurry or low-quality frames
- Redundant screenshots of similar content

### Step 5: Report Assembly

Create a markdown file following the template structure below. Key rules:
- Use the exact header formatting (═ for major, ─ for minor)
- Place screenshots inline where they support the narrative
- Include timestamps for video references
- Always include source metadata at the end

### Step 6: PDF Generation

**Use the FPDF2-based generator (produces professional results):**

```bash
python .claude/skills/youtube-to-report/generate_pdf.py \
    output/report.md \
    --output output/report.pdf \
    --screenshots output/screenshots/
```

**DO NOT USE:**
- `weasyprint` - produces poorly formatted output
- `pandoc --pdf-engine=pdflatex` - has rendering issues
- `reportlab` - text justification doesn't work properly
- Basic HTML-to-PDF converters - lack professional styling

**PDF Features:**
- **Page 1**: Compact title header + Executive Brief + Key Takeaways + Bottom Line (all together)
- **Middle pages**: Each SECTION on its own page (1-2 pages of content)
- **Last page**: Conclusion with Summary + Outlook + Key Questions + Source Info (all together)
- No container headers (DETAILED ANALYSIS, THE AI TRANSFORMATION are skipped)
- Minimal headers (thin line) and footers with page numbers
- **Fully justified text** spanning the entire page width
- **Tight line spacing** (4.5pt leading for body text)
- **Proper heading hierarchy** (14pt major sections, 11pt subsections)
- Centered images with italic captions
- **Professional table styling** with dark header row, alternating row colors
- Clickable video timestamp links
- Margins: 10mm left, 13mm right for optimal text width

---

## Report Template Structure

### Page 1: Cover & Executive Brief

```
═══════════════════════════════════════════════════════════════════════════════
                    [REPORT TITLE IN CAPS]
═══════════════════════════════════════════════════════════════════════════════

Date: YYYY-MM-DD
Source: [Channel Name] | [Duration] | [View Count] views
Analyst: Claude AI Research

───────────────────────────────────────────────────────────────────────────────
                              EXECUTIVE BRIEF
───────────────────────────────────────────────────────────────────────────────

KEY TAKEAWAYS
─────────────
• [Most important insight - lead with the headline]
• [Second key point with specific data if available]
• [Third key point]
• [Fourth key point]
• [Fifth key point]

BOTTOM LINE
───────────
[2-3 sentence summary of the core message. What is the main thesis? Why does
it matter? What should the reader do with this information?]
```

### Pages 2-4: Detailed Analysis

```
═══════════════════════════════════════════════════════════════════════════════
                           DETAILED ANALYSIS
═══════════════════════════════════════════════════════════════════════════════

SECTION 1: [Primary Theme/Topic]
───────────────────────────────────

[Opening context paragraph - 2-3 sentences setting the stage for this section]

Key Points:
• [Point with supporting detail or data]
• [Point with supporting detail or data]
• [Point with supporting detail or data]

![Figure 1: Descriptive title](./screenshots/screenshot-01-topic.png)
*Caption explaining what the visual shows and why it matters*

Analysis:
[1-2 paragraphs of deeper analysis. Connect the dots. Explain implications.
What does this mean for the broader thesis?]

───────────────────────────────────────────────────────────────────────────────

SECTION 2: [Secondary Theme/Topic]
──────────────────────────────────

[Continue with same structure...]
```

### Data & Evidence Section

```
═══════════════════════════════════════════════════════════════════════════════
                         DATA & EVIDENCE
═══════════════════════════════════════════════════════════════════════════════

QUANTITATIVE HIGHLIGHTS
───────────────────────
┌─────────────────────────────────────────────────────────────────────────────┐
│  [Metric Name]               │  [Value/Change]                              │
│  [Metric Name]               │  [Value/Change]                              │
│  [Metric Name]               │  [Value/Change]                              │
│  [Metric Name]               │  [Value/Change]                              │
└─────────────────────────────────────────────────────────────────────────────┘

[Additional sections as needed...]
```

### Final Page: Conclusion & Outlook

```
═══════════════════════════════════════════════════════════════════════════════
                       CONCLUSION & OUTLOOK
═══════════════════════════════════════════════════════════════════════════════

SUMMARY
───────
[2-3 paragraph synthesis. Bring together all the threads. What is the big
picture? What are the key implications?]

OUTLOOK
───────
[Forward-looking statements. What to watch for. Predictions from the video.]

KEY QUESTIONS TO MONITOR
────────────────────────
1. [Open question raised by the content]
2. [Open question raised by the content]
3. [Open question raised by the content]

───────────────────────────────────────────────────────────────────────────────

SOURCE INFORMATION
──────────────────
Video: [Full Title]
Channel: [Channel Name]
URL: [YouTube URL]
Duration: [HH:MM:SS]
Published: [Date]
Views: [Count]

Report Generated: [YYYY-MM-DD]

═══════════════════════════════════════════════════════════════════════════════
```

---

## Styling Guidelines

### Typography & Formatting
- **Major headers**: ALL CAPS with `═══` borders
- **Section headers**: ALL CAPS with `───` underline
- **Subsection headers**: Title Case, no underline
- **Body text**: Normal case, concise sentences
- **Bullet points**: Use `•` character, keep items to 1-2 lines
- **Data values**: Bold or highlight key numbers

### Visual Hierarchy
1. Major Section Dividers: `═══════════════════════════════════════`
2. Sub-section Dividers: `───────────────────────────────────────`
3. Data table borders: `┌─────┐ │ │ └─────┘`

### Content Principles
- **Brevity**: Bullet points over paragraphs where possible
- **Specificity**: Include exact numbers, percentages, dates
- **Attribution**: Cite the speaker for direct quotes
- **Objectivity**: Note when something is opinion vs. fact
- **Actionability**: Explain why information matters

### Screenshot Integration
- Place screenshots inline, NOT as appendices
- Every screenshot needs a caption
- Size images to ~80% page width
- Caption format: `*Description of what the visual shows*`

---

## Included Scripts

Location: `.claude/skills/youtube-to-report/`

| Script | Purpose |
|--------|---------|
| `generate_pdf.py` | **PRIMARY** - Creates professional PDF using FPDF2 |
| `parse_vtt.py` | Parses VTT subtitle files (for yt-dlp workflow) |
| `utils.py` | Timestamp parsing utilities |

### Dependencies

```bash
# Required for PDF generation
pip install fpdf2 Pillow

# Optional for yt-dlp transcript extraction
brew install yt-dlp
# or: pip install yt-dlp
```

---

## PDF Generation Technical Details

### Why FPDF2 (not ReportLab)
- ReportLab's `TA_JUSTIFY` alignment doesn't work reliably
- FPDF2's `align='J'` produces proper justified text
- Simpler API for common operations

### Critical Implementation Details

**Text Justification:**
- Consecutive text lines MUST be combined into single paragraphs
- Each line rendered separately = ragged right edge (last line of paragraph is always left-aligned)
- Use a loop to collect lines until hitting a header, bullet, or blank line

**Margins:**
- Left: 10mm, Right: 13mm, Top: 10mm
- Use `pdf.set_margins(10, 10, 13)`
- Use `multi_cell(0, ...)` for auto-width to right margin

**Line Spacing:**
- Body text: 4.5pt leading with `multi_cell(0, 4.5, text, align='J')`
- Paragraph spacing: `pdf.ln(1)` after each paragraph

**Heading Hierarchy:**
- Major sections (EXECUTIVE BRIEF, etc.): 14pt Helvetica Bold
- Subsections (SECTION 1:, etc.): 11pt Helvetica Bold
- Body text: 10pt Helvetica

**Page Break Logic:**
- Page 1: Title + Executive Brief (no page break, flows together)
- `SECTION X:` headers always trigger a new page
- Container sections (DETAILED ANALYSIS, THE AI TRANSFORMATION, DATA & EVIDENCE) are completely skipped
- CONCLUSION & OUTLOOK triggers a page break and keeps all conclusion content together

**Table Styling:**
- Header row: Dark background (#32323C), white text, 9pt bold
- Data rows: Alternating #F5F5FA and white backgrounds
- Values column: Right-aligned
- Labels column: Left-aligned (60% width)
- Bottom border: Light gray line

**Unicode Handling:**
- FPDF2 uses latin-1 encoding by default
- Replace Unicode characters with ASCII equivalents:
  - `•` → `-`, `—` → `-`, `│` → `|`, `═` → `=`
- Use `text.encode('latin-1', 'replace').decode('latin-1')` as fallback

**Image Handling:**
- Calculate dimensions maintaining aspect ratio
- Max width: 170mm, max height: 100mm
- Center with: `x = (210 - width) / 2`
- Caption: 9pt italic, centered below image

---

## Error Handling

| Issue | Resolution |
|-------|------------|
| yt-dlp "Sign in to confirm" error | Use browser-based transcript extraction (recommended) |
| Browser extension not connected | User runs `/chrome` command to connect |
| No transcript available | Extract from video description, comments, or inform user |
| Video too long (>2hrs) | Ask user to specify sections of interest |
| Video private/unavailable | Report error, request new URL |
| Screenshots not loading in PDF | Check file paths are relative to markdown location |
| PDF formatting issues | Use `generate_pdf.py`, not weasyprint/pandoc |
| Text not justified (ragged right) | Ensure consecutive lines are combined into paragraphs |
| "Not enough horizontal space" error | Reset x position with `pdf.set_x(pdf.l_margin)` before multi_cell |
| Unicode encoding errors | Add characters to `clean_text()` replacements dict |
| Tables showing "?" characters | Ensure `│` → `|` replacement in clean_text() |
| fonttools architecture mismatch | `pip uninstall fonttools -y && pip install fonttools --no-cache-dir` |

---

## File Organization

```
y2b-to-report/
├── .claude/
│   └── skills/
│       └── youtube-to-report/
│           ├── generate_pdf.py    # PDF generator
│           ├── parse_vtt.py       # VTT parser
│           └── utils.py           # Utilities
└── output/
    ├── screenshots/
    │   ├── screenshot-01-topic.png
    │   ├── screenshot-02-topic.png
    │   └── ...
    ├── report-name.md             # Markdown source
    └── report-name.pdf            # Final PDF output
```

---

## Example Session

**User:** "Create a report from this video: https://www.youtube.com/watch?v=jrxbySk-LgM"

**Claude will:**
1. Create output directories: `mkdir -p output/screenshots`
2. Navigate to YouTube video in browser
3. Extract transcript via JavaScript (browser method)
4. Analyze transcript to identify 5-7 key themes
5. Identify 4-6 timestamps for screenshots
6. Capture screenshots using zoom tool at each timestamp
7. Generate markdown report following template
8. Convert to PDF: `python generate_pdf.py output/report.md --output output/report.pdf --screenshots output/screenshots/`
9. Open PDF for user review

**Output files:**
- `output/report-name.md` - Markdown source
- `output/report-name.pdf` - Professional PDF report
- `output/screenshots/*.png` - Captured screenshots

---

## Tips for Better Reports

1. **Start with the transcript** - Read it fully before planning sections
2. **Lead with insights** - Most important takeaways go in Executive Brief
3. **Be specific** - "S&P 500 up 3.73%" not "market performed well"
4. **Use screenshots strategically** - Only capture charts/data that add value
5. **Keep sections balanced** - Each section should have similar depth
6. **End with forward-looking content** - What to watch for next
7. **Always include source metadata** - URL, channel, date, duration
