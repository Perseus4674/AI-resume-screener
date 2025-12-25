from fpdf import FPDF

def generate_pdf_report(results, output_path="resume_report.pdf"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="AI Resume Screener Report", ln=True, align="C")
    pdf.ln(10)

    for r in results:
        pdf.multi_cell(0, 10,
            f"Resume: {r['Name']}\n"
            f"Score: {r['Score']}%\n"
            f"Skills Found: {r['Skills Found']}\n"
            f"Skills Missing: {r['Skills Missing']}\n"
            "-----------------------------"
        )
        pdf.ln(5)

    pdf.output(output_path)
    return output_path
