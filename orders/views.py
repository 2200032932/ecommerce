# orders/views.py
from django.shortcuts import render, redirect
from .forms import OrderCreateForm
from .models import OrderItem
from cart.cart import Cart

def order_create(request):
    cart = Cart(request)
    if len(cart) == 0:
        # nothing to checkout — redirect back to cart or shop
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.save()
            # create order items
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity'],
                )
            cart.clear()
            return render(request, 'orders/order_created.html', {'order': order})
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                'name': request.user.username,
                'email': request.user.email,
            }
        form = OrderCreateForm(initial=initial)

    return render(request, 'orders/order_create.html', {'cart': cart, 'form': form})
