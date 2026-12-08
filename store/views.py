import re
from django.db.models import Q
from django.shortcuts import render, get_object_or_404
from .models import Product
from category.models import Category

# Create your views here.

def store(request, category_slug = None):
    categories = None
    products = None
    
    if category_slug != None:
        categories = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=categories, is_available=True)
        product_count = products.count()
    else:
        products = Product.objects.all().filter(is_available=True)
        product_count = products.count()

    context = {
        'products': products,
        'product_count': product_count,
    }
    return render(request, 'store/store.html', context)


def product_detail(request, category_slug, product_slug):
    try:
        single_product = Product.objects.get(category__slug=category_slug, slug=product_slug)
    except Exception as e:
        raise e

    context = {
        'single_product': single_product,
    }
    return render(request, 'store/product_detail.html', context)


def search(request):
    keyword = request.GET.get('keyword', '').strip()
    products = Product.objects.none()
    product_count = 0

    if keyword:
        normalized = re.sub(r'[\s\-]+', ' ', keyword.lower()).strip()
        compact = normalized.replace(' ', '')

        base_qs = Product.objects.order_by('-created_date').filter(is_available=True)

        if compact in ('tshirt', 'tshirts', 'tee', 'tees'):
            query = (
                Q(category__category_name__iexact='T Shirt')
                | Q(category__category_name__icontains='t shirt')
                | Q(product_name__icontains='t-shirt')
                | Q(product_name__icontains='tshirt')
                | Q(product_name__icontains='t shirt')
                | Q(description__icontains='t-shirt')
                | Q(description__icontains='tshirt')
            )
            products = base_qs.filter(query).distinct()

        elif normalized in ('shirt', 'shirts'):
            tshirt_exclude = (
                Q(category__category_name__iexact='T Shirt')
                | Q(category__category_name__icontains='t shirt')
                | Q(product_name__icontains='t-shirt')
                | Q(product_name__icontains='tshirt')
                | Q(product_name__icontains='t shirt')
            )
            shirt_match = (
                Q(category__category_name__iexact='Shirts')
                | Q(category__category_name__icontains='shirt')
                | Q(product_name__icontains='shirt')
                | Q(description__icontains='shirt')
            )
            products = base_qs.filter(shirt_match).exclude(tshirt_exclude).distinct()

        else:
            words = [w for w in normalized.split() if w]
            singular_words = [w[:-1] if len(w) > 3 and w.endswith('s') else w for w in words]

            query = (
                Q(product_name__icontains=keyword)
                | Q(description__icontains=keyword)
                | Q(category__category_name__icontains=keyword)
            )
            for term in words + singular_words:
                query |= (
                    Q(product_name__icontains=term)
                    | Q(description__icontains=term)
                    | Q(category__category_name__icontains=term)
                )

            products = base_qs.filter(query).distinct()

        product_count = products.count()

    context = {
        'products': products,
        'product_count': product_count,
        'keyword': keyword,
    }
    return render(request, 'store/store.html', context)


def help_support(request):
    return render(request, 'help_support.html')