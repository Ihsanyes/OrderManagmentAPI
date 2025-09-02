# core/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Product, Order, OrderItem

User = get_user_model()

class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "role"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        user = User(
            username=validated_data["username"],
            email=validated_data.get("email",""),
            role=User.Roles.CUSTOMER,
        )
        user.set_password(validated_data["password"])
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "role"]
        read_only_fields = ["id"]


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "description", "price", "is_active", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
    
    def validate(self, data):
        if not data.get("name"):
            raise serializers.ValidationError({"name": "Name is required."})
        if not data.get("description"):
            raise serializers.ValidationError({"description": "Description is required."})
        if data.get("price") is None or data.get("price") <= 0:
            raise serializers.ValidationError({"price": "Price must be greater than 0."})
        return data


class OrderItemWriteSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(is_active=True))
    quantity = serializers.IntegerField(min_value=1)


class OrderItemReadSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_name", "quantity", "item_price", "line_total"]

    def get_line_total(self, obj):
        return obj.item_price * obj.quantity


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemReadSerializer(many=True, read_only=True)
    add_items = OrderItemWriteSerializer(many=True, write_only=True, required=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = ["id", "customer", "status", "created_at", "updated_at", "items", "add_items", "total_amount"]
        read_only_fields = ["id", "customer", "created_at", "updated_at", "items", "total_amount"]

    def create(self, validated_data):
        request = self.context["request"]
        user = request.user
        add_items = validated_data.pop("add_items", [])
        order = Order.objects.create(customer=user, **validated_data)

        # Create OrderItems snapshotting price
        bulk_items = []
        for item in add_items:
            product = item["product"]
            bulk_items.append(OrderItem(
                order=order,
                product=product,
                quantity=item["quantity"],
                item_price=product.price,
            ))
        OrderItem.objects.bulk_create(bulk_items)
        return order
    
    def update(self, instance, validated_data):
        # Handle order fields update (status, etc.)
        instance.status = validated_data.get("status", instance.status)
        instance.save()

        # Handle add_items update
        add_items = validated_data.pop("add_items", [])
        if add_items:
            # Clear old items if you want to replace
            instance.items.all().delete()

            bulk_items = []
            for item in add_items:
                product = item["product"]
                bulk_items.append(OrderItem(
                    order=instance,
                    product=product,
                    quantity=item["quantity"],
                    item_price=product.price,
                ))
            OrderItem.objects.bulk_create(bulk_items)

        return instance

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["total_amount"] = instance.total_amount
        return data