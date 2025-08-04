
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render,get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import Member
from django.utils.decorators import method_decorator
from .models import Customer
from cart.models import Product,Order
import json
from django.conf import settings
import stripe
from cart.models import Cart
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.views.decorators.cache import cache_control
from django.views.decorators.cache import never_cache

#email verification
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.contrib.sites.shortcuts import get_current_site
from .tokens import email_token
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
# from . forms import CustomerProfileForm




# Create your views here.
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def index(request):
    return render(request,"navbar/index.html")

def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except(TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and email_token.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)
        messages.success(request, "Your account has been activated!")
        return redirect('signin')
    else:
        return HttpResponse('Activation link is invalid!')

@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def signup(request):
    if request.method == "POST":
        username = request.POST['username']
        fname = request.POST['fname']
        lname = request.POST['lname']
        email = request.POST['email']
        pass1 = request.POST['pass1']
        pass2 = request.POST['pass2']

        if User.objects.filter(username=username):
            messages.error(request, "Username already exists!")
            return redirect('signup')
        if User.objects.filter(email=email):
            messages.error(request, "Email already registered!")
            return redirect('signup')
        if pass1 != pass2:
            messages.error(request, "Passwords do not match!")
            return redirect('signup')

        user = User.objects.create_user(username, email, pass1)
        user.first_name = fname
        user.last_name = lname
        user.is_active = False  # Deactivate account until email confirmed
        user.save()

        # Email Activation
        current_site = get_current_site(request)
        mail_subject = "Activate your account"
        message = render_to_string('registration/activate_email.html', {
            'user': user,
            'domain': current_site.domain,
            'uid': urlsafe_base64_encode(force_bytes(user.pk)),
            'token': email_token.make_token(user),
        })
        email_message = EmailMessage(mail_subject, message, to=[email])
        email_message.send()

        messages.success(request, "Please confirm your email address to complete registration.")
        return redirect('signin')
    return render(request, 'registration/signup.html')


@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def signin(request):
    if request.method == 'POST':
        username = request.POST['username']
        pass1 = request.POST['pass1']

    
        user = authenticate(request, username=username, password=pass1)
        
        if user is not None:
            login(request, user)
            fname = user.first_name 
            
            if user.is_superuser:
                return redirect('member')  
            else:
                return redirect('product')
        else:
            messages.error(request, "Invalid username or password!")
            return redirect('signin')  

    return render(request, 'registration/signin.html')


@login_required(login_url='loginn')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def logout_view(request):
    logout(request)
    messages.success(request, "logged out successfully!")
    return redirect('signin')


@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def member(request):
    mem=User.objects.all()
    return render(request,'registration/member.html',{'mem':mem}) 

@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def add(request):
   if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['pass1']

        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect("home",{'username':username})
            
        else:
            messages.error(request, "Invalid username or password!")
            return redirect('add/') 
   
   return render(request,'registration/add.html')

def addrec(request):
    x=request.POST['username']
    y=request.POST['email']
    z=request.POST['password']
    mem=User(username=x,email=y)
    if User.objects.filter(username=x):
            messages.error(request, "Username already exist! please try some other username")
            return redirect('add')

    elif User.objects.filter(email=y):
            messages.error(request,"username already registered")
            return redirect('add') 
    else:  
        mem.set_password(z)
        mem.save()
        return redirect("member")
            
    
    

def delete(request,id):
    mem=User.objects.get(id=id)
    mem.delete()
    return redirect("member")

@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def update(request,id):
    mem=User.objects.get(id=id) 
    return render(request,'registration/update.html',{'mem':mem})

@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def uprec(request,id):
    x=request.POST['username']
    y=request.POST['email']
    mem=User.objects.get(id=id)
    mem.username=x
    mem.email=y
    mem.save()
    return redirect("member")






@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def admin_order_view(request):
    
    orders = Order.objects.all().order_by('-date')
    
    
    total_revenue = sum(order.total_amount for order in orders)
    
    
    total_orders = orders.count()
    

    
    context = {
        'orders': orders,
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        # 'status_counts': status_counts,
    }
    
    return render(request, "product/detail.html", context)


def reset(request):
    if request.method == 'POST':
        email = request.POST['email']
        try:
            user = User.objects.get(email=email)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_url = request.build_absolute_uri(f"/reset_password/{uid}/{token}/")
            
            # Email content
            message = render_to_string('user/password_reset.html', {
                'user': user,
                'reset_url': reset_url,
            })
            
            send_mail(
                'Password Reset Request',
                message,
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            return render(request, 'user/reset.html')  # Optional success message page
        except User.DoesNotExist:
            return render(request, 'user/reset.html', {'error': "Email not found"})
    return render(request, 'user/reset.html')


def reset_password(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except Exception:
        user = None

    if user and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            password = request.POST['password']
            confirm_password = request.POST['confirm_password']
            if password == confirm_password:
                user.set_password(password)
                user.save()
                return redirect('signin')  # Or any success page
            else:
                return render(request, 'user/reset_confirm.html', {
                    'validlink': True,
                    'error': "Passwords do not match"
                })
        return render(request, 'user/reset_confirm.html', {'validlink': True})
    else:
        return render(request, 'user/reset_confirm.html', {'validlink': False})




def request(request):
    return render(request,'user/request.html')

def home1(request):
    return render(request,'navbar/home1.html')









@login_required
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def profile(request):
    if request.method == "POST":
        user      = request.user
        name      = request.POST.get("name")
        location  = request.POST.get("location")
        city      = request.POST.get("city")
        mobile    = request.POST.get("mobile")
        pincode   = request.POST.get("pincode")
        state     = request.POST.get("state")

        # Basic completeness check
        if not all([name, location, city, mobile, pincode, state]):
            messages.error(request, "All fields are required.")
            return redirect("profile")

        # Simple numeric validation
        if not pincode.isdigit():
            messages.error(request, "Invalid pincode: must be numeric.")
            return redirect("profile")
        if not mobile.isdigit():
            messages.error(request, "Invalid phone number: must be numeric.")
            return redirect("profile")

        # Create a new customer profile
        Customer.objects.create(
            user=user,
            name=name,
            location=location,
            city=city,
            mobile=mobile,
            pincode=pincode,
            state=state,
        )
        messages.success(request, "New profile added successfully.")
        return redirect("profile")

    # GET request – fetch all customer profiles for the user
    customers = Customer.objects.filter(user=request.user)
    return render(request, "registration/profile.html", {"customers": customers})



@login_required
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def address(request):
    addresses = Customer.objects.filter(user=request.user)
    return render(request, "registration/address.html", {'addresses': addresses})
    # try:
    #     customer = Customer.objects.get(user=request.user)
    # except Customer.DoesNotExist:
    #     customer = None
    # return render(request, 'registration/address.html', {'customer': customer})


@login_required(login_url='signin')
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def update_address(request, id):
    address = get_object_or_404(Customer, id=id, user=request.user)

    if request.method == 'POST':
        address.name = request.POST.get('name')
        address.location = request.POST.get('location')
        address.city = request.POST.get('city')
        address.mobile = request.POST.get('mobile')
        address.pincode = request.POST.get('pincode')
        address.state = request.POST.get('state')
        address.save()
        messages.success(request, 'Address updated successfully.')
        return redirect('address')

    return render(request, 'registration/addressup.html', {'address': address})

@login_required
def delete_address(request, id):
    address = get_object_or_404(Customer, id=id, user=request.user)
    address.delete()
    messages.success(request, 'Address deleted successfully.')
    return redirect('address')

# def checkout(request):
#     return render(request,'registration/checkout.html')




class Checkout(View):
    def get(self, request):
        user = request.user
        add = Customer.objects.filter(user=user)

        cart = request.session.get('cart', {})
        cart_item = []
        total = 0

        for product_id, quantity in list(cart.items()):
            try:
                product = Product.objects.get(id=product_id)
                subtotal = product.price * quantity
                cart_item.append({
                    'id': product.id,
                    'name': product.name,
                    'price': product.price,
                    'quantity': quantity,
                    'subtotal': subtotal
                })
                total += subtotal
            except Product.DoesNotExist:
                del cart[product_id]
                request.session['cart'] = cart

        shipping = 89
        totalamount = total + shipping

        context = {
            'add': add,
            'cart_item': cart_item,
            'total': total,
            'totalamount': totalamount,
            'stripe_public_key': settings.STRIPE_PUBLIC_KEY
        }

        return render(request, 'registration/checkout.html', context)

    


@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def done(request):
    user = request.user
    cart = request.session.get('cart', {})

    if not cart:
        return render(request, 'registration/done.html')

    try:
        payment_method = request.POST.get('payment_method', 'online')
        customer = Customer.objects.filter(user=user).latest('id')
        allowed_status = ['pending','confirmed','cancelled']
        order_status = request.POST.get('order_status','pending')
        for product_id, quantity in cart.items():
            product = Product.objects.get(id=product_id)
            total_amount = product.price * quantity

            Order.objects.create(
                user=user,
                product=product,
                customer=customer,
                quantity=quantity,
                address=f"{customer.location}, {customer.city}, {customer.state} - {customer.pincode}",
                phone=customer.mobile,
                payment_method=payment_method,
                total_amount=total_amount,
                order_status=order_status
            )

        # Clear cart
        request.session['cart'] = {}

    except Customer.DoesNotExist:
        messages.error(request, "Customer address not found.")
        return redirect('checkout')
    except Product.DoesNotExist:
        messages.error(request, "A product in your cart was not found.")
        return redirect('checkout')

    return render(request, 'registration/done.html')


stripe.api_key = settings.STRIPE_SECRET_KEY



@csrf_exempt
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def create_checkout_session(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            cart = request.session.get('cart', {})
            line_items = []

            for product_id, quantity in cart.items():
                try:
                    product = Product.objects.get(id=product_id)
                    line_items.append({
                        'price_data': {
                            'currency': 'inr',
                            'product_data': {
                                'name': product.name,
                            },
                            'unit_amount': int(product.price * 100), 
                        },
                        'quantity': quantity,
                    })
                except Product.DoesNotExist:
                    continue  # skip missing product

            if not line_items:
                return JsonResponse({'error': 'No valid products in cart.'}, status=400)

            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                success_url=request.build_absolute_uri('/done/'),
                cancel_url=request.build_absolute_uri('/checkout/'),
            )

            return JsonResponse({'id': session.id})

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
        


        


