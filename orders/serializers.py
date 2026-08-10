from django.db import transaction
from rest_framework import serializers

from coupons.models import Coupon
from .models import Order, OrderItem, OrderStatusHistory
from products.models import Product

class OrderInputSerializer(serializers.Serializer):   ##customer tells product and its quantity
    products=serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    quantity=serializers.IntegerField(min_value=1)

class OrderItemSerializer(serializers.ModelSerializer):  ##show order detail
    product_name = serializers.CharField(source='product.name', read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product', 
            'product_name', 
            'quantity', 
            'price', 
            'subtotal',
            
            ]
        read_only_fields = ['price', 'subtotal']
        
    def get_subtotal(self, obj):
        return obj.subtotal()

class OrderSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(source='id', read_only=True)
    items = OrderItemSerializer(many=True, read_only=True, source='order_items')
    user = serializers.CharField(source='user.username', read_only=True)
    coupon_code = serializers.CharField(source='coupon.code', read_only=True)

    '''It includes the fields that are relevant for displaying order details'''
    class Meta:                       
        model = Order
        fields = [
            'order_id',
            'items',
            'user',
            'total_price',
            'status',
            'created_at',
            'updated_at',
            'coupon_code',
            'discount_amount'
            ]
        
class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderInputSerializer(many=True, write_only=True)    ## selecting order items for placing order
    coupon_code = serializers.CharField(write_only=True, required=False, allow_blank=True)  ##coupon code for discount

    class Meta:
        model = Order
        fields = [               ##creating items
            'id', 
            'items', 
            'user', 
            'total_price', 
            'status', 
            'created_at', 
            'updated_at', 
            'coupon_code', 
            'discount_amount'
            ]   
        read_only_fields = ['user', 'total_price', 'status', 'created_at', 'updated_at']

    def validate_items(self, items):           
        if not items:
            raise serializers.ValidationError("Order must contain at least one item.")
        return items
    
    def create(self, validated_data):   ## reduce item when purchased
        items_data = validated_data.pop('items')
        coupon_code = validated_data.pop('coupon_code', '').strip()
        user = self.context['request'].user
    
        with transaction.atomic():    ##calculate total price 
            product_ids = [item['products'].id for item in items_data]
            locked_products = {p.id: p for p in Product.objects.select_for_update().filter(id__in=product_ids)}  ##stock is enough or not for placing order
            
            
            for item in items_data:  ##to prevent race conditions 
                product = locked_products[item['products'].id]
                if item['quantity'] > product.stock:
                    raise serializers.ValidationError(
                        f"Only {product.stock} units of '{product.name}' are available.")
                    
            coupon=None
            if coupon_code:
                try:
                    coupon = Coupon.objects.select_for_update().get(code=coupon_code)
                except Coupon.DoesNotExist:
                    raise serializers.ValidationError("Invalid coupon code.")
                valid, error = coupon.is_valid()
                if not valid:
                    raise serializers.ValidationError(error)
            order = Order.objects.create(user=user)   ##create new order,price change donot effect previous order
            OrderStatusHistory.objects.create(order=order, status=order.status, changed_by=user)  ##create order history for tracking
            total = 0
            
            '''issue -> loop key andr hr item ka alg db call hora hai,agr 5 items hai tu 10 queries hai 5 insert 
            aur 5 update,agr 100 items honge tu 200 queries hongi 
            sol -> 1st python list bnae and last mn ek hi bulk call(multiple records in one request) kre aur db hit kre'''
            # for item in items_data:
            #     product = locked_products[item['products'].id]
            #     quantity = item['quantity']
                
            #     order_item = OrderItem.objects.create(
            #         order=order,
            #         product=product,
            #         quantity=quantity,
            #         price=product.price
            #     )
            #     product.stock -= quantity
            #     product.save(update_fields=['stock'])
            #     total += product.price * quantity
            
            order_items = []   ##python list
            for item in items_data:
                product = locked_products[item['products'].id]   ##dict
                quantity = item['quantity']
                
                '''making objects in memory, not saved in db yet'''
                order_items.append(OrderItem(       
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                ))
                product.stock -= quantity
                total += product.price * quantity
                '''call db to store all items at once'''
            OrderItem.objects.bulk_create(order_items)
            '''2 customers are trying to buy same product but if 1 purchases it will be 
            out of stock for 2nd customer,so we need to lock the product for 1st customer and update stock in db'''
            Product.objects.bulk_update(locked_products.values(), ['stock'])
                
            discount_amount = 0
            if coupon:
                discount_amount = coupon.calculate_discount(total)
                coupon.used_count += 1
                coupon.save(update_fields=['used_count'])
            order.coupon = coupon
            order.discount_amount = discount_amount
            order.total_price = total-discount_amount
            order.save(update_fields=['total_price', 'discount_amount', 'coupon'])

        return order
    
    def to_representation(self, instance): ##showing all the details to user after placing order
        return OrderSerializer(instance, context=self.context).data
        
class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Order
        fields = ['id', 'status']
        
class OrderStatusHistorySerializer(serializers.ModelSerializer):
    changed_by = serializers.CharField(source='changed_by.username', read_only=True, default=None)
    
    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'status', 'changed_at', 'changed_by']     