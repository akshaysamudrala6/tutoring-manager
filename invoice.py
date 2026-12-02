from datetime import date
from fpdf import FPDF
import database as db


def generate_monthly_invoice(student_id, year_month):
    # 1. Pull data from your database layer
    lessons = db.get_monthly_unpaid_lessons(student_id, year_month)
    summary = db.get_monthly_invoice_total(student_id, year_month)

    if not lessons or not summary or summary[0] is None:
        print(f"No unpaid lessons found for student {student_id} in {year_month}.")
        return None

    student_name, grand_total = summary

    # 2. Initialize PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Header Banner
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(30, 41, 59)  # Slate dark
    pdf.cell(0, 12, "TUTORING INVOICE", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 116, 139)  # Muted gray
    pdf.cell(0, 6, f"Issued: {date.today().isoformat()}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Divider line
    pdf.set_draw_color(203, 213, 225)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(8)

    # Billing Details
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(35, 7, "Billed To:")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, student_name, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(35, 7, "Billing Period:")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, year_month, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    # Table Header
    pdf.set_fill_color(30, 41, 59)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10)

    col_widths = [50, 40, 50, 50]  # Total = 190mm (full A4 printable width)
    headers = ["Date", "Duration (hrs)", "Hourly Rate", "Subtotal"]

    for i, header in enumerate(headers):
        align = "L" if i == 0 else "R"
        pdf.cell(col_widths[i], 9, header, border=1, align=align, fill=True)
    pdf.ln()

    # Table Rows
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "", 10)
    fill = False

    for lesson_date, hours, rate in lessons:
        subtotal = hours * rate
        pdf.set_fill_color(248, 250, 252)  # Light alternating row tint

        pdf.cell(col_widths[0], 8, str(lesson_date), border="LR", align="L", fill=fill)
        pdf.cell(col_widths[1], 8, f"{hours:.2f}", border="LR", align="R", fill=fill)
        pdf.cell(col_widths[2], 8, f"R {rate:,.2f}", border="LR", align="R", fill=fill)
        pdf.cell(col_widths[3], 8, f"R {subtotal:,.2f}", border="LR", align="R", fill=fill)
        pdf.ln()
        fill = not fill

    # Closing bottom border on table
    pdf.cell(sum(col_widths), 0, "", border="T", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Grand Total Row
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(sum(col_widths[:3]), 10, "Total Amount Due:", align="R")
    pdf.set_fill_color(241, 245, 249)
    pdf.cell(col_widths[3], 10, f"R {grand_total:,.2f}", border=1, align="R", fill=True, new_x="LMARGIN", new_y="NEXT")

    # Footer Note
    pdf.ln(15)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, "Thank you for your business. Please use the student's name as your payment reference.", align="C")

    # Save PDF
    safe_name = student_name.replace(" ", "_")
    filename = f"Invoice_{safe_name}_{year_month}.pdf"
    pdf.output(filename)
    print(f"Generated: {filename}")
    return filename


if __name__ == "__main__":
    generate_monthly_invoice(27, "2026-12")