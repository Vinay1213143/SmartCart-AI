from rest_framework import serializers
from .models import Product, Category
class ProductSerializer(serializers.ModelSerializer):
    current_price=serializers.DecimalField(max_digits=10,decimal_places=2,read_only=True)
    class Meta:
        model=Product
        fields=["id","name","slug","description","price","discount_price","current_price","stock","image_url","category"]
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Category
        fields=["id","name","slug","parent"]
