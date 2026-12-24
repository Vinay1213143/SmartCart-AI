from .models import CartItem
def cart_count(request):
    if request.user.is_authenticated:
        return {"nav_cart_count": CartItem.objects.filter(user=request.user).count()}
    return {"nav_cart_count": 0}
