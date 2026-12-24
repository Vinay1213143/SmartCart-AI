from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Address, Review, SellerProfile

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "password1", "password2")

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ["full_name","phone","line1","line2","city","state","postal_code","is_default"]

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating","title","body"]

class SellerForm(forms.ModelForm):
    class Meta:
        model = SellerProfile
        fields = ["store_name"]
