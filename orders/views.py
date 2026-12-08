from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from carts.views import _cart_id
from carts.models import CartItem, Cart
import base64
import datetime
import time
import ssl
import smtplib
import threading
import traceback
import urllib.request
import urllib.parse
import urllib.error
import json
from email.message import EmailMessage as SmtpEmailMessage
from django.utils import timezone
from .models import Order, Payment, OrderProduct
from store.models import Product
from django.contrib import messages
import razorpay
from django.conf import settings
from django.core.mail import send_mail, get_connection, EmailMessage
from django.core.exceptions import ObjectDoesNotExist
from .invoice_pdf import build_invoice_pdf

# Create your views here.


def _get_active_cart_items(request):
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        return CartItem.objects.filter(cart=cart, is_active=True)
    except Cart.DoesNotExist:
        return CartItem.objects.none()


def _send_email_with_pdf_fallback(sender_email, app_password, recipient_email, subject, body, pdf_filename, pdf_bytes):
    clean_pwd = (app_password or "").replace(" ", "").strip()
    ssl_ctx = ssl.create_default_context()

    msg = SmtpEmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg.set_content(body)

    if pdf_bytes and pdf_filename:
        msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=pdf_filename)

    # Attempt 1: STARTTLS on port 587 with fresh SSL context
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
            server.ehlo()
            server.starttls(context=ssl_ctx)
            server.ehlo()
            server.login(sender_email, clean_pwd)
            server.send_message(msg)
        return True, "Sent via TLS (587)"
    except Exception as tls_err:
        # Attempt 2: Direct SSL on port 465 with fresh SSL context
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20, context=ssl_ctx) as server:
                server.ehlo()
                server.login(sender_email, clean_pwd)
                server.send_message(msg)
            return True, "Sent via SSL (465)"
        except Exception as ssl_err:
            # Attempt 3: Django EmailMessage fallback with configured connection
            try:
                connection = get_connection(
                    backend=getattr(settings, 'EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend'),
                    fail_silently=False,
                    timeout=20,
                )
                dj_msg = EmailMessage(
                    subject=subject,
                    body=body,
                    from_email=sender_email,
                    to=[recipient_email],
                    connection=connection,
                )
                if pdf_bytes and pdf_filename:
                    dj_msg.attach(pdf_filename, pdf_bytes, "application/pdf")
                dj_msg.send(fail_silently=False)
                return True, "Sent via Django EmailBackend"
            except Exception as dj_err:
                return False, f"TLS(587): {tls_err} | SSL(465): {ssl_err} | Django: {dj_err}"


def _send_email_via_apis_and_smtp(
    sender_email,
    app_password,
    recipient_email,
    subject,
    body,
    pdf_filename,
    pdf_bytes,
    customer_name="Customer",
):
    brevo_key = (getattr(settings, "BREVO_API_KEY", "") or "").strip()
    brevo_sender = (
        getattr(settings, "BREVO_SENDER_EMAIL", "")
        or sender_email
        or "yr676742@gmail.com"
    ).strip()
    brevo_sender_name = (getattr(settings, "BREVO_SENDER_NAME", "") or "GreatKart").strip()
    errors = []

    # 1. Primary: Brevo Transactional Email API v3 with PDF attachment (bypasses SMTP port blocks)
    if brevo_key and brevo_sender and recipient_email:
        try:
            payload = {
                "sender": {
                    "name": brevo_sender_name,
                    "email": brevo_sender,
                },
                "to": [
                    {
                        "email": recipient_email,
                        "name": customer_name or "Customer",
                    }
                ],
                "subject": subject,
                "textContent": body,
            }
            if pdf_bytes and pdf_filename:
                payload["attachment"] = [
                    {
                        "name": pdf_filename,
                        "content": base64.b64encode(pdf_bytes).decode("utf-8"),
                    }
                ]

            req = urllib.request.Request(
                "https://api.brevo.com/v3/smtp/email",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "accept": "application/json",
                    "api-key": brevo_key,
                    "content-type": "application/json",
                    "User-Agent": "GreatKart-Django/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                resp_text = resp.read().decode("utf-8", errors="ignore")
                if 200 <= resp.status < 300:
                    return True, f"Sent via Brevo API with PDF ({resp_text[:120]})"
                errors.append(f"Brevo HTTP {resp.status}: {resp_text[:160]}")
        except urllib.error.HTTPError as http_err:
            err_body = ""
            try:
                err_body = http_err.read().decode("utf-8", errors="ignore")
            except Exception:
                pass
            print(f"[EMAIL API] Brevo HTTPError {http_err.code}: {err_body}")
            errors.append(f"Brevo HTTPError {http_err.code}: {err_body[:160]}")
        except Exception as brevo_err:
            print("[EMAIL API] Brevo failed:", brevo_err)
            errors.append(f"Brevo: {brevo_err}")

    mailjet_key = (getattr(settings, "MAILJET_API_KEY", "") or "").strip()
    mailjet_secret = (getattr(settings, "MAILJET_API_SECRET", "") or "").strip()
    mailjet_from = (getattr(settings, "MAILJET_FROM_EMAIL", "") or sender_email or "yr676742@gmail.com").strip()

    # 2. Secondary API: Mailjet Send API v3.1 with PDF attachment
    if mailjet_key and mailjet_secret and mailjet_from and recipient_email:
        try:
            message_obj = {
                "From": {
                    "Email": mailjet_from,
                    "Name": "GreatKart",
                },
                "To": [
                    {
                        "Email": recipient_email,
                        "Name": customer_name or "Customer",
                    }
                ],
                "Subject": subject,
                "TextPart": body,
            }
            if pdf_bytes and pdf_filename:
                message_obj["Attachments"] = [
                    {
                        "ContentType": "application/pdf",
                        "Filename": pdf_filename,
                        "Base64Content": base64.b64encode(pdf_bytes).decode("utf-8"),
                    }
                ]

            payload = {"Messages": [message_obj]}
            basic_token = base64.b64encode(f"{mailjet_key}:{mailjet_secret}".encode("utf-8")).decode("utf-8")

            req = urllib.request.Request(
                "https://api.mailjet.com/v3.1/send",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Basic {basic_token}",
                    "Content-Type": "application/json",
                    "User-Agent": "GreatKart-Django/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                resp_text = resp.read().decode("utf-8", errors="ignore")
                if 200 <= resp.status < 300:
                    return True, f"Sent via Mailjet API with PDF ({resp_text[:120]})"
                errors.append(f"Mailjet HTTP {resp.status}: {resp_text[:120]}")
        except Exception as mailjet_err:
            print("[EMAIL API] Mailjet failed:", mailjet_err)
            errors.append(f"Mailjet: {mailjet_err}")

    resend_key = (getattr(settings, "RESEND_API_KEY", "") or "").strip()
    resend_from = (getattr(settings, "RESEND_FROM_EMAIL", "") or "onboarding@resend.dev").strip()

    # 3. Third API: Resend HTTPS API with PDF attachment
    if resend_key and recipient_email:
        try:
            payload = {
                "from": f"GreatKart <{resend_from}>",
                "to": [recipient_email],
                "subject": subject,
                "text": body,
            }
            if pdf_bytes and pdf_filename:
                payload["attachments"] = [
                    {
                        "filename": pdf_filename,
                        "content": base64.b64encode(pdf_bytes).decode("utf-8"),
                    }
                ]

            req = urllib.request.Request(
                "https://api.resend.com/emails",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {resend_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "GreatKart-Django/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                resp_text = resp.read().decode("utf-8", errors="ignore")
                if 200 <= resp.status < 300:
                    return True, "Sent via Resend API with PDF"
                errors.append(f"Resend HTTP {resp.status}: {resp_text[:120]}")
        except Exception as resend_err:
            print("[EMAIL API] Resend failed:", resend_err)
            errors.append(f"Resend: {resend_err}")

    # 4. Fallback: Existing SMTP helper
    ok, info = _send_email_with_pdf_fallback(
        sender_email=sender_email,
        app_password=app_password,
        recipient_email=recipient_email,
        subject=subject,
        body=body,
        pdf_filename=pdf_filename,
        pdf_bytes=pdf_bytes,
    )
    if ok:
        return True, info
    return False, " | ".join(errors + [info])


def _send_order_sms_if_configured(phone, order_number, grand_total):
    textbee_key = (getattr(settings, 'TEXTBEE_API_KEY', '') or '').strip()
    textbee_device_id = (getattr(settings, 'TEXTBEE_DEVICE_ID', '') or '').strip()
    fallback_sms_key = (getattr(settings, 'SMS_API_KEY', '') or '').strip()

    digits = ''.join(ch for ch in (phone or '') if ch.isdigit())
    if len(digits) == 10:
        formatted_phone = f"+91{digits}"
        ten_digit_phone = digits
    elif len(digits) > 10 and digits.startswith('91'):
        formatted_phone = f"+{digits}"
        ten_digit_phone = digits[-10:]
    elif digits:
        formatted_phone = f"+{digits}"
        ten_digit_phone = digits[-10:] if len(digits) >= 10 else digits
    else:
        formatted_phone = ""
        ten_digit_phone = ""

    if len(digits) < 10:
        print(
            f"[SMS DEBUG] Skipped invalid phone='{phone}' "
            f"(textbee_key_set={bool(textbee_key)}, fallback_sms_key_set={bool(fallback_sms_key)})"
        )
        return

    message_text = f"GreatKart: Order #{order_number} confirmed (Rs.{grand_total}). Track status on GreatKart."

    # 1. Primary: TextBee Android Gateway via SDK or REST API
    if textbee_key:
        try:
            from textbee import Textbee

            client = Textbee(api_key=textbee_key)
            if textbee_device_id:
                try:
                    resp = client.send_sms(
                        device_id=textbee_device_id,
                        recipients=[formatted_phone],
                        message=message_text,
                    )
                    print(f"[SMS DEBUG] TextBee SDK response for {formatted_phone}: {resp}")
                    return
                except TypeError:
                    pass

            resp = client.send_sms(
                recipients=[formatted_phone],
                message=message_text,
            )
            print(f"[SMS DEBUG] TextBee SDK response for {formatted_phone}: {resp}")
            return
        except Exception as sdk_err:
            print("[SMS DEBUG] TextBee SDK call failed, trying direct HTTP endpoint:", sdk_err)
            try:
                url = (
                    f"https://api.textbee.dev/api/v1/gateway/devices/{textbee_device_id}/send-sms"
                    if textbee_device_id
                    else "https://api.textbee.dev/api/v1/gateway/send-sms"
                )
                payload = {
                    "recipients": [formatted_phone],
                    "message": message_text,
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json",
                        "x-api-key": textbee_key,
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    resp_data = resp.read().decode("utf-8", errors="ignore")
                    print(f"[SMS DEBUG] TextBee HTTP response for {formatted_phone}: {resp_data}")
                return
            except Exception as http_err:
                print("[SMS DEBUG] TextBee HTTP SMS send failed:", http_err)

    # 2. Fallback: Fast2SMS if SMS_API_KEY is configured
    if fallback_sms_key and len(ten_digit_phone) == 10:
        try:
            payload = urllib.parse.urlencode({
                "message": message_text,
                "route": "q",
                "numbers": ten_digit_phone,
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://www.fast2sms.com/dev/bulkV2",
                data=payload,
                headers={
                    "authorization": fallback_sms_key,
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp_data = resp.read().decode("utf-8", errors="ignore")
                print(f"[SMS DEBUG] Fast2SMS response for {ten_digit_phone}: {resp_data}")
        except Exception as sms_err:
            print("[SMS DEBUG] SMS send failed (handled safely):", sms_err)
    else:
        print(
            f"[SMS DEBUG] Skipped (textbee_key_set={bool(textbee_key)}, "
            f"fallback_sms_key_set={bool(fallback_sms_key)}, phone='{formatted_phone}')"
        )


def checkout(request, total=0, quantity=0, cart_items=None):
    try:
        cart_items = _get_active_cart_items(request)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
    except ObjectDoesNotExist:
        cart_items = []

    tax = round((2 * total) / 100, 2)
    grand_total = round(total + tax, 2)

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'tax': tax,
        'grand_total': grand_total,
    }
    return render(request, 'store/checkout.html', context)


def payments(request):
    return render(request, 'orders/payments.html')


def _set_optional_order_fields(order_instance, post_data):
    field_map = {
        'address_line_1': post_data.get('address_line_1', '').strip(),
        'address_line_2': post_data.get('address_line_2', '').strip(),
        'city': post_data.get('city', '').strip(),
        'state': post_data.get('state', '').strip(),
        'country': post_data.get('country', '').strip(),
        'order_note': post_data.get('order_note', '').strip(),
    }
    model_fields = {f.name for f in order_instance._meta.fields}
    for attr, val in field_map.items():
        if attr in model_fields:
            setattr(order_instance, attr, val)


def place_order(request):
    current_user = request.user if request.user.is_authenticated else None

    try:
        cart_items = list(_get_active_cart_items(request))
    except ObjectDoesNotExist:
        cart_items = []

    if not cart_items:
        return redirect('store')

    total = 0
    quantity = 0
    for item in cart_items:
        total += (item.product.price * item.quantity)
        quantity += item.quantity

    tax = round((2 * total) / 100, 2)
    grand_total = round(total + tax, 2)

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()

        data = Order()
        data.user = current_user
        data.first_name = first_name
        data.last_name = last_name
        data.phone = phone
        data.email = email
        data.order_total = grand_total
        data.tax = tax
        data.ip = request.META.get('REMOTE_ADDR')
        _set_optional_order_fields(data, request.POST)
        data.save()

        # Generate order_number if not already generated by model save()
        if not getattr(data, 'order_number', None):
            yr = int(datetime.date.today().strftime('%Y'))
            dt = int(datetime.date.today().strftime('%d'))
            mt = int(datetime.date.today().strftime('%m'))
            d = datetime.date(yr, mt, dt)
            current_date = d.strftime("%Y%m%d")
            data.order_number = current_date + str(data.id)
            data.save()

        request.session['order_number'] = data.order_number
        request.session['order_id'] = data.id
        request.session['billing_email'] = email
        full_name = f"{first_name} {last_name}".strip() or 'User'
    else:
        full_name = current_user.full_name() if (current_user and hasattr(current_user, 'full_name')) else 'User'
        phone = getattr(current_user, 'phone_number', '') or '8858606910'
        email = getattr(current_user, 'email', '') or request.session.get('billing_email', 'testuser@gmail.com')

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    amount = int(round(float(grand_total) * 100))

    DATA = {
        "amount": amount,
        "currency": "INR",
        "payment_capture": "1"
    }

    razorpay_order = client.order.create(data=DATA)
    razorpay_order_id = razorpay_order['id']

    context = {
        'razorpay_order_id': razorpay_order_id,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'razorpay_amount': amount,
        'total': total,
        'tax': tax,
        'grand_total': grand_total,
        'cart_items': cart_items,
        'first_name': full_name,
        'email': email,
        'phone': phone,
    }
    return render(request, 'orders/payments.html', context)


def _deliver_order_notifications(
    sender, pwd, to_email, phone, order_number, customer_name,
    order_datetime, payment_method, payment_id, items_summary_text,
    items_for_bill, total, tax, grand_total
):
    mail_subject = f'Order Confirmation & Invoice #{order_number} - GreatKart'
    message = (
        f"Hello {customer_name},\n\n"
        f"Thank you for shopping with GreatKart!\n\n"
        f"Order ID: {order_number}\n"
        f"Customer Name: {customer_name}\n"
        f"Date & Time: {order_datetime}\n"
        f"Payment Mode: {payment_method}\n"
        f"Payment ID: {payment_id or 'Demo / Test Order'}\n"
        f"Status: Confirmed & Processing\n\n"
        f"Purchased Items:\n{items_summary_text}\n\n"
        f"Subtotal: Rs. {total}\n"
        f"Tax (2%): Rs. {tax}\n"
        f"Grand Total: Rs. {grand_total}\n\n"
        f"Your PDF invoice is attached with this email.\n\n"
        f"Regards,\n"
        f"Team GreatKart"
    )

    brevo_key = (getattr(settings, "BREVO_API_KEY", "") or "").strip()
    mailjet_key = (getattr(settings, "MAILJET_API_KEY", "") or "").strip()
    resend_key = (getattr(settings, "RESEND_API_KEY", "") or "").strip()
    api_email_configured = bool(brevo_key or mailjet_key or resend_key)

    try:
        print(
            f"[EMAIL DEBUG] brevo_set={bool(brevo_key)}, mailjet_set={bool(mailjet_key)}, "
            f"resend_set={bool(resend_key)}, sender='{sender}', pwd_set={bool(pwd)}, "
            f"to_email='{to_email}', order_number='{order_number}'"
        )
        if to_email and (api_email_configured or (sender and pwd)):
            pdf_bytes = build_invoice_pdf(
                order_number=order_number,
                customer_name=customer_name,
                email=to_email,
                phone=phone,
                payment_method=payment_method,
                payment_id=payment_id,
                order_datetime=order_datetime,
                items_data=items_for_bill,
                subtotal=total,
                tax=tax,
                grand_total=grand_total,
            )

            sent = False
            for attempt in range(2):
                ok, info = _send_email_via_apis_and_smtp(
                    sender_email=sender,
                    app_password=pwd,
                    recipient_email=to_email,
                    subject=mail_subject,
                    body=message,
                    pdf_filename=f"GreatKart_Invoice_{order_number}.pdf",
                    pdf_bytes=pdf_bytes,
                    customer_name=customer_name,
                )
                if ok:
                    print(f"Order confirmation email with PDF sent successfully to {to_email} [{info}]")
                    sent = True
                    break
                else:
                    print(f"Email attempt {attempt + 1} failed: {info}")
                    time.sleep(1)

            if not sent:
                print("Proceeding smoothly without email after retries.")
        else:
            print(
                f"Email skipped (brevo={bool(brevo_key)}, mailjet={bool(mailjet_key)}, "
                f"resend={bool(resend_key)}, sender={bool(sender)}, pwd={bool(pwd)}, to_email='{to_email}')."
            )
    except Exception as e:
        print("Email sending failed (handled safely):", e)
        traceback.print_exc()

    _send_order_sms_if_configured(phone=phone, order_number=order_number, grand_total=grand_total)


def _persist_payment_and_order_products(request, order_obj, cart_items, payment_id, payment_method, grand_total):
    if not order_obj:
        return
    try:
        payment_fields = {f.name for f in Payment._meta.fields}
        payment_obj = getattr(order_obj, 'payment', None)
        if not payment_obj and ('payment_id' in payment_fields or 'transaction_id' in payment_fields):
            p_kwargs = {}
            if 'user' in payment_fields and getattr(order_obj, 'user', None):
                p_kwargs['user'] = order_obj.user
            if 'payment_id' in payment_fields:
                p_kwargs['payment_id'] = payment_id or f"TEST_{order_obj.order_number}"
            if 'payment_method' in payment_fields:
                p_kwargs['payment_method'] = payment_method
            if 'amount_paid' in payment_fields:
                p_kwargs['amount_paid'] = str(grand_total)
            if 'status' in payment_fields:
                p_kwargs['status'] = 'COMPLETED'
            payment_obj = Payment.objects.create(**p_kwargs)
            order_fields = {f.name for f in order_obj._meta.fields}
            if 'payment' in order_fields:
                order_obj.payment = payment_obj
            if 'is_ordered' in order_fields:
                order_obj.is_ordered = True
            order_obj.save()

        op_fields = {f.name for f in OrderProduct._meta.fields}
        if cart_items and not OrderProduct.objects.filter(order=order_obj).exists():
            for item in cart_items:
                op_kwargs = {}
                if 'order' in op_fields:
                    op_kwargs['order'] = order_obj
                if payment_obj and 'payment' in op_fields:
                    op_kwargs['payment'] = payment_obj
                if getattr(order_obj, 'user', None) and 'user' in op_fields:
                    op_kwargs['user'] = order_obj.user
                if 'product' in op_fields:
                    op_kwargs['product'] = item.product
                if 'quantity' in op_fields:
                    op_kwargs['quantity'] = item.quantity
                if 'product_price' in op_fields:
                    op_kwargs['product_price'] = item.product.price
                if 'ordered' in op_fields:
                    op_kwargs['ordered'] = True
                created_op = OrderProduct.objects.create(**op_kwargs)
                if hasattr(created_op, 'variations') and hasattr(item, 'variations'):
                    try:
                        created_op.variations.set(item.variations.all())
                    except Exception:
                        pass
    except Exception as e:
        print("Error persisting Payment / OrderProduct in order_complete:", e)


def order_complete(request):
    payment_id = request.GET.get('payment_id', '').strip()
    razorpay_order_id = request.GET.get('order_id', '').strip()
    payment_method = request.GET.get('method', 'Razorpay (UPI / Card / NetBanking)').strip()

    to_email = None
    customer_name = 'Customer'
    phone = ''
    order_number = (request.session.get('order_number') or '').strip()
    order_id = request.session.get('order_id')
    order_obj = None

    if order_number:
        try:
            order_obj = Order.objects.filter(order_number=order_number).order_by('-id').first()
        except Exception as e:
            print("Error fetching Order by order_number in order_complete:", e)

    if not order_obj and order_id:
        try:
            order_obj = Order.objects.filter(id=order_id).first()
            if order_obj and order_obj.order_number:
                order_number = order_obj.order_number
        except Exception as e:
            print("Error fetching Order by order_id in order_complete:", e)

    if order_obj:
        to_email = (order_obj.email or '').strip()
        customer_name = f"{order_obj.first_name} {order_obj.last_name}".strip() or 'Customer'
        phone = (order_obj.phone or '').strip()

    if not to_email:
        to_email = (request.session.get('billing_email') or '').strip()

    try:
        cart_items = list(_get_active_cart_items(request))
    except Exception:
        cart_items = []

    total = sum(item.product.price * item.quantity for item in cart_items)
    tax = round((2 * total) / 100, 2)
    grand_total = round(total + tax, 2)

    if order_obj and grand_total == 0:
        grand_total = order_obj.order_total
        tax = order_obj.tax
        total = round(float(grand_total) - float(tax), 2)

    _persist_payment_and_order_products(request, order_obj, cart_items, payment_id, payment_method, grand_total)

    ordered_products = list(OrderProduct.objects.filter(order=order_obj)) if order_obj else []

    items_for_bill = []
    items_text_lines = []
    if ordered_products:
        for item in ordered_products:
            line_amt = round(float(item.product_price) * int(item.quantity), 2)
            items_for_bill.append((item.product.product_name, item.quantity, item.product_price, line_amt))
            items_text_lines.append(f"- {item.product.product_name} x {item.quantity} = Rs. {line_amt}")
    else:
        for item in cart_items:
            line_amt = round(float(item.product.price) * int(item.quantity), 2)
            items_for_bill.append((item.product.product_name, item.quantity, item.product.price, line_amt))
            items_text_lines.append(f"- {item.product.product_name} x {item.quantity} = Rs. {line_amt}")

    items_summary_text = "\n".join(items_text_lines) if items_text_lines else "- Order Items (See Invoice PDF)"

    for item in cart_items:
        item.delete()

    now_ist = timezone.localtime(timezone.now())
    order_datetime = now_ist.strftime("%d %b %Y, %I:%M %p")

    if not order_number:
        order_number = f"GK-{now_ist.strftime('%Y%m%d%H%M')}"

    recent = request.session.get('recent_orders', [])
    if order_number and order_number not in recent:
        recent.insert(0, order_number)
        request.session['recent_orders'] = recent[:5]

    sender = (getattr(settings, 'EMAIL_HOST_USER', '') or '').strip()
    pwd = (getattr(settings, 'EMAIL_HOST_PASSWORD', '') or '').strip()

    threading.Thread(
        target=_deliver_order_notifications,
        kwargs={
            "sender": sender,
            "pwd": pwd,
            "to_email": to_email,
            "phone": phone,
            "order_number": order_number,
            "customer_name": customer_name,
            "order_datetime": order_datetime,
            "payment_method": payment_method,
            "payment_id": payment_id,
            "items_summary_text": items_summary_text,
            "items_for_bill": items_for_bill,
            "total": total,
            "tax": tax,
            "grand_total": grand_total,
        },
        daemon=True,
    ).start()

    context = {
        'order': order_obj,
        'email': to_email,
        'customer_name': customer_name,
        'phone': phone,
        'order_number': order_number,
        'payment_id': payment_id,
        'transID': payment_id,
        'razorpay_order_id': razorpay_order_id,
        'payment_method': payment_method,
        'order_datetime': order_datetime,
        'cart_items': cart_items,
        'ordered_products': ordered_products,
        'total': total,
        'subtotal': total,
        'tax': tax,
        'grand_total': grand_total,
    }
    return render(request, 'orders/order_placed.html', context)


def _auto_advance_order_status(order_obj):
    if not order_obj or not getattr(order_obj, 'created_at', None):
        return

    current_status = (order_obj.status or 'New').strip()
    if current_status in ('Cancelled', 'Delivered', 'Completed'):
        return

    now = timezone.now()
    created_at = order_obj.created_at
    if timezone.is_naive(created_at) and timezone.is_aware(now):
        created_at = timezone.make_aware(created_at, timezone.get_current_timezone())
    elif timezone.is_aware(created_at) and timezone.is_naive(now):
        now = timezone.make_aware(now, timezone.get_current_timezone())

    elapsed_seconds = (now - created_at).total_seconds()

    five_hours = 5 * 3600  # 18000 seconds
    if elapsed_seconds >= five_hours + 120:
        new_status = 'Delivered'
    elif elapsed_seconds >= five_hours + 60:
        new_status = 'Shipped'
    elif elapsed_seconds >= five_hours:
        new_status = 'Packed'
    else:
        new_status = 'New'

    rank_map = {
        'New': 1,
        'Accepted': 1,
        'Packed': 2,
        'Shipped': 3,
        'Delivered': 4,
        'Completed': 4,
    }

    if rank_map.get(new_status, 1) > rank_map.get(current_status, 1):
        order_obj.status = new_status
        order_obj.save(update_fields=['status'])


def track_order(request):
    order_obj = None
    order_items = []
    matching_orders = None
    searched = False
    error_msg = ''
    subtotal = None

    order_number = (request.GET.get('order_number') or request.POST.get('order_number') or '').strip()
    order_id = (request.GET.get('order_id') or request.POST.get('order_id') or '').strip()
    email = (request.GET.get('email') or request.POST.get('email') or '').strip()

    if order_number and email:
        searched = True
        order_obj = Order.objects.filter(order_number__iexact=order_number, email__iexact=email).first()
        if not order_obj:
            error_msg = 'No order found matching both this Order ID and Email. Please check and try again.'
    elif order_number:
        searched = True
        order_obj = Order.objects.filter(order_number__iexact=order_number).first()
        if not order_obj:
            error_msg = 'No order found with this Order ID. Please check and try again.'
    elif order_id and order_id.isdigit():
        searched = True
        order_obj = Order.objects.filter(id=int(order_id)).first()
        if not order_obj:
            error_msg = 'No order found for this invoice ID. Please check and try again.'
    elif email:
        searched = True
        orders_qs = Order.objects.filter(email__iexact=email).order_by('-id')
        if orders_qs.count() == 1:
            order_obj = orders_qs.first()
        elif orders_qs.count() > 1:
            matching_orders = orders_qs
        else:
            error_msg = 'No order found with this email address. Please check and try again.'
    elif request.GET or request.POST:
        searched = True
        error_msg = 'Please enter an Order ID or Email address to track your order.'

    if order_obj:
        _auto_advance_order_status(order_obj)
        order_items = list(OrderProduct.objects.filter(order=order_obj))
        if not order_number and order_obj.order_number:
            order_number = order_obj.order_number
        try:
            subtotal = round(float(order_obj.order_total or 0) - float(order_obj.tax or 0), 2)
        except Exception:
            subtotal = None

    if matching_orders:
        for m_ord in matching_orders:
            _auto_advance_order_status(m_ord)

    recent_order_numbers = request.session.get('recent_orders', [])
    recent_orders = list(Order.objects.filter(order_number__in=recent_order_numbers).order_by('-id')[:5]) if recent_order_numbers else []
    for r_ord in recent_orders:
        _auto_advance_order_status(r_ord)

    context = {
        'order': order_obj,
        'order_items': order_items,
        'matching_orders': matching_orders,
        'searched': searched,
        'error_msg': error_msg,
        'order_number': order_number,
        'email': email,
        'recent_orders': recent_orders,
        'subtotal': subtotal,
    }
    return render(request, 'orders/track_order.html', context)