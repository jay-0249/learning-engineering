"""Generate the two PDF documents in the corpus (security whitepaper, Enterprise SLA).

PDFs are generated rather than committed so the corpus is reproducible:
    uv run python scripts/make_pdfs.py
Document metadata (doc_id, audience, updated) goes in the PDF's own Subject/Keywords
fields, the way a real document-management system would stamp it.
"""
from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parents[1] / "data" / "corpus" / "pdf"


def new_pdf(title: str, doc_id: str, keywords: str) -> FPDF:
    pdf = FPDF()
    pdf.set_title(title)
    pdf.set_subject(doc_id)
    pdf.set_keywords(keywords)
    pdf.set_author("Larkspur Labs Ltd.")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.multi_cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    return pdf


def h2(pdf: FPDF, text: str) -> None:
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 13)
    pdf.multi_cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)


def para(pdf: FPDF, text: str) -> None:
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)


def grid(pdf: FPDF, rows: list[tuple[str, ...]], widths: tuple[int, ...]) -> None:
    pdf.set_font("Helvetica", "", 10)
    with pdf.table(col_widths=widths, line_height=6) as table:
        for r in rows:
            row = table.row()
            for c in r:
                row.cell(c)
    pdf.ln(3)


def security_whitepaper() -> None:
    pdf = new_pdf("Larkspur Security and Compliance Overview", "security-whitepaper",
                  "audience=public; area=security; updated=2026-07-01")
    para(pdf, "This paper describes how Larkspur protects customer data. It is reviewed every "
              "six months by the Larkspur security team. Version 4.2, July 2026.")
    h2(pdf, "Certifications")
    para(pdf, "Larkspur holds a SOC 2 Type II report covering security, availability and "
              "confidentiality, renewed every 12 months. Customers on any paid plan can request the "
              "latest report under NDA from security@larkspur.io. Larkspur is also ISO/IEC 27001:2022 "
              "certified.")
    h2(pdf, "Encryption")
    para(pdf, "Customer data is encrypted at rest with AES-256 and in transit with TLS 1.2 or higher. "
              "Encryption keys are managed in a cloud key management service and rotated every 90 days. "
              "Backups are encrypted with separate keys.")
    h2(pdf, "Data residency")
    para(pdf, "Workspaces are hosted in one of two regions, chosen when the workspace is created: "
              "United States (us-east, Virginia) or European Union (eu-central, Frankfurt). Data does not "
              "leave the chosen region except through the subprocessors listed below. Moving an existing "
              "workspace to the other region is possible on the Enterprise plan only.")
    h2(pdf, "Backups and recovery")
    para(pdf, "Databases are backed up continuously with point-in-time recovery for 35 days. Our recovery "
              "point objective (RPO) is 15 minutes and our recovery time objective (RTO) is 4 hours.")
    h2(pdf, "Testing")
    para(pdf, "An independent firm performs a penetration test at least once a year. Larkspur runs a "
              "public bug bounty programme; reports go to security@larkspur.io.")
    h2(pdf, "Subprocessors")
    grid(pdf, [("Subprocessor", "Purpose", "Location"),
               ("Amazon Web Services", "Hosting and storage", "US / EU (per workspace region)"),
               ("Twilio", "SMS notifications", "United States"),
               ("SendGrid", "Email delivery", "United States"),
               ("Stripe", "Payment processing", "United States / Ireland"),
               ("Zendesk", "Support tickets", "United States")], (30, 35, 35))
    para(pdf, "Customers are notified 30 days before a new subprocessor is added.")
    pdf.output(str(OUT / "security-whitepaper.pdf"))


def enterprise_sla() -> None:
    pdf = new_pdf("Larkspur Enterprise Service Level Agreement", "enterprise-sla",
                  "audience=customer; area=support; updated=2026-03-01")
    para(pdf, "This Service Level Agreement (SLA) applies to workspaces on the Enterprise plan. "
              "Effective 1 March 2026.")
    h2(pdf, "1. Uptime commitment")
    para(pdf, "Larkspur commits to 99.9% monthly uptime for the web app, mobile API and timeclock. "
              "Planned maintenance announced at least 5 days in advance does not count as downtime.")
    h2(pdf, "2. Service credits")
    para(pdf, "If monthly uptime falls below the commitment, the customer is entitled to a credit "
              "against the next invoice, as a percentage of that month's fees:")
    grid(pdf, [("Monthly uptime", "Service credit"),
               ("Below 99.9% but at least 99.0%", "10%"),
               ("Below 99.0% but at least 95.0%", "25%"),
               ("Below 95.0%", "50%")], (60, 40))
    para(pdf, "Credits must be requested within 30 days of the end of the affected month. Total credits "
              "in a month are capped at 50% of that month's fees. Credits are the customer's sole remedy "
              "for downtime.")
    h2(pdf, "3. Support response times")
    grid(pdf, [("Priority", "Example", "First response"),
               ("P1 - Critical", "Service down or clock-ins failing", "1 hour, 24/7"),
               ("P2 - High", "Major feature broken, no workaround", "4 business hours"),
               ("P3 - Normal", "Bug with a workaround or a question", "1 business day")], (25, 50, 25))
    h2(pdf, "4. Exclusions")
    para(pdf, "The SLA does not cover outages caused by the customer's own systems, third-party "
              "payroll providers, identity providers, or force majeure.")
    pdf.output(str(OUT / "enterprise-sla.pdf"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    security_whitepaper()
    enterprise_sla()
    print("wrote", sorted(p.name for p in OUT.glob("*.pdf")))
