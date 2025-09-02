"""
URL configuration for order_management project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from orderapp import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # # Auth & User
    path("register/", views.register, name="register"),
    path("login/", views.login, name="login"),
    path("users/", views.users_list_create, name="users_list_create"),
    path("users/<int:pk>/", views.user_detail, name="user_detail"),


    # # Products
    path("products/", views.products_list_create, name="products_list_create"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),


    # # Orders
    path("orders/", views.orders_list_create, name="orders_list_create"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
]