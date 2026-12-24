from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Category, Product

class StoreSmokeTests(TestCase):
    def setUp(self):
        c=Category.objects.create(name="Books")
        Product.objects.create(category=c,name="Demo Book",slug="demo-book",description="A test product",price="100.00",stock=5,sku="BOOK-001")
    def test_home_loads(self):
        self.assertEqual(self.client.get(reverse("home")).status_code,200)
    def test_catalog_loads(self):
        self.assertEqual(self.client.get(reverse("product_list")).status_code,200)
