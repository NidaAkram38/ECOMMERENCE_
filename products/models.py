from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(default='', blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    category = models.ForeignKey('Category', on_delete=models.CASCADE, related_name='products')
    image = models.ImageField(upload_to='product/images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ## using unqiue constraints to ensure that the combination of name and category is unique, 
        ## preventing duplicate product names within the same category
        
        constraints = [
            models.UniqueConstraint(fields=['name', 'category'], name='unique_product_per_category')
        ]

    def __str__(self):
        return self.name
    
    def is_in_stock(self):
        return self.stock > 0
    
class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name
