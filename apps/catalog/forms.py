from django import forms
from .models import ProductFamily, ProductService, SupportPackage

class ProductFamilyForm(forms.ModelForm):
    class Meta:
        model = ProductFamily
        fields = "__all__"

class ProductServiceForm(forms.ModelForm):
    class Meta:
        model = ProductService
        exclude = ["created_by", "updated_by"]

class SupportPackageForm(forms.ModelForm):
    class Meta:
        model = SupportPackage
        exclude = ["created_by", "updated_by"]
