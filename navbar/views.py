from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import Product, Category
from django.shortcuts import get_object_or_404
from django.views import View
from django.db.models import Q
from django.views.decorators.cache import never_cache
from django.views.decorators.cache import cache_control
# Create your views here.

@never_cache
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def viewpro(request,id):
    products=Product.objects.get(id=id);
    return render(request,'product/viewpro.html',{'products':products})

    





@never_cache
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def product(request):
    category_id = request.GET.get('category')
    products = Product.objects.all()

    if category_id:
        products = products.filter(category_id=category_id)

    categories = Category.objects.all()
    return render(request, 'navbar/product.html', {
        'products': products,
        'categories': categories
    })



@never_cache
def about(request):
    category_id = request.GET.get('category')
    products = Product.objects.all()

    if category_id:
        products = products.filter(category_id=category_id)

    categories = Category.objects.all()

    return render(request, 'navbar/about.html', {
        'products': products,
        'categories': categories,
        'selected_category': category_id,
    })






@never_cache
def addpro(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        image = request.FILES.get('image')

        category_id = request.POST.get('category')
        new_category_name = request.POST.get('new_category', '').strip()

        # Category logic
        if new_category_name:
            category, _ = Category.objects.get_or_create(name=new_category_name)
        elif category_id:
            try:
                category = Category.objects.get(id=int(category_id))
            except (Category.DoesNotExist, ValueError):
                messages.error(request, "Selected category is invalid.")
                return redirect('addpro')
        else:
            messages.error(request, 'Please select or add a category.')
            return redirect('addpro')

        # Create Product
        Product.objects.create(
            name=name,
            description=description,
            price=price,
            image=image,
            category=category
        )
        return redirect('list')

    categories = Category.objects.all()
    return render(request, 'product/addpro.html', {'categories': categories})








def list(request):
    category_id=request.GET.get('category')
    product=Product.objects.all();

    # if category_id:
    #     products = products.filter(category_id=category_id)

    categories = Category.objects.all()
    return render(request,'product/list.html',{
        'product':product,
        'categories':categories,
        'selected_category': category_id,
        })

def delete(request,id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    return redirect("list")

def updatepro(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.description = request.POST.get('description')
        product.price = request.POST.get('price')
        product.stock = request.POST.get('stock')

        # ✅ Update image if a new one is provided
        if request.FILES.get('image'):
            product.image = request.FILES.get('image')

        # ✅ Update category
        category_id = request.POST.get('category')
        if category_id:
            product.category = get_object_or_404(Category, id=category_id)

        product.save()
        return redirect('list')

    categories = Category.objects.all()  # Needed to show dropdown
    return render(request, 'product/updatepro.html', {
        'product': product,
        'categories': categories
    })




def search(request):
    query = request.GET.get('q', '')
    products = []

    if query:
        products = Product.objects.filter(name__icontains=query)

    return render(request, 'navbar/search.html', {
        'products': products,
        'query': query
    })

def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        Category.objects.create(name=name)



    return redirect('add_category')  # Or wherever you want
    


    return render(request, 'navbar/add_category.html')


class CategoryView(View):
    def get(self, request, category_id):
        category = get_object_or_404(Category, id=category_id)
        products = Product.objects.filter(category=category)
        return render(request, "navbar/category.html", {
            'category': category,
            'products': products
        })



