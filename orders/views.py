from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from carts.views import _cart_id
from carts.models import CartItem, Cart
import datetime
from .models import Order, Payment, OrderProduct
from store.models import Product
from django.contrib import messages
import razorpay
from django.conf import settings
from django.core.mail import send_mail
from django.core.exceptions import ObjectDoesNotExist

# Create your views here.

def checkout(request, total=0, quantity=0, cart_items=None):
    try:
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user, is_active=True)
        else:
            cart = Cart.objects.get(cart_id=_cart_id(request))
            cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
    except ObjectDoesNotExist:
        pass
    
    tax = (2 * total) / 100
    grand_total = total + tax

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

def place_order(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        phone = request.POST.get('phone', '')
        email = request.POST.get('email', '')
        
        # Ek naya Order object create karke database me form wali details save kar rahe hain
        current_user = request.user if request.user.is_authenticated else None
        
        # Total calculate kar lo taaki order me save ho sake
        cart_items = CartItem.objects.filter(user=request.user) if request.user.is_authenticated else CartItem.objects.filter(cart__cart_id=_cart_id(request))
        total = sum(item.product.price * item.quantity for item in cart_items)
        tax = (2 * total) / 100
        grand_total = total + tax

        data = Order()
        data.user = current_user
        data.first_name = first_name
        data.last_name = last_name
        data.phone = phone
        data.email = email
        data.order_total = grand_total
        data.tax = tax
        data.ip = request.META.get('REMOTE_ADDR')
        data.save()
        
        # Order ID ko session me rakh lo taaki baad me kaam aaye
        request.session['order_number'] = data.order_number
        request.session['billing_email'] = email

        full_name = f"{first_name} {last_name}".strip()
    else:
        full_name = 'User'
        phone = '8858606910'
        email = 'testuser@gmail.com'

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    amount = 132294 
    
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
        'grand_total': '1,322.94',
        'first_name': full_name,
        'email': email,
        'phone': phone,
    }
    return render(request, 'orders/payments.html', context)

def order_complete(request):
    # Sabse pehle session ya latest database order se wahi email uthao jo form me bhari thi
    to_email = None
    order_number = request.session.get('order_number')
    
    if order_number:
        try:
            order = Order.objects.get(order_number=order_number)
            to_email = order.email
        except Order.DoesNotExist:
            pass
            
    if not to_email:
        to_email = request.session.get('billing_email', 'testuser@gmail.com')

    mail_subject = 'Order Confirmation - GreatKart'
    message = (
        "Hello,\n\n"
        "Thank you for shopping with GreatKart!\n"
        "Your order has been placed successfully and is being processed.\n\n"
        "Regards,\n"
        "Team GreatKart"
    )
    
    try:
        send_mail(
            mail_subject,
            message,
            settings.EMAIL_HOST_USER,
            [to_email],
            fail_silently=False,
        )
        print("Order confirmation email sent successfully to:", to_email)
    except Exception as e:
        print("Email sending failed:", e)

    context = {
        'email': to_email,
    }
    return render(request, 'orders/order_placed.html', context)