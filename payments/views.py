import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from django.urls import reverse
from cart.cart import Cart
from orders.models import Order

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt



stripe.api_key = settings.STRIPE_SECRET_KEY

def create_checkout_session(request, order_id):
    order = Order.objects.get(id=order_id)
    YOUR_DOMAIN = "http://127.0.0.1:8000"

    checkout_session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'inr',
                'unit_amount': int(order.get_total_cost() * 100),  # amount in paise
                'product_data': {
                    'name': f"Order {order.id}",
                },
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url=YOUR_DOMAIN + reverse('payments:success'),
        cancel_url=YOUR_DOMAIN + reverse('payments:cancel'),
    )

    return redirect(checkout_session.url, code=303)


def payment_success(request):
    return render(request, "payments/success.html")

def payment_cancel(request):
    return render(request, "payments/cancel.html")



@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
    endpoint_secret = settings.STRIPE_ENDPOINT_SECRET
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError:
        # Invalid payload
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        # Invalid signature
        return HttpResponse(status=400)

    # Handle the checkout.session.completed event
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        order_id = session["metadata"]["order_id"]
        try:
            order = Order.objects.get(id=order_id)
            order.paid = True
            order.save()
        except Order.DoesNotExist:
            pass

    return HttpResponse(status=200)
