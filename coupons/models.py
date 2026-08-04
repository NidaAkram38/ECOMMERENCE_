from django.db import models
from django.utils import timezone

class Coupon(models.Model):
    DISCOUNT_FLAT = 'flat'
    DISCOUNT_PERCENTAGE = 'percentage'
    DISCOUNT_TYPE_CHOICES = [
        (DISCOUNT_FLAT, 'Flat'),
        (DISCOUNT_PERCENTAGE, 'Percentage'),
    ]

    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    expiry_date = models.DateTimeField()
    usage_limit = models.PositiveIntegerField()
    used_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.code

    def is_valid(self):
        if timezone.now() > self.expiry_date:
            return False, "Coupon has expired."
        if self.used_count >= self.usage_limit:
            return False, "Coupon usage limit exceeded."
        return True, None

    def calculate_discount(self, total):
        if self.discount_type == self.DISCOUNT_FLAT:
            return min(self.discount_value, total)   # discount total se zyada na ho
        return (self.discount_value / 100) * total