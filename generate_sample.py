from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer
)
from reportlab.lib.units import inch
import random
from datetime import datetime, timedelta

def generate_bdo_statement(filename="sample_statement.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )

    styles = getSampleStyleSheet()
    story = []

    # Header
    header_style = ParagraphStyle(
        'Header',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#003087'),
        spaceAfter=4
    )
    sub_style = ParagraphStyle(
        'Sub',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey
    )
    normal = styles['Normal']

    story.append(Paragraph("BDO Unibank, Inc.", header_style))
    story.append(Paragraph(
        "Bank Statement of Account", sub_style
    ))
    story.append(Spacer(1, 0.2*inch))

    # Account info
    info_data = [
        ["Account Name:", "JUAN DELA CRUZ"],
        ["Account Number:", "****-****-1234"],
        ["Account Type:", "Savings Account"],
        ["Statement Period:", "March 1, 2026 to March 31, 2026"],
        ["Beginning Balance:", "PHP 45,230.50"],
    ]
    info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('TEXTCOLOR', (0,0), (0,-1), colors.grey),
        ('FONTNAME', (1,0), (1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.3*inch))

    # Transactions
    story.append(Paragraph(
        "Transaction History",
        ParagraphStyle('TH', parent=styles['Heading2'],
                       fontSize=12, textColor=colors.HexColor('#003087'))
    ))
    story.append(Spacer(1, 0.1*inch))

    headers = ["Date", "Description", "Debit (PHP)", "Credit (PHP)"]

    transactions = [
        ("03/01/2026", "SALARY CREDIT - COMPANY INC", "", "45,000.00"),
        ("03/02/2026", "GRAB FOOD - JOLLIBEE BGC", "350.00", ""),
        ("03/03/2026", "MERALCO PAYMENT", "2,850.00", ""),
        ("03/05/2026", "SM SUPERMARKET PURCHASE", "1,250.00", ""),
        ("03/07/2026", "GRAB TRANSPORT", "180.00", ""),
        ("03/08/2026", "NETFLIX SUBSCRIPTION", "549.00", ""),
        ("03/10/2026", "BDO ATM WITHDRAWAL", "5,000.00", ""),
        ("03/11/2026", "MERCURY DRUG STORE", "420.00", ""),
        ("03/12/2026", "GLOBE TELECOM PAYMENT", "999.00", ""),
        ("03/13/2026", "STARBUCKS COFFEE", "285.00", ""),
        ("03/14/2026", "LAZADA ONLINE PURCHASE", "1,899.00", ""),
        ("03/15/2026", "FREELANCE PAYMENT RECEIVED", "", "15,000.00"),
        ("03/17/2026", "MANG INASAL RESTAURANT", "320.00", ""),
        ("03/18/2026", "LRT BEEP CARD RELOAD", "500.00", ""),
        ("03/19/2026", "SHOPEE - CLOTHING STORE", "750.00", ""),
        ("03/20/2026", "MAYNILAD WATER SERVICES", "450.00", ""),
        ("03/21/2026", "PAG-IBIG FUND PAYMENT", "1,200.00", ""),
        ("03/22/2026", "JOLLIBEE DRIVE THRU", "280.00", ""),
        ("03/23/2026", "PETRON FUEL STATION", "2,000.00", ""),
        ("03/24/2026", "ROBINSONS SUPERMARKET", "1,580.00", ""),
        ("03/25/2026", "BANK TRANSFER - SAVINGS", "10,000.00", ""),
        ("03/26/2026", "MCDO SM NORTH EDSA", "245.00", ""),
        ("03/27/2026", "PHILHEALTH CONTRIBUTION", "800.00", ""),
        ("03/28/2026", "GRAB FOOD - PIZZA HUT", "650.00", ""),
        ("03/29/2026", "SSS MONTHLY CONTRIBUTION", "1,125.00", ""),
        ("03/30/2026", "SPOTIFY PREMIUM", "169.00", ""),
        ("03/31/2026", "INTEREST CREDIT", "", "125.50"),
        # Anomaly — large round number
        ("03/15/2026", "CASH WITHDRAWAL", "20,000.00", ""),
        # Anomaly — duplicate
        ("03/13/2026", "STARBUCKS COFFEE", "285.00", ""),
    ]

    table_data = [headers] + list(transactions)

    col_widths = [1.2*inch, 3.2*inch, 1.5*inch, 1.5*inch]
    trans_table = Table(table_data, colWidths=col_widths)
    trans_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#003087')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('ALIGN', (2,0), (-1,-1), 'RIGHT'),
        ('ALIGN', (0,0), (1,-1), 'LEFT'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1),
         [colors.white, colors.HexColor('#F5F5F5')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
    ]))

    story.append(trans_table)
    story.append(Spacer(1, 0.3*inch))

    # Ending balance
    story.append(Paragraph(
        "Ending Balance: PHP 58,803.00",
        ParagraphStyle('Balance', parent=styles['Heading3'],
                       fontSize=11,
                       textColor=colors.HexColor('#003087'))
    ))

    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph(
        "This is a computer-generated statement. "
        "For concerns, contact BDO Customer Service at 8-631-8000.",
        ParagraphStyle('Footer', parent=styles['Normal'],
                       fontSize=7, textColor=colors.grey)
    ))

    doc.build(story)
    print(f"Sample statement generated: {filename}")

if __name__ == "__main__":
    generate_bdo_statement("sample_statements/bdo_statement.pdf")