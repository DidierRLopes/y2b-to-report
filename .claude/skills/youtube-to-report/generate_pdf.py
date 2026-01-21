#!/usr/bin/env python3
"""Generate professional sell-side research report PDF using FPDF2.

Usage:
    python generate_pdf.py report.md --output report.pdf --screenshots ./screenshots/

Dependencies:
    pip install fpdf2 Pillow
"""

import argparse
import os
import re
import sys
from pathlib import Path
from datetime import datetime

from fpdf import FPDF
from PIL import Image as PILImage


class ResearchReport(FPDF):
    """Custom PDF class for research reports."""

    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        """Minimal header - just a thin line."""
        if self.page_no() > 1:
            self.set_draw_color(200, 200, 200)
            self.set_line_width(0.3)
            self.line(10, 10, 200, 10)

    def footer(self):
        """Minimal footer with page number."""
        self.set_y(-15)
        self.set_font('Helvetica', '', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, str(self.page_no()), align='R')


def clean_text(text):
    """Replace Unicode characters with ASCII equivalents."""
    replacements = {
        '—': '-',
        '–': '-',
        '"': '"',
        '"': '"',
        ''': "'",
        ''': "'",
        '•': '-',
        '…': '...',
        '→': '->',
        '←': '<-',
        '≥': '>=',
        '≤': '<=',
        '×': 'x',
        '÷': '/',
        '°': ' degrees',
        '&': 'AND',
        '│': '|',
        '┌': '+',
        '┐': '+',
        '└': '+',
        '┘': '+',
        '─': '-',
        '═': '=',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Remove any remaining non-latin1 characters
    return text.encode('latin-1', 'replace').decode('latin-1')


def get_image_dimensions(img_path, max_width=170, max_height=100):
    """Calculate image dimensions maintaining aspect ratio."""
    try:
        with PILImage.open(img_path) as img:
            orig_w, orig_h = img.size
        ratio = min(max_width / orig_w, max_height / orig_h)
        return orig_w * ratio, orig_h * ratio
    except:
        return max_width, max_height * 0.6


def generate_pdf(markdown_path, output_path, screenshots_dir):
    """Generate PDF from markdown."""

    with open(markdown_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Extract metadata
    title_match = re.search(r'MOMENTUM CRASHES[^\n]*', md_content)
    title = re.sub(r'[═─]', '', title_match.group(0)).strip() if title_match else "Research Report"
    title = clean_text(title)

    source_match = re.search(r'Source:\s*([^\n]+)', md_content)
    source = source_match.group(1).strip() if source_match else "Video Analysis"
    source = clean_text(source)

    date_match = re.search(r'Date:\s*(\d{4}-\d{2}-\d{2})', md_content)
    date = date_match.group(1) if date_match else datetime.now().strftime('%Y-%m-%d')

    url_match = re.search(r'https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+', md_content)
    video_url = url_match.group(0) if url_match else None

    # Create PDF
    pdf = ResearchReport()
    pdf.set_margins(10, 10, 13)  # Left, top, right margins

    # Page 1: Title header (compact) - Executive Brief will follow on same page
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 18)
    pdf.ln(8)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(0, 7, title, align='C')
    pdf.ln(4)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 5, f"{source}  |  {date}  |  Claude AI Research", align='C', new_x="LMARGIN", new_y="NEXT")
    if video_url:
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 5, "Watch Original Video", align='C', link=video_url, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(pdf.l_margin, pdf.get_y(), 210 - pdf.r_margin, pdf.get_y())
    pdf.ln(4)

    # Parse content - clean text first
    md_content = clean_text(md_content)
    lines = md_content.split('\n')
    i = 0
    current_section = None
    in_takeaways = False
    seen_first_section = False

    while i < len(lines):
        line = lines[i].strip()

        # Skip decorative lines
        if re.match(r'^[═─┌┐└┘│┬┴├┤\s]+$', line) or not line:
            i += 1
            continue

        # Skip title-like lines before first real section (they're on the cover page)
        if not seen_first_section and line.isupper() and len(line) > 10:
            # Check if this is the first real section
            if 'EXECUTIVE' in line or 'DETAILED' in line or 'DATA' in line or 'CONCLUSION' in line:
                seen_first_section = True
            else:
                # Skip this title line
                i += 1
                continue

        # Major section headers (ALL CAPS)
        if line.isupper() and len(line) > 3 and not line.startswith('•'):
            section_name = re.sub(r'[═─┌┐└┘│]+', '', line).strip()
            if section_name:
                # Skip container sections entirely (no header, no page break)
                skip_sections = ['DETAILED ANALYSIS', 'THE AI TRANSFORMATION', 'DATA & EVIDENCE',
                                'DATA AND EVIDENCE']
                if any(m in section_name.upper() for m in skip_sections):
                    i += 1
                    continue

                # Conclusion section - add page break, keep all content together
                if 'CONCLUSION' in section_name.upper():
                    pdf.add_page()
                    in_conclusion = True

                # Executive Brief - no page break (follows title on page 1)
                # Just render the header
                pdf.set_font('Helvetica', 'B', 14)
                pdf.set_text_color(0, 0, 0)
                pdf.ln(3)
                pdf.cell(0, 7, section_name, new_x="LMARGIN", new_y="NEXT")
                pdf.ln(2)

                current_section = section_name
                in_takeaways = 'TAKEAWAY' in section_name.upper()
            i += 1
            continue

        # Subsection headers - SECTION gets page break, others don't
        if line.startswith('SECTION') or (': ' in line and line.split(':')[0].isupper() and len(line.split(':')[0]) < 25):
            if line.startswith('SECTION'):
                pdf.add_page()
            else:
                pdf.ln(4)
            pdf.set_font('Helvetica', 'B', 12)
            pdf.set_text_color(0, 0, 0)
            pdf.cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
            i += 1
            continue

        # Skip metadata lines on content pages
        if line.startswith('Date:') or line.startswith('Source:') or line.startswith('Analyst:'):
            i += 1
            continue

        # Images
        img_match = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', line)
        if img_match:
            caption = img_match.group(1)
            img_path = img_match.group(2)

            if img_path.startswith('./'):
                img_path = img_path[2:]
            full_path = os.path.join(screenshots_dir, os.path.basename(img_path))

            if not os.path.exists(full_path):
                alt_path = os.path.join(os.path.dirname(screenshots_dir), img_path)
                if os.path.exists(alt_path):
                    full_path = alt_path

            if os.path.exists(full_path):
                try:
                    w, h = get_image_dimensions(full_path)
                    x = (210 - w) / 2  # Center image
                    pdf.ln(3)
                    pdf.image(full_path, x=x, w=w)
                    if caption:
                        pdf.set_x(pdf.l_margin)
                        pdf.set_font('Helvetica', 'I', 9)
                        pdf.set_text_color(100, 100, 100)
                        pdf.multi_cell(190, 4, caption, align='C')
                    pdf.ln(2)
                except Exception as e:
                    print(f"Warning: Could not load image {full_path}: {e}")
            i += 1
            continue

        # Caption line (*text*)
        if line.startswith('*') and line.endswith('*') and len(line) > 2:
            caption_text = line.strip('*').strip()
            pdf.set_x(pdf.l_margin)
            pdf.set_font('Helvetica', 'I', 9)
            pdf.set_text_color(100, 100, 100)
            pdf.multi_cell(190, 4, caption_text, align='C')
            pdf.ln(1)
            i += 1
            continue

        # Bullet points
        if line.startswith('•') or (line.startswith('-') and not line.startswith('---')) or line.startswith('* '):
            bullet_text = re.sub(r'^[•\-\*]\s*', '', line)
            if in_takeaways:
                pdf.set_font('Helvetica', 'B', 10)
            else:
                pdf.set_font('Helvetica', '', 10)
            pdf.set_text_color(30, 30, 30)
            pdf.set_x(pdf.l_margin + 10)
            pdf.multi_cell(185, 4.5, f"-  {bullet_text}", align='L')
            i += 1
            continue

        # Numbered items
        num_match = re.match(r'^(\d+)\.\s+(.+)$', line)
        if num_match:
            num, text = num_match.groups()
            pdf.set_font('Helvetica', '', 10)
            pdf.set_text_color(30, 30, 30)
            pdf.set_x(pdf.l_margin + 10)
            pdf.multi_cell(185, 4.5, f"{num}.  {text}", align='L')
            i += 1
            continue

        # Quotes
        if line.startswith('"'):
            pdf.set_x(pdf.l_margin + 10)
            pdf.set_font('Helvetica', 'I', 10)
            pdf.set_text_color(80, 80, 80)
            pdf.multi_cell(175, 4.5, line, align='J')
            pdf.ln(1)
            i += 1
            continue

        # Video timestamp references
        if '[See video' in line or '*[See video' in line:
            ref_text = re.sub(r'[\*\[\]]', '', line)
            pdf.set_font('Helvetica', 'I', 9)
            pdf.set_text_color(0, 102, 204)
            ts_match = re.search(r'at (\d+:\d+)', ref_text)
            if ts_match and video_url:
                timestamp = ts_match.group(1)
                parts = timestamp.split(':')
                seconds = int(parts[0]) * 60 + int(parts[1])
                link = f"{video_url}&t={seconds}s"
                pdf.cell(0, 4, ref_text, align='C', link=link, new_x="LMARGIN", new_y="NEXT")
            else:
                pdf.cell(0, 4, ref_text, align='C', new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
            i += 1
            continue

        # Data table rows - collect full table and render professionally
        if '|' in line and not line.startswith('!'):
            # Collect all table rows
            table_rows = []
            j = i
            while j < len(lines):
                tline = lines[j].strip()
                if '|' in tline and not tline.startswith('!'):
                    cells = [c.strip() for c in tline.split('|') if c.strip()]
                    if cells and not all(c.replace('-', '').replace('=', '').replace('+', '') == '' for c in cells):
                        table_rows.append(cells)
                    j += 1
                elif re.match(r'^[\-\=\+]+$', tline):
                    j += 1  # Skip separator lines
                else:
                    break

            if table_rows:
                # Calculate column widths
                num_cols = max(len(row) for row in table_rows)
                available_width = 210 - pdf.l_margin - pdf.r_margin
                col_width = available_width / num_cols if num_cols > 0 else available_width

                # For 2-column tables, use 60/40 split
                if num_cols == 2:
                    col_widths = [available_width * 0.6, available_width * 0.4]
                else:
                    col_widths = [col_width] * num_cols

                row_height = 7
                pdf.ln(3)

                for row_idx, row in enumerate(table_rows):
                    # Header row styling (first row)
                    if row_idx == 0 and len(table_rows) > 1:
                        pdf.set_fill_color(50, 50, 60)
                        pdf.set_text_color(255, 255, 255)
                        pdf.set_font('Helvetica', 'B', 9)
                        fill = True
                    else:
                        # Alternating row colors
                        if row_idx % 2 == 1:
                            pdf.set_fill_color(245, 245, 250)
                        else:
                            pdf.set_fill_color(255, 255, 255)
                        pdf.set_text_color(30, 30, 30)
                        pdf.set_font('Helvetica', '', 9)
                        fill = True

                    pdf.set_x(pdf.l_margin)
                    for col_idx, cell in enumerate(row):
                        if col_idx < len(col_widths):
                            w = col_widths[col_idx]
                            # Right-align numbers, left-align text
                            if col_idx == len(row) - 1 and any(c.isdigit() for c in cell):
                                align = 'R'
                            else:
                                align = 'L'
                            pdf.cell(w, row_height, cell[:50], border=0, align=align, fill=fill)
                    pdf.ln(row_height)

                # Draw bottom border
                pdf.set_draw_color(200, 200, 200)
                pdf.set_line_width(0.3)
                pdf.line(pdf.l_margin, pdf.get_y(), 210 - pdf.r_margin, pdf.get_y())
                pdf.ln(3)

                i = j
                continue

            i += 1
            continue

        # Labels
        if line in ['Key Points:', 'Analysis:', 'Notable Quote:']:
            pdf.ln(2)
            pdf.set_font('Helvetica', 'B', 10)
            pdf.set_text_color(30, 30, 30)
            pdf.cell(0, 5, line, new_x="LMARGIN", new_y="NEXT")
            i += 1
            continue

        # Regular paragraph - JUSTIFIED
        # Collect consecutive lines into a single paragraph for proper justification
        if len(line) > 10 and not line.startswith('|') and '---' not in line:
            alpha_count = sum(1 for c in line if c.isalpha())
            if alpha_count > 5:
                # Collect this and following lines into one paragraph
                paragraph_lines = [line]
                j = i + 1
                while j < len(lines):
                    next_line = lines[j].strip()
                    # Stop if we hit a blank line, header, bullet, or special content
                    if (not next_line or
                        next_line.isupper() or
                        next_line.startswith('-') or
                        next_line.startswith('•') or
                        next_line.startswith('*') or
                        next_line.startswith('!') or
                        next_line.startswith('[') or
                        next_line.startswith('"') or
                        re.match(r'^\d+\.', next_line) or
                        re.match(r'^[═─┌┐└┘│┬┴├┤\s]+$', next_line) or
                        ':' in next_line and next_line.split(':')[0].isupper()):
                        break
                    # Check if it's regular text
                    next_alpha = sum(1 for c in next_line if c.isalpha())
                    if next_alpha > 5 and len(next_line) > 10:
                        paragraph_lines.append(next_line)
                        j += 1
                    else:
                        break

                # Join lines into single paragraph
                full_paragraph = ' '.join(paragraph_lines)
                try:
                    pdf.set_x(pdf.l_margin)
                    pdf.set_font('Helvetica', '', 10)
                    pdf.set_text_color(30, 30, 30)
                    pdf.multi_cell(0, 4.5, full_paragraph, align='J')
                    pdf.ln(1)
                except Exception as e:
                    print(f"Warning: Could not render paragraph: {full_paragraph[:50]}... Error: {e}")

                # Skip the lines we already processed
                i = j
                continue

        i += 1

    pdf.output(output_path)
    print(f"PDF generated: {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description='Generate professional PDF report')
    parser.add_argument('markdown', help='Path to markdown file')
    parser.add_argument('--output', '-o', default=None, help='Output PDF path')
    parser.add_argument('--screenshots', '-s', default='./screenshots', help='Screenshots directory')

    args = parser.parse_args()

    md_path = Path(args.markdown)
    if not md_path.exists():
        print(f"Error: File not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    output_path = args.output or md_path.with_suffix('.pdf')
    generate_pdf(str(md_path), str(output_path), str(args.screenshots))


if __name__ == '__main__':
    main()
