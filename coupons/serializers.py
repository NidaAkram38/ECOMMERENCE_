from rest_framework import serializers
from .models import Coupon

class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            'id', 
            'code', 
            'discount_type', 
            'discount_value', 
            'expiry_date', 
            'usage_limit', 
            'used_count', 
            'created_at'
            ]
        read_only_fields = ['id', 'used_count', 'created_at']

    def validate_discount_value(self, value):
        if value <= 0:
            raise serializers.ValidationError("Discount value must be positive.")
        return value