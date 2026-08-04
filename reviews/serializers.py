from rest_framework import serializers
from orders.models import OrderItem
from .models import Review

class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'product', 'username', 'rating', 'comment', 'created_at', 'updated_at']
        read_only_fields = ['id', 'username', 'created_at', 'updated_at']

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def validate(self, data):
        request = self.context['request']
        product = data.get('product') or getattr(self.instance, 'product', None)

        # Sirf ordered product pe review — sirf creation ke waqt check (update pe product change nahi hoga)
        if self.instance is None:
            has_ordered = OrderItem.objects.filter(
                order__user=request.user, product=product
            ).exists()
            if not has_ordered:
                raise serializers.ValidationError("You can only review products you have ordered.")

        return data