from django.contrib import admin
from .models import Category, MenuItem, RestaurantTable, Orders, OrderItem, EmployeeProfile

admin.site.register(Category)
admin.site.register(MenuItem)
admin.site.register(RestaurantTable)
admin.site.register(Orders)
admin.site.register(OrderItem)
admin.site.register(EmployeeProfile)
