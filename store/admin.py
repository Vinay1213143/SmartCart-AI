from django.contrib import admin
from .models import *
admin.site.register([Category,Brand,Product,ProductImage,Address,CartItem,WishlistItem,Coupon,Order,OrderItem,Review,Notification,RecentlyViewed,SellerProfile])
