from rest_framework import serializers
from .models import Cart, CartItem
from products.models import Product

class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    price = serializers.DecimalField(source='product.price', max_digits=10, decimal_places=2, read_only=True)
    subtotal = serializers.SerializerMethodField()
    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_name', 'price', 'quantity', 'subtotal']

    def get_subtotal(self, obj):
        return obj.quantity * obj.product.price
    
    def validate_quantity(self, value):
        product = self.instance.product if self.instance else None

        if product is None:
            product_id = self.initial_data.get('product')
            if product_id is not None:
                try:
                    product = Product.objects.get(pk=product_id)
                except Product.DoesNotExist:
                    return value

        if product is not None and value > product.stock:
            raise serializers.ValidationError(
                f"Only {product.stock} items available in stock for {product.name}.")
        return value

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'total_price', 'items']
        
    def get_total_price(self, obj):
        return sum(item.quantity * item.product.price for item in obj.items.all())