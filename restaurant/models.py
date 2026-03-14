# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(unique=True, max_length=100)
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'category'


class MenuItem(models.Model):
    category = models.ForeignKey(Category, models.DO_NOTHING)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'menu_item'


class RestaurantTable(models.Model):
    table_number = models.IntegerField(unique=True)
    capacity = models.IntegerField()
    is_available = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'restaurant_table'


class Orders(models.Model):
    table = models.ForeignKey(RestaurantTable, models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField()
    status = models.CharField(max_length=20)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'orders'


class OrderItem(models.Model):
    order = models.ForeignKey(Orders, models.DO_NOTHING)
    menu_item = models.ForeignKey(MenuItem, models.DO_NOTHING)
    quantity = models.IntegerField()
    price_at_order = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'order_item'


class EmployeeProfile(models.Model):
    ROLE_CHOICES = [
        ('WAITER', 'Waiter'),
        ('KITCHEN', 'Kitchen Staff'),
        ('CASHIER', 'Cashier'),
        ('MANAGER', 'Manager'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile')
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='WAITER')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'employee_profile'   # use the existing MySQL table
        managed = False                 # Django will NOT try to create/alter this table

    def __str__(self):
        return f"{self.full_name} ({self.role})"
