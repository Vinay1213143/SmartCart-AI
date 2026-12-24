from django.urls import path
from . import views
urlpatterns = [
    path("",views.product_list,name="product_list"),
    path("product/<slug:slug>/",views.product_detail,name="product_detail"),
    path("cart/",views.cart_view,name="cart"),
    path("cart/add/<int:product_id>/",views.add_to_cart,name="add_to_cart"),
    path("cart/update/<int:item_id>/",views.update_cart,name="update_cart"),
    path("cart/remove/<int:item_id>/",views.remove_cart,name="remove_cart"),
    path("wishlist/",views.wishlist_view,name="wishlist"),
    path("wishlist/toggle/<int:product_id>/",views.wishlist_toggle,name="wishlist_toggle"),
    path("checkout/",views.checkout,name="checkout"),
    path("orders/",views.order_history,name="order_history"),
    path("orders/<int:order_id>/",views.order_detail,name="order_detail"),
    path("orders/<int:order_id>/cancel/",views.cancel_order,name="cancel_order"),
    path("address/add/",views.add_address,name="add_address"),
    path("profile/",views.profile,name="profile"),
    path("review/<int:product_id>/",views.add_review,name="add_review"),
    path("assistant/",views.chatbot,name="chatbot"),
    path("seller/apply/",views.seller_apply,name="seller_apply"),
    path("dashboard/",views.dashboard,name="dashboard"),
    path("search-api/",views.api_search,name="api_search"),
]
