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

    def validate(self, data):                                                          
        discount_type = data.get('discount_type', getattr(self.instance, 'discount_type', None))
        discount_value = data.get('discount_value', getattr(self.instance, 'discount_value', None))

        if discount_type == Coupon.DISCOUNT_PERCENTAGE and discount_value is not None and discount_value > 100:
            raise serializers.ValidationError({"discount_value": "Percentage discount cannot exceed 100."})

        return data