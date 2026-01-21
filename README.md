# YouTube to Sell-Side Research Report

Transform YouTube video content into professional sell-side research reports with a single command.

## What It Does

This Claude Code skill automatically:

1. **Extracts transcripts** from YouTube videos (via browser or yt-dlp)
2. **Captures screenshots** at key timestamps (charts, data, visuals)
3. **Analyzes content** to identify themes, data points, and insights
4. **Generates a professional PDF report** with:
   - Executive brief with key takeaways
   - Section-by-section analysis
   - Embedded screenshots with captions
   - Data tables with professional styling
   - Conclusion with outlook and questions to monitor
   - Source attribution and video links

## Example Output

**Input**: A 30-minute YouTube video about market analysis

**Output**: A 9-page professional PDF report including:
- Page 1: Title + Executive Brief + Bottom Line
- Pages 2-8: Detailed sections (one per page)
- Page 9: Conclusion + Outlook + Source Info

## Quick Start

```bash
# Just provide a YouTube URL to Claude Code
"Create a report from this video: https://www.youtube.com/watch?v=..."
```

Claude will handle the rest - transcript extraction, screenshot capture, analysis, and PDF generation.

## Output Files

```
output/
├── screenshots/
│   ├── screenshot-01-topic.png
│   ├── screenshot-02-topic.png
│   └── ...
├── report-name.md          # Markdown source
└── report-name.pdf         # Professional PDF
```

## PDF Features

- Fully justified text spanning page width
- Professional table styling (dark headers, alternating rows)
- Embedded images with captions
- Clickable video timestamp links
- Clean typography with proper heading hierarchy
- Automatic page breaks between sections

## Requirements

```bash
pip install fpdf2 Pillow
```

## Skill Location

```
.claude/skills/youtube-to-report.md      # Full skill documentation
.claude/skills/youtube-to-report/
├── generate_pdf.py                       # PDF generator
├── parse_vtt.py                          # VTT subtitle parser
└── utils.py                              # Utilities
```

## License

MIT
