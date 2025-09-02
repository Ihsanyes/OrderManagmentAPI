from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import get_user_model
from .models import Product, Order, OrderItem
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import UserRegisterSerializer, UserSerializer, ProductSerializer, OrderSerializer

from .permissions import IsAdmin, ReadOnlyOrAdmin


User = get_user_model()



# ------------------- User Registration -------------------
@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(UserSerializer(user).data, status=201)
    return Response(serializer.errors, status=400)


# ------------------- User Login -------------------
@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get("username")
    password = request.data.get("password")
    user = authenticate(username=username, password=password)

    if not user:
        return Response({"detail": "Invalid credentials"}, status=401)

    refresh = RefreshToken.for_user(user)
    return Response({
        "user": UserSerializer(user).data,
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    })



# ------------------- User Management (Admin) -------------------
@api_view(["GET", "POST"])
@permission_classes([IsAdmin])
def users_list_create(request):
    if request.method == "GET":
        users = User.objects.all()
        return Response(UserSerializer(users, many=True).data)
    elif request.method == "POST":
        serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(UserSerializer(user).data, status=201)
    return Response(serializer.errors, status=400)




@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAdmin])
def user_detail(request, pk):
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({"detail": "Not found."}, status=404)


    if request.method == "GET":
        return Response(UserSerializer(user).data)
    elif request.method in ["PUT", "PATCH"]:
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    elif request.method == "DELETE":
        user.delete()
        return Response({"message":"User Deleted Succesfully"})
    return Response(status=204)




# ------------------- Product Management -------------------
@api_view(["GET", "POST"])
@permission_classes([ReadOnlyOrAdmin])
def products_list_create(request):
    if request.method == "GET":
        products = Product.objects.all().order_by("-created_at")
        return Response(ProductSerializer(products, many=True).data)
    elif request.method == "POST":
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)




@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([ReadOnlyOrAdmin])
def product_detail(request, pk):
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response({"detail": "Not found."}, status=404)


    if request.method == "GET":
        return Response(ProductSerializer(product).data)
    elif request.method in ["PUT", "PATCH"]:
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    elif request.method == "DELETE":
        product.delete()
        return Response({"message":"Product Deleted Succesfully"})
    return Response(status=204)


# ------------------- Order Management -------------------
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def orders_list_create(request):
    user = request.user
    if request.method == "GET":
        if user.role == "ADMIN":
            orders = Order.objects.all().order_by("-created_at")
        else:
            orders = Order.objects.filter(customer=user).order_by("-created_at")
        return Response(OrderSerializer(orders, many=True).data)


    elif request.method == "POST":
        serializer = OrderSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            order = serializer.save()
            return Response(OrderSerializer(order).data, status=201)
        return Response(serializer.errors, status=400)




@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def order_detail(request, pk):
    try:
        order = Order.objects.get(pk=pk)
    except Order.DoesNotExist:
        return Response({"detail": "Not found."}, status=404)


    if request.user.role != "ADMIN" and order.customer != request.user:
        return Response({"detail": "Not allowed."}, status=403)


    if request.method == "GET":
        return Response(OrderSerializer(order).data)
    elif request.method == "PATCH":
        if request.user.role != "ADMIN":
            return Response({"detail": "Only admins can update orders."}, status=403)
        serializer = OrderSerializer(order, data=request.data, partial=True, context={"request": request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    elif request.method == "DELETE":
        if request.user.role != "ADMIN":
            return Response({"detail": "Only admins can delete orders."}, status=403)
        order.delete()
        return Response({"message":"Order Deleted Succesfully"})
    return Response(status=204)