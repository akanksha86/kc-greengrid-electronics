import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def create_unstructured_docs():
    # Create the output folder
    os.makedirs("unstructured_docs", exist_ok=True)
    
    pdf_path = "unstructured_docs/commercial_accounts_security_policy.pdf"
    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                            rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        spaceAfter=15,
        textColor=colors.HexColor('#1b365d')  # Premium Navy Blue
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        spaceBefore=15,
        spaceAfter=8,
        textColor=colors.HexColor('#202124')
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        spaceAfter=8,
        textColor=colors.HexColor('#3c4043')
    )
    
    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=10.5,
        textColor=colors.white
    )
    
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=10.5,
        textColor=colors.HexColor('#3c4043')
    )

    story = []
    
    # Title
    story.append(Paragraph("Data Governance Policy: Commercial Customer Accounts", title_style))
    story.append(Spacer(1, 8))
    
    # 1. Overview Section
    story.append(Paragraph("1. Purpose & Scope", section_style))
    story.append(Paragraph(
        "This policy specifies security specifications, metadata definitions, and compliance classifications "
        "for the commercial accounts tables (`commercial_accounts`). These datasets house crucial transactional customer "
        "profiles, sensitive point-of-contact data, and power grid turbine associations. Accurate field descriptions "
        "and glossary mappings are critical to maintaining strict GDPR compliance and enabling compliant AI agent operations.",
        body_style
    ))
    
    # 2. Column Specifications
    story.append(Paragraph("2. Field Definitions & Business Glossary Mapping", section_style))
    story.append(Paragraph(
        "The following table defines the commercial account schema, business metadata descriptions, and direct "
        "mappings to the enterprise **GreenGrid Business Glossary** terms to enable automated catalog tagging:",
        body_style
    ))
    
    # Table data
    data = [
        [
            Paragraph("Column Name", table_header_style),
            Paragraph("Data Type", table_header_style),
            Paragraph("Business Metadata Description", table_header_style),
            Paragraph("Glossary Mapping Reference", table_header_style)
        ],
        [
            Paragraph("account_id", table_cell_style),
            Paragraph("STRING", table_cell_style),
            Paragraph("Primary key. Unique system identifier (UUID) assigned to each enterprise customer account.", table_cell_style),
            Paragraph("None", table_cell_style)
        ],
        [
            Paragraph("company_name", table_cell_style),
            Paragraph("STRING", table_cell_style),
            Paragraph("The registered commercial name of the enterprise customer purchasing energy allocation.", table_cell_style),
            Paragraph("None", table_cell_style)
        ],
        [
            Paragraph("contact_email", table_cell_style),
            Paragraph("STRING", table_cell_style),
            Paragraph("The official operations email address for the primary customer contact. Designates direct communication details.", table_cell_style),
            Paragraph("<b>pii-restricted-contact</b>", table_cell_style)
        ],
        [
            Paragraph("contact_phone", table_cell_style),
            Paragraph("STRING", table_cell_style),
            Paragraph("The primary mobile or operational telephone number for the account contact. Designates telephone access details.", table_cell_style),
            Paragraph("<b>pii-restricted-contact</b>", table_cell_style)
        ],
        [
            Paragraph("assigned_trb_id", table_cell_style),
            Paragraph("STRING", table_cell_style),
            Paragraph("Foreign key mapping the customer account to their assigned wind turbine allocation (e.g., TRB-SWE-003).", table_cell_style),
            Paragraph("<b>turbine-id</b>", table_cell_style)
        ],
        [
            Paragraph("region", table_cell_style),
            Paragraph("STRING", table_cell_style),
            Paragraph("The geographic grid region within Sweden (e.g., Norrland, Svealand) representing power market boundaries.", table_cell_style),
            Paragraph("<b>geographic-region-code</b>", table_cell_style)
        ]
    ]
    
    # Set table columns widths
    t = Table(data, colWidths=[80, 55, 245, 140])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1b365d')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8f9fa')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#dadce0')),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))
    
    # 3. Compliance and Tagging Rules
    story.append(Paragraph("3. PII Data Governance & Auditing", section_style))
    story.append(Paragraph(
        "Any column marked with the glossary mapping <b>pii-restricted-contact</b> (such as contact_email and contact_phone) "
        "contains customer Personally Identifiable Information (PII). In compliance with enterprise security rules, these "
        "columns must be dynamically audited and tagged with column-level security access controls. Lineage scanners "
        "will automatically propagate this tag downstream to any aggregate views or joined tables referencing these columns.",
        body_style
    ))
    
    doc.build(story)
    print("Successfully generated unstructured_docs/commercial_accounts_security_policy.pdf")

if __name__ == "__main__":
    create_unstructured_docs()
