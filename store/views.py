import uuid
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Sum, Count
from django.http import JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import RegisterForm, AddressForm, ReviewForm, SellerForm
from .models import Product, Category, CartItem, WishlistItem, Address, Order, OrderItem, Coupon, Review, RecentlyViewed, Notification, SellerProfile

def home(request):
    products = Product.objects.filter(is_active=True).select_related("category","brand").order_by("-is_featured","-created_at")
    return render(request, "home.html", {"products": products[:12], "categories": Category.objects.all()})

def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to SmartCart AI!")
        return redirect("home")
    return render(request, "accounts/register.html", {"form": form})

def product_list(request):
    qs = Product.objects.filter(is_active=True).select_related("category","brand")
    q = request.GET.get("q","").strip()
    if q: qs = qs.filter(Q(name__icontains=q)|Q(description__icontains=q)|Q(brand__name__icontains=q))
    category = request.GET.get("category")
    if category: qs = qs.filter(category__slug=category)
    brand = request.GET.get("brand")
    if brand: qs = qs.filter(brand__name__iexact=brand)
    low, high = request.GET.get("min"), request.GET.get("max")
    if low:
        try: qs = qs.filter(price__gte=Decimal(low))
        except Exception: pass
    if high:
        try: qs = qs.filter(price__lte=Decimal(high))
        except Exception: pass
    ordering = request.GET.get("sort","newest")
    qs = qs.order_by("price" if ordering=="price_asc" else "-price" if ordering=="price_desc" else "-views" if ordering=="popular" else "-created_at")
    return render(request, "catalog/product_list.html", {"products": qs, "query": q, "categories": Category.objects.all()})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    Product.objects.filter(pk=product.pk).update(views=product.views+1)
    if request.user.is_authenticated:
        RecentlyViewed.objects.update_or_create(user=request.user, product=product)
    form = ReviewForm()
    return render(request, "catalog/product_detail.html", {"product": product, "review_form": form, "reviews": product.reviews.select_related("user")})

@login_required
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    qty = max(1, min(int(request.POST.get("quantity",1)), 20))
    if product.stock < qty:
        messages.error(request, "Requested quantity is not available.")
    else:
        item, created = CartItem.objects.get_or_create(user=request.user, product=product, defaults={"quantity":qty})
        if not created:
            item.quantity = min(item.quantity+qty, product.stock)
            item.save()
        messages.success(request, "Product added to cart.")
    return redirect(request.META.get("HTTP_REFERER","product_list"))

@login_required
def cart_view(request):
    items = CartItem.objects.filter(user=request.user).select_related("product")
    subtotal = sum((i.subtotal for i in items), Decimal("0.00"))
    return render(request, "cart/cart.html", {"items":items,"subtotal":subtotal,"shipping":Decimal("0.00"),"tax":(subtotal*Decimal("0.05")).quantize(Decimal("0.01"))})

@login_required
@require_POST
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    try: qty = int(request.POST.get("quantity",1))
    except ValueError: qty = 1
    if qty <= 0: item.delete()
    elif qty <= item.product.stock:
        item.quantity = qty; item.save()
    else: messages.error(request, "Quantity exceeds available stock.")
    return redirect("cart")

@login_required
@require_POST
def remove_cart(request, item_id):
    get_object_or_404(CartItem, pk=item_id, user=request.user).delete()
    return redirect("cart")

@login_required
@require_POST
def wishlist_toggle(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    obj, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if not created: obj.delete()
    return redirect(request.META.get("HTTP_REFERER","product_list"))

@login_required
def wishlist_view(request):
    return render(request,"cart/wishlist.html",{"items":WishlistItem.objects.filter(user=request.user).select_related("product")})

@login_required
def checkout(request):
    items = list(CartItem.objects.filter(user=request.user).select_related("product"))
    if not items: messages.info(request,"Your cart is empty."); return redirect("cart")
    addresses = Address.objects.filter(user=request.user)
    if request.method == "POST":
        address = get_object_or_404(Address,pk=request.POST.get("address"),user=request.user)
        coupon_code = request.POST.get("coupon","").strip().upper()
        subtotal = sum((i.subtotal for i in items),Decimal("0.00"))
        coupon = Coupon.objects.filter(code=coupon_code).first() if coupon_code else None
        discount = coupon.discount_for(subtotal) if coupon else Decimal("0.00")
        shipping = Decimal("0.00") if subtotal >= 999 else Decimal("49.00")
        tax = ((subtotal-discount)*Decimal("0.05")).quantize(Decimal("0.01"))
        total = subtotal-discount+shipping+tax
        with transaction.atomic():
            locked_items = CartItem.objects.select_for_update().filter(user=request.user).select_related("product")
            if not locked_items.exists(): return redirect("cart")
            for ci in locked_items:
                p = Product.objects.select_for_update().get(pk=ci.product_id)
                if p.stock < ci.quantity:
                    messages.error(request,f"Insufficient stock for {p.name}.")
                    return redirect("cart")
            order = Order.objects.create(user=request.user,number="SC"+uuid.uuid4().hex[:12].upper(),
                address_text=f"{address.full_name}, {address.line1}, {address.line2}, {address.city}, {address.state} - {address.postal_code}, Phone: {address.phone}",
                subtotal=subtotal,discount=discount,shipping=shipping,tax=tax,total=total,
                payment_method=request.POST.get("payment_method","COD"),payment_status="PENDING")
            for ci in locked_items:
                p = Product.objects.select_for_update().get(pk=ci.product_id)
                OrderItem.objects.create(order=order,product=p,product_name=p.name,unit_price=p.current_price,quantity=ci.quantity)
                p.stock -= ci.quantity; p.save(update_fields=["stock"])
            locked_items.delete()
            if coupon: pass
            Notification.objects.create(user=request.user,message=f"Order {order.number} placed successfully.")
        return redirect("order_detail", order_id=order.pk)
    return render(request,"checkout/checkout.html",{"items":items,"addresses":addresses})

@login_required
def order_history(request):
    return render(request,"orders/history.html",{"orders":Order.objects.filter(user=request.user).order_by("-created_at")})

@login_required
def order_detail(request,order_id):
    order=get_object_or_404(Order,pk=order_id,user=request.user)
    return render(request,"orders/detail.html",{"order":order})

@login_required
@require_POST
def cancel_order(request,order_id):
    with transaction.atomic():
        order=get_object_or_404(Order.objects.select_for_update(),pk=order_id,user=request.user)
        if order.status not in ["PENDING","CONFIRMED"]:
            messages.error(request,"This order can no longer be cancelled.")
        else:
            for item in order.items.select_related("product"):
                p=Product.objects.select_for_update().get(pk=item.product_id)
                p.stock += item.quantity; p.save(update_fields=["stock"])
            order.status="CANCELLED"; order.save(update_fields=["status"])
            Notification.objects.create(user=request.user,message=f"Order {order.number} cancelled.")
    return redirect("order_detail",order_id=order_id)

@login_required
def add_address(request):
    form=AddressForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        obj=form.save(commit=False); obj.user=request.user; obj.save()
        return redirect("checkout")
    return render(request,"accounts/address_form.html",{"form":form})

@login_required
def profile(request):
    return render(request,"accounts/profile.html",{"addresses":Address.objects.filter(user=request.user),"recent":RecentlyViewed.objects.filter(user=request.user).select_related("product")[:6]})

@login_required
@require_POST
def add_review(request,product_id):
    product=get_object_or_404(Product,pk=product_id)
    form=ReviewForm(request.POST)
    if form.is_valid():
        review,created=Review.objects.update_or_create(product=product,user=request.user,defaults=form.cleaned_data)
        text=review.body.lower()
        review.sentiment="positive" if any(w in text for w in ["good","great","excellent","love","best"]) else "negative" if any(w in text for w in ["bad","poor","worst","broken"]) else "neutral"
        review.save(update_fields=["sentiment"])
        messages.success(request,"Review saved.")
    else: messages.error(request,"Please check your review details.")
    return redirect("product_detail",slug=product.slug)

def chatbot(request):
    answer=""
    if request.method=="POST":
        question=request.POST.get("message","").strip()
        if question:
            q=question.lower()
            if any(k in q for k in ["order","tracking","delivery"]) and request.user.is_authenticated:
                latest=Order.objects.filter(user=request.user).first()
                answer=f"Your latest order {latest.number} is currently {latest.status}." if latest else "You have no orders yet."
            elif "under" in q or "below" in q:
                import re
                nums=re.findall(r"\d+",q)
                if nums:
                    products=Product.objects.filter(is_active=True,price__lte=Decimal(nums[-1])).order_by("price")[:5]
                    answer="Products within your budget: "+(", ".join(f"{p.name} (₹{p.current_price})" for p in products) if products else "No matching products found.")
                else: answer="Please mention your budget, for example: laptops under 60000."
            elif "compare" in q:
                answer="Tell me the two product names and I will help compare their listed prices and specifications."
            else:
                answer="I can help find products, check budgets, and assist with orders. Try: 'show products under 2000' or 'where is my order?'"
    return render(request,"chatbot/chat.html",{"answer":answer})

def seller_apply(request):
    if not request.user.is_authenticated: return redirect("login")
    form=SellerForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        obj,created=SellerProfile.objects.get_or_create(user=request.user,defaults={"store_name":form.cleaned_data["store_name"]})
        messages.success(request,"Seller application submitted for admin approval.")
        return redirect("profile")
    return render(request,"accounts/seller_apply.html",{"form":form})

def dashboard(request):
    if not request.user.is_staff: return redirect("home")
    data={"revenue":Order.objects.exclude(status="CANCELLED").aggregate(v=Sum("total"))["v"] or 0,
          "orders":Order.objects.count(),"customers":__import__("django.contrib.auth.models",fromlist=["User"]).User.objects.filter(is_staff=False).count(),
          "products":Product.objects.count(),"pending":Order.objects.filter(status="PENDING").count(),
          "low_stock":Product.objects.filter(stock__lt=5).count(),"recent_orders":Order.objects.select_related("user").order_by("-created_at")[:8]}
    return render(request,"dashboard/index.html",data)

def api_search(request):
    q=request.GET.get("q","").strip()
    qs=Product.objects.filter(is_active=True,name__icontains=q)[:8] if q else Product.objects.none()
    return JsonResponse({"results":[{"id":p.id,"name":p.name,"price":str(p.current_price),"url":f"/catalog/product/{p.slug}/"} for p in qs]})
