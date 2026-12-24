import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings")
import django
django.setup()
from store.models import Category, Brand, Product
samples=[
("Electronics","Vinay","Smartphone X","Powerful smartphone with 8GB RAM and 128GB storage.",18999,16999,25,"https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=700"),
("Electronics","Vinay","Laptop Pro 16GB","Laptop with 16GB RAM, SSD storage and full HD display.",59999,56999,10,"https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=700"),
("Fashion","UrbanWear","Running Shoes","Lightweight running shoes for daily training.",2499,1999,40,"https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700"),
("Home","HomeEase","Coffee Maker","Compact coffee maker for home and office.",3499,2999,15,"https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=700"),
("Books","ReadMore","Python Programming","Beginner-friendly Python programming book.",799,649,50,"https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=700"),
]
for cat,brand,name,desc,price,discount,stock,img in samples:
    c,_=Category.objects.get_or_create(name=cat)
    b,_=Brand.objects.get_or_create(name=brand)
    Product.objects.get_or_create(sku=name.upper().replace(" ","-"),defaults={"category":c,"brand":b,"name":name,"slug":name.lower().replace(" ","-"),"description":desc,"price":price,"discount_price":discount,"stock":stock,"image_url":img,"is_featured":True})
print("Demo catalog created.")
