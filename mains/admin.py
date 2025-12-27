from django.contrib import admin
from .models import Complainer, Staff, Admin,Supplier, Inventory

admin.site.register(Complainer)
admin.site.register(Staff)
admin.site.register(Admin)
admin.site.register(Supplier)
admin.site.register(Inventory)