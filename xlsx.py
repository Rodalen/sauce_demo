from openpyxl import Workbook


def generate_xlsx(items, summary):
    wb = Workbook()
    ws = wb.active
    ws.title = "Sauce Demo"
    ws["A1"] = "Name"
    ws["B1"] = "Description"
    ws["C1"] = "Price"

    for row, item in enumerate(items, 2):
        ws.cell(row=row, column=1, value=item.get("name", ""))
        ws.cell(row=row, column=2, value=item.get("description", ""))
        ws.cell(row=row, column=3, value=item.get("price", ""))

    ws["E1"] = "Summary"
    summary_data = [
        ("Payment:", summary.get("payment", "")),
        ("Shipping:", summary.get("shipping", "")),
        ("Tax:", summary.get("tax", "")),
        ("Total:", summary.get("total", "")),
    ]

    for row, (label, value) in enumerate(summary_data, 2):
        ws.cell(row=row, column=5, value=label)
        ws.cell(row=row, column=6, value=value)

    wb.save("sauce_demo.xlsx")