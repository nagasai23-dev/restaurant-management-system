from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    
    path('menu/', views.menu, name='menu'),
    path('tables/', views.tables_view, name='tables'),

    path('orders/create/', views.create_order, name='create_order'),
    path('orders/', views.orders_list, name='orders_list'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/pay/', views.mark_order_paid, name='mark_order_paid'),

    path('orders/<int:order_id>/start/', views.set_order_inprogress, name='set_order_inprogress'),
    path('orders/<int:order_id>/served/', views.set_order_served, name='set_order_served'),

    path('kitchen/', views.kitchen_view, name='kitchen_view'),

    path('dashboard/', views.dashboard_view, name='dashboard'),


    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
