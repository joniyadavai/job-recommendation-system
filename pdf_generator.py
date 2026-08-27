"""
pdf_generator.py
Executive PDF Report Generator for AI Job Recommendation & Career Intelligence System.
Generates comprehensive visual reports with styled cards, score badges,
multi-factor diagnostics, skill gap tags, comparison tables, and roadmap recommendations.
"""

import io
from datetime import datetime
from typing import List, Dict, Any, Optional

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and render total page count on footers.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()

        # Header line & subtle watermark
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.75)
        self.line(36, 11 * inch - 36, 8.5 * inch - 36, 11 * inch - 36)

        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(36, 11 * inch - 30, "AI JOB RECOMMENDATION & SKILL GAP ANALYSIS REPORT")
        self.setFont("Helvetica", 8)
        self.drawRightString(8.5 * inch - 36, 11 * inch - 30, "100% CONFIDENTIAL • AI CAREER PRO")

        # Footer line & page numbers
        self.line(36, 40, 8.5 * inch - 36, 40)
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#94A3B8"))
        gen_time = datetime.now().strftime("%B %d, %Y • %H:%M")
        self.drawString(36, 26, f"Generated on {gen_time} • AI Job Match Pro 2.0 Engine")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 36, 26, page_str)

        self.restoreState()


def generate_pdf_report(
    resume_filename: str,
    doc_metadata: Dict[str, Any],
    resume_skills: List[str],
    sorted_results: List[Dict[str, Any]],
    model_name: str = "all-MiniLM-L6-v2",
    semantic_weight: int = 50,
    recommendations: Optional[List[Dict[str, Any]]] = None,
    weights_summary: Optional[str] = None
) -> bytes:
    """
    Builds a smart, beautifully formatted PDF executive report and returns bytes.
    """
    recommendations = recommendations or []
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=46,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    # Custom Brand Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#0F172A')
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor('#475569')
    )

    section_heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=12,
        spaceAfter=5
    )

    card_title_style = ParagraphStyle(
        'CardTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#0F172A')
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#334155')
    )

    chip_matched_style = ParagraphStyle(
        'ChipMatched',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=11,
        textColor=colors.HexColor('#065F46')
    )

    chip_missing_style = ParagraphStyle(
        'ChipMissing',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=11,
        textColor=colors.HexColor('#991B1B')
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white,
        alignment=1
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#1E293B')
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#0F172A')
    )

    story = []

    # 1. Header Banner
    top_match = sorted_results[0] if sorted_results else {}

    header_data = [
        [
            Paragraph("<b>AI CAREER INTELLIGENCE & RECOMMENDATION REPORT</b>", title_style),
            Paragraph("<font color='#0284C7'><b>AI MATCH PRO 2.0</b></font><br/><font color='#64748B' size='7.5'>Multi-Factor Engine</font>", ParagraphStyle('RAlign', parent=styles['Normal'], alignment=2))
        ],
        [
            Paragraph("Comprehensive Hybrid Semantic Matching, Weighted Skill Gap Analysis & Career Roadmap", subtitle_style),
            Paragraph(f"<font color='#64748B' size='8'>Date: {datetime.now().strftime('%B %d, %Y')}</font>", ParagraphStyle('RAlign2', parent=styles['Normal'], alignment=2))
        ]
    ]
    header_table = Table(header_data, colWidths=[5.2 * inch, 2.3 * inch])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0284C7'), spaceBefore=2, spaceAfter=10))

    # 2. Executive Summary & Document Metadata Card
    ocr_tag = "Active (OCR fallback used)" if doc_metadata.get("ocr_used") else "Native Digital Text"
    weights_display = weights_summary or f"{semantic_weight}% Sem • {100-semantic_weight}% Skills"

    meta_content = [
        [
            Paragraph(f"<b>Candidate Resume:</b> {resume_filename}", body_style),
            Paragraph(f"<b>Extracted Skills:</b> {len(resume_skills)} Identified", body_style),
            Paragraph(f"<b>Neural Model:</b> {model_name}", body_style)
        ],
        [
            Paragraph(f"<b>Word Count:</b> {doc_metadata.get('word_count', 0):,} words", body_style),
            Paragraph(f"<b>Extraction Mode:</b> {ocr_tag}", body_style),
            Paragraph(f"<b>Scoring Split:</b> {weights_display}", body_style)
        ]
    ]
    meta_table = Table(meta_content, colWidths=[2.5 * inch, 2.5 * inch, 2.5 * inch])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#E2E8F0')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # 3. TOP RECOMMENDED MATCH HERO BOX
    if top_match:
        matched_chips_text = ", ".join(top_match.get("matched_required", top_match.get("matched_skills", []))[:12]) or "None identified"
        missing_chips_text = ", ".join(top_match.get("missing_required", top_match.get("missing_skills", []))[:8]) or "None (100% matched!)"
        seniority_level = top_match.get("seniority_level", "Mid Level")

        hero_left = [
            Paragraph("<font color='#D97706' size='7.5'><b>★ TOP RECOMMENDED MATCH</b></font>", body_style),
            Paragraph(f"<b>{top_match['title']}</b> <font color='#64748B' size='8.5'>({top_match.get('category', 'Role')} • {seniority_level})</font>", title_style),
            Spacer(1, 3),
            Paragraph(f"<b>Semantic:</b> {top_match['semantic_score']}% &nbsp;|&nbsp; <b>Skills:</b> {top_match['skill_score']}% &nbsp;|&nbsp; <b>Experience:</b> {top_match.get('experience_score', 100)}% &nbsp;|&nbsp; <b>Matched:</b> {top_match.get('matched_count', 0)} / {top_match.get('required_count', 0)}", body_style),
            Spacer(1, 3),
            Paragraph(f"<font color='#065F46'><b>Key Matched Skills:</b></font> {matched_chips_text}", body_style),
            Paragraph(f"<font color='#991B1B'><b>Target Missing Skills:</b></font> {missing_chips_text}", body_style),
        ]

        hero_right = [
            Paragraph(f"<font color='#0284C7' size='24'><b>{top_match['hybrid_score']}%</b></font>", ParagraphStyle('Score', parent=styles['Normal'], alignment=1)),
            Paragraph("<font color='#475569' size='7.5'><b>Overall Compatibility</b></font>", ParagraphStyle('ScoreSub', parent=styles['Normal'], alignment=1))
        ]

        hero_data = [[hero_left, hero_right]]
        hero_table = Table(hero_data, colWidths=[5.6 * inch, 1.9 * inch])
        hero_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F0FDF4')),
            ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#10B981')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(hero_table)
        story.append(Spacer(1, 12))

    # 4. Ranked Job Matches Summary Table
    story.append(Paragraph("<b>1. Ranked Target Roles Summary</b>", section_heading_style))
    story.append(Paragraph("Detailed comparison of evaluated job profiles ranked by multi-factor compatibility score.", subtitle_style))
    story.append(Spacer(1, 5))

    table_rows = [
        [
            Paragraph("<b>#</b>", table_header_style),
            Paragraph("<b>Job Role Title</b>", table_header_style),
            Paragraph("<b>Category</b>", table_header_style),
            Paragraph("<b>Semantic</b>", table_header_style),
            Paragraph("<b>Skills</b>", table_header_style),
            Paragraph("<b>Experience</b>", table_header_style),
            Paragraph("<b>Match (%)</b>", table_header_style),
        ]
    ]

    for idx, role in enumerate(sorted_results[:12]):
        rank_num = str(idx + 1)
        role_title = role["title"]
        category = role.get("category", "-")
        sem_score = f"{role['semantic_score']:.1f}%"
        sk_score = f"{role['skill_score']:.1f}%"
        exp_score = f"{role.get('experience_score', 100):.1f}%"
        hyb_score = f"{role['hybrid_score']:.1f}%"

        cell_style = table_cell_bold if idx < 3 else table_cell_style

        table_rows.append([
            Paragraph(rank_num, ParagraphStyle('C', parent=cell_style, alignment=1)),
            Paragraph(role_title, cell_style),
            Paragraph(category, table_cell_style),
            Paragraph(sem_score, ParagraphStyle('C', parent=table_cell_style, alignment=1)),
            Paragraph(sk_score, ParagraphStyle('C', parent=table_cell_style, alignment=1)),
            Paragraph(exp_score, ParagraphStyle('C', parent=table_cell_style, alignment=1)),
            Paragraph(f"<b>{hyb_score}</b>", ParagraphStyle('C', parent=cell_style, alignment=1)),
        ])

    summary_table = Table(
        table_rows,
        colWidths=[0.35 * inch, 2.3 * inch, 1.5 * inch, 0.8 * inch, 0.85 * inch, 0.85 * inch, 0.85 * inch]
    )

    t_style = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
    ]

    for r_i in range(1, len(table_rows)):
        if r_i % 2 == 0:
            t_style.append(('BACKGROUND', (0, r_i), (-1, r_i), colors.HexColor('#F8FAFC')))
        if r_i == 1:
            t_style.append(('BACKGROUND', (0, r_i), (-1, r_i), colors.HexColor('#ECFDF5')))

    summary_table.setStyle(TableStyle(t_style))
    story.append(summary_table)
    story.append(Spacer(1, 12))

    # 5. Deep-Dive Skill Gap Breakdown for Top Roles
    story.append(KeepTogether([
        Paragraph("<b>2. Target Roles Skill Gap Diagnostics</b>", section_heading_style),
        Paragraph("Granular breakdown of candidate competencies matched versus missing requirements per role.", subtitle_style),
        Spacer(1, 5)
    ]))

    top_roles_to_detail = sorted_results[:5]
    for r in top_roles_to_detail:
        matched_str = ", ".join(r.get("matched_required", r.get("matched_skills", []))) or "None"
        missing_str = ", ".join(r.get("missing_required", r.get("missing_skills", []))) or "All required skills matched!"

        role_card_content = [
            [
                Paragraph(f"<b>{r['title']}</b> &nbsp;<font color='#64748B' size='8'>({r.get('category', '')})</font>", card_title_style),
                Paragraph(f"<font color='#0284C7'><b>Match: {r['hybrid_score']}%</b></font> &nbsp;|&nbsp; <font color='#64748B' size='7.5'>Semantic: {r['semantic_score']}% • Skills: {r['skill_score']}%</font>", ParagraphStyle('RCard', parent=styles['Normal'], alignment=2))
            ],
            [
                Paragraph(f"<font color='#065F46'><b>✓ Matched Skills ({len(r.get('matched_required', []))}):</b></font> {matched_str}", chip_matched_style),
                ""
            ],
            [
                Paragraph(f"<font color='#991B1B'><b>✗ Missing Skills ({len(r.get('missing_required', []))}):</b></font> {missing_str}", chip_missing_style),
                ""
            ]
        ]

        rc_table = Table(role_card_content, colWidths=[4.8 * inch, 2.7 * inch])
        rc_table.setStyle(TableStyle([
            ('SPAN', (0, 1), (1, 1)),
            ('SPAN', (0, 2), (1, 2)),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FFFFFF')),
            ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor('#CBD5E1')),
            ('LINEBELOW', (0, 0), (1, 0), 0.5, colors.HexColor('#E2E8F0')),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(KeepTogether([rc_table, Spacer(1, 5)]))

    # 6. Strategic Career Recommendations (Skills to Learn)
    if recommendations:
        story.append(KeepTogether([
            Spacer(1, 5),
            Paragraph("<b>3. High-Impact Career Recommendations (Skills to Learn)</b>", section_heading_style),
            Paragraph("Prioritized list of technical capabilities missing across your highest-ranked roles:", subtitle_style),
            Spacer(1, 5)
        ]))

        rec_table_data = [
            [
                Paragraph("<b>Priority</b>", table_header_style),
                Paragraph("<b>Recommended Technical Skill</b>", table_header_style),
                Paragraph("<b>Role Frequency</b>", table_header_style),
                Paragraph("<b>Impacted Job Roles</b>", table_header_style),
            ]
        ]

        for p_idx, rec in enumerate(recommendations[:6]):
            roles_str = ", ".join(rec["roles"][:3])
            if len(rec["roles"]) > 3:
                roles_str += f" (+{len(rec['roles']) - 3} more)"

            p_label = "HIGH" if p_idx < 3 else "MEDIUM"
            p_color = "#DC2626" if p_idx < 3 else "#D97706"

            rec_table_data.append([
                Paragraph(f"<font color='{p_color}'><b>{p_label}</b></font>", ParagraphStyle('CP', parent=table_cell_style, alignment=1)),
                Paragraph(f"<b>{rec['skill']}</b>", table_cell_bold),
                Paragraph(f"Needed in {rec['count']} role(s)", ParagraphStyle('CR', parent=table_cell_style, alignment=1)),
                Paragraph(roles_str, table_cell_style),
            ])

        rec_table = Table(rec_table_data, colWidths=[0.9 * inch, 2.1 * inch, 1.4 * inch, 3.1 * inch])
        rec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ]))
        story.append(KeepTogether([rec_table, Spacer(1, 8)]))

    # 7. Candidate Skill Inventory Section
    if resume_skills:
        all_skills_str = " • ".join(resume_skills)
        story.append(KeepTogether([
            Spacer(1, 5),
            Paragraph("<b>4. Extracted Candidate Skills Inventory</b>", section_heading_style),
            Paragraph(f"Total of <b>{len(resume_skills)}</b> technical skills identified from resume text:", subtitle_style),
            Spacer(1, 3),
            Table(
                [[Paragraph(all_skills_str, ParagraphStyle('Inv', parent=body_style, textColor=colors.HexColor('#0369A1')))]],
                colWidths=[7.5 * inch]
            )
        ]))

    # Build the document with two-pass canvas
    doc.build(story, canvasmaker=NumberedCanvas)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
