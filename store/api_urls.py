from django.urls import path
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer

@api_view(["GET"])
def products(request):
    qs=Product.objects.filter(is_active=True)
    q=request.query_params.get("q")
    if q: qs=qs.filter(name__icontains=q)
    return Response(ProductSerializer(qs[:100],many=True).data)

@api_view(["GET"])
def categories(request):
    return Response(CategorySerializer(Category.objects.all(),many=True).data)

urlpatterns=[path("products/",products),path("categories/",categories)]
