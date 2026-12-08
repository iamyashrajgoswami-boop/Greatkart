from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def _fmt_money(val):
    try:
        return f"{float(val):.2f}"
    except (TypeError, ValueError):
        return str(val if val is not None else "0.00")


def build_invoice_pdf(
    order_number,
    customer_name,
    email,
    phone,
    payment_method,
    payment_id,
    order_datetime,
    items_data,
    subtotal,
    tax,
    grand_total,
):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    order_number = str(order_number or "N/A")
    customer_name = str(customer_name or "Customer")
    email = str(email or "N/A")
    phone = str(phone or "").strip()
    payment_method = str(payment_method or "Online Payment")
    payment_id = str(payment_id or "").strip()
    order_datetime = str(order_datetime or "").strip()
    safe_items = list(items_data) if items_data else []

    y = height - 50
    c.setFont("Helvetica-Bold", 18)
    c.drawString(45, y, "GreatKart - Order Invoice")

    y -= 20
    c.setFont("Helvetica", 10)
    c.drawString(45, y, "Kanpur, Uttar Pradesh, India | Support: support@greatkart.in")

    y -= 28
    c.setFont("Helvetica-Bold", 11)
    c.drawString(45, y, f"Order ID: {order_number}")
    if order_datetime:
        c.drawString(300, y, f"Date & Time: {order_datetime}"[:42])

    y -= 18
    c.setFont("Helvetica", 10)
    c.drawString(45, y, f"Customer Name: {customer_name}"[:45])
    c.drawString(300, y, f"Payment Mode: {payment_method}"[:38])

    y -= 16
    c.drawString(45, y, f"Email: {email}"[:45])
    if payment_id:
        c.drawString(300, y, f"Payment ID: {payment_id}"[:38])

    if phone:
        y -= 16
        c.drawString(45, y, f"Phone: {phone}"[:45])

    y -= 28
    c.setFont("Helvetica-Bold", 10)
    c.drawString(45, y, "Item")
    c.drawString(310, y, "Qty")
    c.drawString(370, y, "Price")
    c.drawString(450, y, "Amount")

    y -= 10
    c.line(45, y, width - 45, y)
    y -= 18

    c.setFont("Helvetica", 10)
    if safe_items:
        for item_name, qty, price, line_total in safe_items:
            if y < 120:
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 10)
            c.drawString(45, y, str(item_name or "Item")[:42])
            c.drawString(315, y, str(qty if qty is not None else 1))
            c.drawString(370, y, f"Rs. {_fmt_money(price)}")
            c.drawString(450, y, f"Rs. {_fmt_money(line_total)}")
            y -= 18
    else:
        c.drawString(45, y, "Order Items (Details recorded on invoice)")
        y -= 18

    if y < 120:
        c.showPage()
        y = height - 60

    y -= 10
    c.line(45, y, width - 45, y)
    y -= 20

    c.setFont("Helvetica", 10)
    c.drawString(370, y, f"Subtotal: Rs. {_fmt_money(subtotal)}")
    y -= 16
    c.drawString(370, y, f"Tax (2%): Rs. {_fmt_money(tax)}")
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(370, y, f"Grand Total: Rs. {_fmt_money(grand_total)}")

    y -= 36
    c.setFont("Helvetica", 10)
    c.drawString(45, y, "Thank you for shopping with GreatKart!")

    c.save()
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes