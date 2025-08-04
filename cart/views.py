from django.shortcuts import render, redirect, get_object_or_404
from .models import Product,Cart
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Wishlist
from .models import Order,Customer
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json
from django.views.decorators.cache import cache_control
from django.db.models import Q
from django.views.decorators.cache import never_cache

@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session['cart'] = cart

    product = get_object_or_404(Product, id=product_id)
    quantity = cart[str(product_id)]
    messages.success(request," added to cart!")

    return redirect('product')


@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    # Make a copy of cart items to safely iterate
    for product_id, quantity in list(cart.items()):
        try:
            product = Product.objects.get(id=product_id)
            subtotal = product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })
            total += subtotal
        except Product.DoesNotExist:
            # Remove stale product from cart
            del cart[product_id]
            request.session['cart'] = cart

    return render(request, 'cart/view_cart.html', {'cart_items': cart_items, 'total': total})




@never_cache
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart
        messages.success(request, "Product removed from cart.")
    return redirect('view_cart')

@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def add_to_wish(request, product_id):
    if not request.user.is_authenticated:
        return redirect('signin')
    
    product = get_object_or_404(Product, id=product_id)

    if Wishlist.objects.filter(user=request.user, product=product).exists():
        messages.info(request,"already in your wishlist!!!")
        return redirect('product')
    
    Wishlist.objects.create(user=request.user, product=product)
    messages.success(request, "added to your wishlist!")

    return redirect('product')

@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def wishlist(request):
    if not request.user.is_authenticated:
        return redirect('signin')

    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'product/wishlist.html', {'wishlist_items': wishlist_items})


def remove_from_wishlist(request, product_id):
    if not request.user.is_authenticated:
        return redirect('signin')
    
    product = get_object_or_404(Product,id=product_id)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()

    if wishlist_item:
        wishlist_item.delete()
    return redirect('wishlist')


@login_required
def plus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET.get('prod_id')
        cart = request.session.get('cart', {})
        prod_id_str = str(prod_id)

        if prod_id_str in cart:
            cart[prod_id_str] += 1
            request.session['cart'] = cart

            product = get_object_or_404(Product, id=prod_id)
            quantity = cart[prod_id_str]
            amount = product.price * quantity

            total = 0
            for pid, qty in cart.items():
                try:
                    prod = Product.objects.get(id=pid)
                    total += prod.price * qty
                except Product.DoesNotExist:
                    continue

            grand_total = total + 89

            return JsonResponse({
                'quantity': quantity,
                'amount': amount,
                'totalamount': grand_total
            })
        else:
            return JsonResponse({'error': 'Product not in cart'}, status=404)


@login_required
def minus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET.get('prod_id')
        cart = request.session.get('cart', {})
        prod_id_str = str(prod_id)

        if prod_id_str in cart:
            if cart[prod_id_str]> 1:
                cart[prod_id_str]-=1

            request.session['cart'] = cart

            product = get_object_or_404(Product, id=prod_id)
            quantity = cart[prod_id_str]
            amount = product.price * quantity

            total = 0
            for pid, qty in cart.items():
                try:
                    prod = Product.objects.get(id=pid)
                    total += prod.price * qty
                except Product.DoesNotExist:
                    continue

            grand_total = total + 89

            return JsonResponse({
                'quantity': quantity,
                'amount': amount,
                'totalamount': grand_total
            })
        else:
            return JsonResponse({'error': 'Product not in cart'}, status=404)

@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def order_view(request):
    user = request.user
    orders = Order.objects.filter(user=user).order_by('-date')

    if not orders.exists():
        return render(request, "cart/order.html", {
            'orders': [],
            'total': 0,
            'payment_method': None,
            'address': None
        })

    
    latest_order = orders.first()
    address = latest_order.address
    payment_method = latest_order.payment_method
    total = sum(order.total_amount for order in orders)

    return render(request, "cart/order.html", {
        'orders': orders,
        'payment_method': payment_method,
        'address': address
    })

def cancel_order(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id, user=request.user)
        order.delete()  # Delete order entirely from database
        messages.success(request, 'Order has been cancelled successfully.')
    return redirect('order')  # Change to your order page name



def order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    new_status = request.POST.get('order_status')

    if new_status in ['Pending', 'Confirmed', 'Shipped', 'Delivered', 'Cancelled']:
        order.order_status = new_status
        order.save()

    # Redirect back to the page user was on
    return redirect(request.META.get('HTTP_REFERER', 'index'))